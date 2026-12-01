# 두온 POD 종이책 펼침 표지 조립 — 뒷날개 | 뒷표지 | 책등 | 앞표지 | 앞날개 (사방 재단 여유 3mm)
#  기본 용지(2026-10-14 이신우 확정): 표지 아르떼 210g 날개 표지 / 내지 백색모조 100g / 무선제본 / 컬러
#  책등 = 내지 장수(쪽수÷2) × 내지 1장 두께 + 표지 두께 2장  → 0.5mm 단위 반올림 (인쇄소 값을 받으면 spine_mm 로 덮어쓴다)
#  사용: python pod_spread.py spread.json      (예시·키 설명: references/pod-cover.md)
#  출력: <out>.pdf (인쇄용, 벡터·글꼴 포함, 선 없음) · <out>.png (300dpi) · <out>_가이드.png (접는 선·재단선·안전 여백 표시, 확인용)
import os, sys, json, fitz

MM = 72 / 25.4
PAPER = {"백색모조100": 0.12, "백색모조80": 0.10, "미색모조100": 0.12, "미색모조80": 0.10, "아르떼210": 0.25}
FONT_DIRS = ["C:/Windows/Fonts/", os.path.expanduser("~/bookforge/assets/fonts/")]
FONTS = {"kb": "KoPubDotumBold.ttf", "km": "KoPubDotumMedium.ttf", "kl": "KoPubDotumLight.ttf"}


def font_path(name):
    for d in FONT_DIRS:
        if os.path.exists(d + name): return d + name
    raise SystemExit("글꼴 없음: " + name)

FP = {k: font_path(v) for k, v in FONTS.items()}
FO = {k: fitz.Font(fontfile=v) for k, v in FP.items()}
# "cmyk": true 면 RGB 색·그림을 CMYK 로 바꿔 넣는다(DeviceCMYK). 변환은 MuPDF 내장 CMYK 프로필.
#  Windows 기본 RSWOP.icm(Agfa SWOP)은 진한 남색 (0,24,56) 을 K95 거의 검정으로 바꿔 쓰지 않는다 (2026-10-27 실측).
CMYK = {}


def set_cmyk():
    CMYK["xf"] = "mupdf"


def to_cmyk_pix(im):
    im = im.convert("RGB")
    return fitz.Pixmap(fitz.csCMYK, fitz.Pixmap(fitz.csRGB, im.width, im.height, im.tobytes(), 0))


def col(c):
    if "xf" not in CMYK: return tuple(v / 255 for v in c)
    from PIL import Image
    return tuple(v / 255 for v in to_cmyk_pix(Image.new("RGB", (1, 1), tuple(c))).pixel(0, 0))


def insert_raster(pg, rect, im):
    if "xf" in CMYK:
        pg.insert_image(rect, pixmap=to_cmyk_pix(im), keep_proportion=False)
    else:
        import io
        buf = io.BytesIO(); im.save(buf, "PNG"); pg.insert_image(rect, stream=buf.getvalue(), keep_proportion=False)



def grad_fill(pg, rect, g, horizontal=False):
    """"bg_grad": [위 색, 아래 색] — 표지가 세로 그러데이션일 때 책등·날개도 같은 그러데이션으로(가로 띠는 왼쪽=위)."""
    from PIL import Image
    n = 512; a, b = g
    px = [tuple(round(a[i] + (b[i] - a[i]) * k / (n - 1)) for i in range(3)) for k in range(n)]
    im = Image.new("RGB", (n, 1) if horizontal else (1, n)); im.putdata(px)
    insert_raster(pg, rect, im)

def spine_mm(c):
    if c.get("spine_mm"): return float(c["spine_mm"])
    inner = PAPER[c.get("inner_paper", "백색모조100")]
    cover = PAPER[c.get("cover_paper", "아르떼210")]
    raw = c["pages"] / 2 * inner + 2 * cover
    return round(raw * 2) / 2


def fonts(pg):
    for k, v in FP.items(): pg.insert_font(fontname=k, fontfile=v)

def wrap(s, f, size, width):
    out, cur = [], ""
    for w in s.split(" "):
        t = (cur + " " + w).strip()
        if FO[f].text_length(t, fontsize=size) <= width or not cur: cur = t
        else: out.append(cur); cur = w
    return out + [cur]

def put(pg, x, y, s, f, size, color, align="l"):
    w = FO[f].text_length(s, fontsize=size)
    x = x - w if align == "r" else x - w / 2 if align == "c" else x
    pg.insert_text((x, y), s, fontname=f, fontsize=size, color=color)


def place(pg, rect, src, trim=True):
    """src: 154×216(재단 여유 포함) 표지 PNG/PDF. 좌우 재단 여유를 잘라 표지 칸에 놓는다(위아래 여유는 그대로 씀)."""
    b = 3 * MM
    if src.lower().endswith(".pdf"):
        d = fitz.open(src); r = d[0].rect
        clip = fitz.Rect(b, 0, r.width - b, r.height) if trim else r
        pg.show_pdf_page(rect, d, 0, clip=clip, keep_proportion=False)
    else:
        from PIL import Image
        im = Image.open(src); w, h = im.size; k = w / (154 * MM)
        im = im.crop((round(b * k), 0, w - round(b * k), h)) if trim else im
        insert_raster(pg, rect, im)


def spine(doc, c, S, H):
    """책등을 가로 띠(길이 H, 폭 S)로 그린 뒤 돌려 붙인다 — 글자는 위에서 아래로 읽힌다."""
    sp = c["spine"]; tmp = fitz.open(); pg = tmp.new_page(width=H, height=S); fonts(pg)
    if c.get("bg_grad"): grad_fill(pg, pg.rect, c["bg_grad"], horizontal=True)
    else: pg.draw_rect(pg.rect, fill=col(sp["bg"]), width=0)
    mid = S / 2; L, R = 3 * MM + 14 * MM, H - 3 * MM - 12 * MM
    ts = min(sp.get("title_pt", 11), S * 0.42)
    base = mid + ts * 0.36
    x = L
    put(pg, x, base, sp["title"], "kb", ts, col(sp["fg"])); x += FO["kb"].text_length(sp["title"], fontsize=ts) + 5 * MM
    if sp.get("sub"):
        ss = ts * 0.62
        put(pg, x, mid + ss * 0.36, sp["sub"], "kl", ss, col(sp.get("sub_fg", sp["fg"])))
    a = sp.get("authors", ""); as_ = sp.get("authors_pt", ts * 0.7)   # 공저자 이름을 모두 넣을 때 authors_pt·authors_right_mm 로 줄인다
    put(pg, R - sp.get("authors_right_mm", 26) * MM, mid + as_ * 0.36, a, "km", as_, col(sp["fg"]), align="r")
    put(pg, R, mid + as_ * 0.36, sp.get("publisher", "두온교육"), "kb", as_, col(sp.get("accent", sp["fg"])), align="r")
    return tmp


def flap(pg, rect, fl, bg, grad=None):
    """날개. fl 의 scale(글자·줄 간격 배율, 기본 1)과 top_mm(첫 줄 위치, 기본 22)로 크기와 높이를 조절한다."""
    if grad: grad_fill(pg, rect, grad)
    else: pg.draw_rect(rect, fill=col(bg), width=0)
    k = fl.get("scale", 1)
    L = rect.x0 + fl.get("pad_mm", 9) * MM; R = rect.x1 - fl.get("pad_mm", 9) * MM
    y = rect.y0 + 3 * MM + fl.get("top_mm", 22) * MM
    fg, mist, acc = col(fl.get("fg", [255, 255, 255])), col(fl.get("mist", [196, 208, 222])), col(fl.get("accent", [247, 148, 30]))
    if fl.get("heading"):
        put(pg, L, y, fl["heading"], "kb", 9 * k, acc); pg.draw_rect(fitz.Rect(L, y + 5 * k, L + 20 * k, y + 7 * k), fill=acc, width=0); y += 22 * k
    for item in fl.get("items", []):
        if isinstance(item, str):
            for s in wrap(item, "kl", 7.6 * k, R - L): put(pg, L, y, s, "kl", 7.6 * k, mist); y += 12 * k
            y += 6 * k; continue
        name, body = item
        put(pg, L, y, name, "kb", 8.6 * k, fg); y += 12.5 * k
        for s in wrap(body, "kl", 7.2 * k, R - L): put(pg, L, y, s, "kl", 7.2 * k, mist); y += 11 * k
        y += 8 * k
    if fl.get("foot"):
        yb = rect.y1 - 3 * MM - 14 * MM
        for s in reversed(fl["foot"]): put(pg, L, yb, s, "km", 7.6 * k, mist); yb -= 12 * k


def build(c):
    B, TW, TH = 3, c.get("trim", [148, 210])[0], c.get("trim", [148, 210])[1]
    F = c.get("flap_mm", 100); S = spine_mm(c)
    xs = [B, B + F, B + F + TW, B + F + TW + S, B + F + 2 * TW + S, B + 2 * F + 2 * TW + S]   # 접는 선·재단선 (mm)
    Wmm, Hmm = xs[-1] + B, TH + 2 * B
    doc = fitz.open(); pg = doc.new_page(width=Wmm * MM, height=Hmm * MM); fonts(pg)
    R = lambda x0, x1: fitz.Rect(x0 * MM, 0, x1 * MM, Hmm * MM)
    bg = c["spine"]["bg"]
    flap(pg, R(0, xs[1]), c.get("back_flap", {}), c.get("flap_bg", bg), c.get("bg_grad"))          # 뒷날개 (왼쪽 재단 여유 포함)
    place(pg, R(xs[1], xs[2]), c["back"])                                           # 뒷표지
    sp = spine(doc, c, S * MM, Hmm * MM)
    pg.show_pdf_page(R(xs[2], xs[3]), sp, 0, rotate=-90)                            # 책등
    place(pg, R(xs[3], xs[4]), c["front"])                                          # 앞표지
    flap(pg, R(xs[4], Wmm), c.get("front_flap", {}), c.get("flap_bg", bg), c.get("bg_grad"))         # 앞날개
    pg.set_bleedbox(pg.rect); pg.set_trimbox(fitz.Rect(B * MM, B * MM, (Wmm - B) * MM, (Hmm - B) * MM))   # 인쇄소 재단 기준
    if "xf" in CMYK:   # MuPDF 가 붙인 기본 CMYK ICC 대신 DeviceCMYK 로 고정(이전 POD 표지와 같게)
        for im in pg.get_images(full=True):
            if im[5] == "ICCBased" and doc.extract_image(im[0])["colorspace"] == 4:
                doc.xref_set_key(im[0], "ColorSpace", "/DeviceCMYK")
    doc.subset_fonts()
    out = c["out"]; doc.save(out + ".pdf", garbage=3, deflate=True)
    pix = pg.get_pixmap(dpi=300); pix.save(out + ".png")
    # 확인용 가이드 (인쇄 파일에는 선을 넣지 않는다)
    g = fitz.open(out + ".pdf"); gp = g[0]
    for x in xs: gp.draw_line((x * MM, 0), (x * MM, Hmm * MM), color=(1, 0, 1) if x in (xs[0], xs[-1]) else (0, 1, 1), width=0.6, dashes="[4 3] 0")
    for y in (B, Hmm - B): gp.draw_line((0, y * MM), (Wmm * MM, y * MM), color=(1, 0, 1), width=0.6, dashes="[4 3] 0")
    for a, b in ((xs[1], xs[2]), (xs[3], xs[4])):
        gp.draw_rect(fitz.Rect((a + 5) * MM, (B + 5) * MM, (b - 5) * MM, (Hmm - B - 5) * MM), color=(1, 0.5, 0), width=0.5)
    gp.get_pixmap(dpi=60).save(out + "_가이드.png")
    print("책등 %.1fmm (내지 %d쪽 · %s / 표지 %s) | 펼침면 %.1f × %.1f mm (재단 후 %.1f × %d)" % (
        S, c["pages"], c.get("inner_paper", "백색모조100"), c.get("cover_paper", "아르떼210"), Wmm, Hmm, Wmm - 2 * B, TH))
    print("접는 선(mm, 왼쪽 끝 기준):", ", ".join("%.1f" % x for x in xs[1:-1]))
    return S


if __name__ == "__main__":
    cfg = json.load(open(sys.argv[1], encoding="utf-8"))
    os.chdir(os.path.dirname(os.path.abspath(sys.argv[1])))
    if cfg.get("cmyk"): set_cmyk()
    build(cfg)
