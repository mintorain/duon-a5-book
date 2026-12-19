#!/usr/bin/env python3
"""1인 저자 기본 구조(book.json "layout": "solo-basic") 조판 입력 만들기.

  표지 → 저자 소개 → 차례 → 프롤로그 → 장(장표지 + 본문, 장마다 새 면) → 에필로그 → 판권 (뒷표지는 finalize 에서)

하는 일 (chapters/ 는 원문 대조본이라 손대지 않고, 조판 입력 build_md/ 를 새로 만든다)
  1. 변환기가 첫 장 앞에 넣은 저자 소개 카드(::: quote 저자 소개 …)를 떼어 build_md/front-author.md 로
     (원고에 저자 소개가 없으면 front/author.md 를 카드로 감싼다 — 편집부 초안이면 저자 확인 항목)
  2. qc/proofread.json 의 승인 항목(approved: true)만 build_md/ 에 반영 → qc/proofread_applied.md
     항목: {"file": "ch-03.md", "before": "고칠 문구(그 파일에 정확히 1번)", "after": "바꿀 문구",
            "kind": "맞춤법|띄어쓰기|오탈자|표기 통일|문장", "reason": "근거", "approved": true}
  3. 구조 점검: 첫 장 = 프롤로그(들어가며), 끝 장 = 에필로그(나가며), 가운데 = "N장 …"(장표지가 붙는 제목) → qc/structure.txt
  4. outline.json 을 build_md 기준으로 다시 쓰고 "front" 를 단다

사용: PYTHONUTF8=1 python <스킬>/scripts/assemble_solo.py <책폴더>
변환기(pdf2chapters·hwpx2chapters)를 다시 돌리면 outline.json 이 덮이므로 이 스크립트도 다시 돌린다.
"""
import json
import re
import sys
from pathlib import Path

BOOK = Path(sys.argv[1]).resolve()
book = json.loads((BOOK / "book.json").read_text(encoding="utf-8"))
if book.get("layout") != "solo-basic":
    sys.exit('book.json "layout" 이 "solo-basic" 이 아니다 — 종전 구성은 이 스크립트 없이 build.py 를 바로 돌린다')
OUT = BOOK / "build_md"
OUT.mkdir(exist_ok=True)
QC = BOOK / "qc"
QC.mkdir(exist_ok=True)

# 변환기가 쓴 원래 outline 을 qc/outline.src.json 에 보관하고 늘 그것을 읽는다.
# outline.json 은 이 스크립트가 build_md 기준으로 덮어쓰므로, 다시 돌릴 때 고친 제목을 원본으로 착각하지 않게 한다.
SRC_OUTLINE = QC / "outline.src.json"
outline = json.loads((BOOK / "outline.json").read_text(encoding="utf-8"))
if any(c["file"].startswith("../build_md/") for c in outline["chapters"]):
    if not SRC_OUTLINE.exists():
        sys.exit("outline.json 이 이미 build_md 기준인데 qc/outline.src.json 이 없다: 변환기를 다시 돌려 outline.json 을 만든다")
    outline = json.loads(SRC_OUTLINE.read_text(encoding="utf-8"))
else:
    SRC_OUTLINE.write_text(json.dumps(outline, ensure_ascii=False, indent=2), encoding="utf-8")
chs = outline["chapters"]
texts = {}
for c in chs:
    name = Path(c["file"]).name
    texts[name] = (BOOK / "chapters" / name).read_text(encoding="utf-8")

# 1. 저자 소개 카드
author_title = book.get("manuscript", {}).get("author_title", "저자 소개")
card_re = re.compile(r"^::: quote ([^\n]*)\n.*?\n:::\n(?:\s*::: lead\n:::\n)?", re.S | re.M)
front, notes = None, []
for name, md in texts.items():
    for m in card_re.finditer(md):
        t = m.group(1).strip()
        if t in (author_title, "저자 소개", "지은이") or "저자" in t:
            front = m.group(0).split("\n::: lead")[0].rstrip() + "\n"
            texts[name] = md[:m.start()] + md[m.end():]
            notes.append(f"저자 소개 카드: {name} 에서 떼어 차례 앞으로")
            break
    if front:
        break
if front is None:
    fa = BOOK / "front" / "author.md"
    if fa.exists():
        front = "::: quote 저자 소개\n" + fa.read_text(encoding="utf-8").strip() + "\n:::\n"
        notes.append("저자 소개 카드: front/author.md (원고 밖 글이면 저자 확인 항목)")
    else:
        notes.append("⚠ 저자 소개 없음 — front/author.md 를 만들거나 원고의 저자 소개 장 제목을 manuscript.author_title 에 맞춘다")

# 2. 교정·교열 승인 항목
log = ["# 교정·교열 반영 내역 (승인 항목만, 조판 사본 build_md/ 에 반영 · 원문 대조본 chapters/ 는 그대로)", ""]
bad = []
pr = QC / "proofread.json"
items = json.loads(pr.read_text(encoding="utf-8")) if pr.exists() else []
applied = 0
for i, it in enumerate(items, 1):
    if not it.get("approved"):
        continue
    f, a, b = it["file"], it["before"], it["after"]
    if f not in texts:
        bad.append(f"#{i} 파일 없음: {f}")
        continue
    n = texts[f].count(a)
    if n != 1:
        bad.append(f"#{i} {f}: 고칠 문구가 {n}번 나온다(정확히 1번이어야 함 — 앞뒤 글자를 넣어 늘린다): {a[:40]}")
        continue
    texts[f] = texts[f].replace(a, b)
    applied += 1
    log.append(f"- [{it.get('kind', '')}] {f}: 「{a}」 → 「{b}」  ({it.get('reason', '')})")
pending = sum(1 for it in items if not it.get("approved"))
log += ["", f"반영 {applied}건 · 미승인 {pending}건 · 오류 {len(bad)}건"] + [f"- {x}" for x in bad]
(QC / "proofread_applied.md").write_text("\n".join(log) + "\n", encoding="utf-8")

# 3. 구조 점검
titles = [c["title"] for c in chs]
num_re = re.compile(r"^제?\d+장\s")
pro = ("프롤로그", "들어가며")
epi = ("에필로그", "나가며", "맺음말")
st = ["# 1인 저자 기본 구조 점검", ""]
st.append(("OK " if titles and titles[0].startswith(pro) else "⚠ ") + f"첫 장 = 프롤로그: {titles[0] if titles else '(없음)'}")
st.append(("OK " if titles and titles[-1].startswith(epi) else "⚠ ") + f"끝 장 = 에필로그: {titles[-1] if titles else '(없음)'}")
mid = titles[1:-1] if len(titles) > 2 else []
odd = [t for t in mid if not num_re.match(t)]
st.append(("OK " if not odd else "⚠ ") + f"본문 장 {len(mid)}개, 장표지가 붙지 않는 제목 {len(odd)}개" + (f": {odd}" if odd else ""))
for k in ("chapter_cover", "chapter_newpage"):
    st.append(("OK " if book.get(k) else "⚠ ") + f'book.json "{k}": {book.get(k)}')
st.append(("OK " if book.get("style") == "practical-154" else "⚠ ") + f'style: {book.get("style")} (solo-basic 은 practical-154 에서만 지원)')
st += [""] + notes
(QC / "structure.txt").write_text("\n".join(st) + "\n", encoding="utf-8")

# 4. build_md · outline
for name, md in texts.items():
    (OUT / name).write_text(re.sub(r"\n{3,}", "\n\n", md).lstrip("\n"), encoding="utf-8")
if front:
    (OUT / "front-author.md").write_text(front, encoding="utf-8")
def head_title(c):
    # 승인된 교정이 장 제목(# 줄)을 실제로 바꾼 경우에만 차례·북마크 제목을 따라 바꾼다.
    # 그 밖에는 변환기가 outline 에 쓴 제목을 그대로 둔다(이스케이프·「제N장」 처리 차이로 덮어쓰지 않게).
    name = Path(c["file"]).name
    pat = re.compile(r"^# (.+)$", re.M)
    before = pat.search((BOOK / "chapters" / name).read_text(encoding="utf-8"))
    after = pat.search(texts[name])
    if before and after and before.group(1).strip() != after.group(1).strip():
        return after.group(1).strip()
    return c["title"]


new = {"chapters": [{**c, "file": f"../build_md/{Path(c['file']).name}", "title": head_title(c)} for c in chs]}
if front:
    new["front"] = "../build_md/front-author.md"
(BOOK / "outline.json").write_text(json.dumps(new, ensure_ascii=False, indent=2), encoding="utf-8")

warn = sum(1 for s in st if s.startswith("⚠"))
print(f"OK build_md/ {len(chs)}개 · 저자 소개 {'있음' if front else '없음'} · 교정 반영 {applied}건(미승인 {pending}, 오류 {len(bad)}) · 구조 경고 {warn}건 → qc/structure.txt")
if bad:
    sys.exit(1)
