#!/usr/bin/env python3
"""1인 저자 제출 묶음 접수 (저자용 스킬 duon-author-writer 가 만든 zip 또는 폴더).

사용: PYTHONUTF8=1 python <스킬>/scripts/intake_solo.py <책폴더> "<제출_<이름>_<시각>.zip 또는 폴더>"
  1. 묶음을 <책폴더>/src/submission/ 에 원본 그대로 보관한다. 이전 제출은 src/old/<시각>/ 로 옮기고,
     바뀐 줄을 qc/revision_diff.txt 에 남긴다.
  2. chapters/ch-NN.md = 제출 chapters/*.md (파일 이름 순서). 그림 경로는 ../assets/fig-NN.<확장자> 로,
     표 구분 행은 |---|---| 모양으로만 바꾼다. outline.json 을 새로 쓴다(제목 = 각 파일 # 줄).
  3. front/author.md = 제출 author.md, 저자 사진 → assets/author.png.
     book.json title·subtitle·author 가 템플릿 자리값이면 원고정보.json 값으로 채운다.
  4. 제출 원고 ↔ chapters 글자 대조(공백·그림 경로·구분 행 모양 무시) → qc/intake_verify.txt
원고 글자는 바꾸지 않는다. 그다음은 SKILL.md ★ 4단계(assemble_solo.py)부터 같다.
pdf2chapters·hwpx2chapters 를 돌리지 않는다(돌리면 chapters/ 와 outline.json 이 덮인다).
"""
import difflib
import json
import re
import shutil
import sys
import tempfile
import time
import zipfile
from pathlib import Path

if len(sys.argv) != 3:
    sys.exit("사용: python intake_solo.py <책폴더> <제출 zip 또는 폴더>")
BOOK, PKG = Path(sys.argv[1]).resolve(), Path(sys.argv[2])
QC = BOOK / "qc"
for d in ("qc", "assets", "chapters", "front", "src"):
    (BOOK / d).mkdir(parents=True, exist_ok=True)
DST = BOOK / "src" / "submission"
PLACEHOLDER = {"title": "도서 제목", "subtitle": "부제목", "author": "저자명"}
notes = []


def read(p):
    return p.read_text(encoding="utf-8-sig").replace("\r\n", "\n")


def unpack(pkg):
    if pkg.is_dir():
        return pkg
    tmp = Path(tempfile.mkdtemp(prefix="intake-solo-"))
    with zipfile.ZipFile(pkg) as z:
        for n in z.namelist():
            if n.startswith("/") or ".." in Path(n).parts:
                sys.exit(f"묶음 안 경로가 올바르지 않습니다: {n}")
        z.extractall(tmp)
    return tmp


def sub_files(root):
    return sorted((root / "chapters").glob("*.md"))


got = unpack(PKG)
for need in ("원고정보.json", "author.md"):
    if not (got / need).exists():
        sys.exit(f"제출 묶음에 {need} 가 없습니다")
if not sub_files(got):
    sys.exit("제출 묶음에 chapters/*.md 가 없습니다")
meta = json.loads(read(got / "원고정보.json"))

# 1. 원본 보관 · 재제출 차이
if DST.exists():
    old = BOOK / "src" / "old" / time.strftime("%Y%m%d-%H%M%S")
    old.parent.mkdir(parents=True, exist_ok=True)
    shutil.move(str(DST), str(old))
    names = sorted({p.relative_to(old).as_posix() for p in sub_files(old)} |
                   {p.relative_to(got).as_posix() for p in sub_files(got)} | {"author.md"})
    rep = []
    for n in names:
        a = read(old / n).split("\n") if (old / n).exists() else []
        b = read(got / n).split("\n") if (got / n).exists() else []
        d = list(difflib.unified_diff(a, b, f"이전/{n}", f"새 제출/{n}", n=1, lineterm=""))
        rep += d if d else [f"{n}: 바뀐 줄 없음"]
    (QC / "revision_diff.txt").write_text("\n".join(rep) + "\n", encoding="utf-8")
    notes.append(f"재제출: 이전 묶음 → {old.relative_to(BOOK)}, 차이 → qc/revision_diff.txt")
shutil.copytree(got, DST, ignore=shutil.ignore_patterns("제출", "__MACOSX"))

# 2. 장 파일 · outline
for old_md in (BOOK / "chapters").glob("ch-*.md"):
    old_md.unlink()
figs = {}


def fig(m):
    alt, path = m.group(1), m.group(2)
    if path not in figs:
        src = DST / path
        if not src.exists():
            sys.exit(f"그림 파일 없음: {path}")
        name = f"fig-{len(figs) + 1:02d}{src.suffix.lower()}"
        shutil.copy2(src, BOOK / "assets" / name)
        figs[path] = name
    return f"![{alt}](../assets/{figs[path]})"


SEP = re.compile(r"^\s*\|?\s*:?-{3,}:?\s*(\|\s*:?-{3,}:?\s*)*\|?\s*$")
outline, pairs = [], []
for i, p in enumerate(sub_files(DST)):
    out, title = [], None
    for ln in read(p).split("\n"):
        if SEP.match(ln) and "|" in ln:
            ln = "|" + "---|" * (ln.strip().strip("|").count("|") + 1)
        if title is None and re.match(r"^#\s", ln):
            title = ln[2:].strip()
        out.append(re.sub(r"!\[([^\]]*)\]\(([^)\s]+)\)", fig, ln))
    if title is None:
        sys.exit(f"{p.name}: 장 제목(# )이 없습니다. 저자에게 점검(check_book.py) 후 다시 보내 달라고 한다")
    fn = f"ch-{i:02d}.md"
    (BOOK / "chapters" / fn).write_text("\n".join(out).rstrip("\n") + "\n", encoding="utf-8")
    outline.append({"file": fn, "title": title})
    pairs.append((p, BOOK / "chapters" / fn))
(BOOK / "outline.json").write_text(json.dumps({"chapters": outline}, ensure_ascii=False, indent=2), encoding="utf-8")
src_outline = QC / "outline.src.json"
if src_outline.exists():
    src_outline.unlink()                 # assemble_solo 가 새 outline 을 원본으로 다시 보관하게

# 3. 저자 소개 · 사진 · 서지
(BOOK / "front" / "author.md").write_text(read(DST / "author.md"), encoding="utf-8")
photo = next((DST / n for n in ("author.png", "author.jpg", "author.jpeg") if (DST / n).exists()), None)
if photo:
    target = BOOK / "assets" / "author.png"
    if photo.suffix.lower() == ".png":
        shutil.copy2(photo, target)
    else:
        import pymupdf
        pymupdf.Pixmap(str(photo)).save(str(target))
else:
    notes.append("저자 사진 없음: 저자에게 요청")
bp = BOOK / "book.json"
if bp.exists():
    book = json.loads(bp.read_text(encoding="utf-8"))
    changed = []
    for k, src_k in (("title", "book"), ("subtitle", "subtitle"), ("author", "author")):
        if meta.get(src_k) and book.get(k) in (None, "", PLACEHOLDER[k]):
            book[k] = meta[src_k]
            changed.append(k)
    # 사진이 없는데 템플릿의 "author_photo" 가 남아 있으면 빌드가 파일을 못 찾고 멈춘다(2026-12-20 실측)
    has_photo = (BOOK / "assets" / "author.png").exists()
    if has_photo and not book.get("author_photo"):
        book["author_photo"] = "author.png"
        changed.append("author_photo")
    elif not has_photo and book.get("author_photo"):
        book["author_photo"] = None
        changed.append("author_photo(사진 없음 → 비움)")
    if changed:
        bp.write_text(json.dumps(book, ensure_ascii=False, indent=2), encoding="utf-8")
        notes.append("book.json 에 원고정보 반영: " + ", ".join(changed))
    for k, src_k in (("title", "book"), ("author", "author")):
        if meta.get(src_k) and book.get(k) != meta[src_k]:
            notes.append(f"확인: book.json {k} 「{book.get(k)}」 ≠ 제출 원고정보 「{meta[src_k]}」")


# 4. 글자 대조
def plain(t):
    t = re.sub(r"!\[([^\]]*)\]\([^)]*\)", r"\1", t)
    t = "\n".join(l for l in t.split("\n") if not (SEP.match(l) and "|" in l))
    return re.sub(r"\s+", "", t)


rep, bad = [], 0
for a, b in pairs:
    x, y = plain(read(a)), plain(read(b))
    if x == y:
        rep.append(f"OK {a.name} → chapters/{b.name} ({len(x)}자)")
    else:
        bad += 1
        sm = difflib.SequenceMatcher(None, x, y, autojunk=False)
        for tag, i1, i2, j1, j2 in [o for o in sm.get_opcodes() if o[0] != "equal"][:5]:
            rep.append(f"[{tag}] {a.name}: …{x[max(0, i1 - 15):i1]}【{x[i1:i2]}】 / 【{y[j1:j2]}】")
rep.append("OK 제출 원고 ↔ chapters 일치" if not bad else f"FAIL {bad}개 파일 불일치")
(QC / "intake_verify.txt").write_text("\n".join(rep) + "\n", encoding="utf-8")

print(f"접수: 장 파일 {len(outline)}개 · 그림 {len(figs)}개 · 사진 {'있음' if photo else '없음'} · 대조 {'OK' if not bad else 'FAIL'}")
for n in notes:
    print("  " + n)
print("다음: python <스킬>/scripts/assemble_solo.py <책폴더>")
sys.exit(1 if bad else 0)
