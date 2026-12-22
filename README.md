# duon-a5-book (편집팀용)

> **© 2026 두온교육(주). All rights reserved.**
> **수정·변경 금지, 상업적 이용 금지.** 오픈소스가 아닙니다. 자세한 조건은 [저작권 및 이용 조건](#저작권-및-이용-조건)을 확인하세요.

> 저자가 자기 원고를 쓰고 점검해 제출하는 스킬은 공개 저장소 [duon-author-writer](https://github.com/mintorain/duon-author-writer) 에 있습니다. 저자가 보낸 제출 묶음(zip)은 `scripts/intake_solo.py` 로 접수합니다.

두온교육 전자책 제작 스킬(Claude Code · 클로드 데스크탑 Code 탭 · 코덱스). 저자 원고(제출 묶음 zip, PDF, 한글 HWPX)를 원문 무수정으로 옮겨 bookforge 스타일로 조판하고, QC 게이트·북마크·판권·도서정보까지 마칩니다. 사용법과 절차는 [SKILL.md](SKILL.md).

| 책 구성 | 크기 · 스타일 | 언제 |
|---|---|---|
| **1인 저자 기본 구조** (`layout: solo-basic`, 2026-12-19 기본값) | 154×216mm · `practical-154` | 표지 → 저자 소개 → 차례 → 프롤로그 → 장표지 + 본문 → 에필로그 → 판권 → 뒷표지. `templates/book-solo.json` 으로 시작 |
| 종전 A5 구성 | 148×210mm · `practical-a5` | 기존 A5 전자책을 같은 모양으로 다시 낼 때. `templates/book.json` |

## 설치

클로드 데스크탑을 쓰면 Code 탭(Pro 요금제 이상)에서 작업 폴더를 연 뒤 아래 내용을 「설치해 줘」라고 붙여 넣어도 됩니다. Code 탭과 Claude Code 는 같은 스킬 폴더(`~/.claude/skills`)를 씁니다.

```bash
# 1) 스킬 (저자용 원고 작성 스킬도 함께). 쓰는 AI 쪽만 실행
# Claude Code
git clone https://github.com/mintorain/duon-a5-book ~/.claude/skills/duon-a5-book
git clone https://github.com/mintorain/duon-author-writer ~/.claude/skills/duon-author-writer
# 코덱스
git clone https://github.com/mintorain/duon-a5-book ~/.agents/skills/duon-a5-book
git clone https://github.com/mintorain/duon-author-writer ~/.agents/skills/duon-author-writer

# 2) 조판 엔진(bookforge 포크, practical-154 · practical-a5 스타일 팩 포함)
git clone https://github.com/mintorain/bookforge ~/bookforge
git -C ~/bookforge checkout feature/practical-a5

# 3) 서체 — KoPubWorld 돋움(재배포 불가라 저장소에 없음)
#    한국출판인회의 배포본을 받아 아래 이름으로 둔다
#    ~/bookforge/assets/fonts/KoPubWorldDotum-{Light,Medium,Bold}.ttf

# 4) 의존성: Git, Typst 0.14 이상, Python 3.9 이상 + PyMuPDF·markdown-it-py·lxml(HWPX)·zxing-cpp(바코드 판독)
#    (bookforge SKILL.md '실행 전 점검'). Windows 는 환경 변수 PYTHONUTF8=1
```

코덱스에서는 `$duon-a5-book` 으로 부르거나 「원고를 A5로 조판해줘」라고 말합니다. 목록에 안 보이면 코덱스를 다시 시작합니다. 이미 `~/.codex/skills/duon-a5-book` 에 설치했다면 두 번 뜨지 않도록 한 곳에만 둡니다. 윈도우에서는 Git Bash 가 필요합니다.

## 구성

| 경로 | 내용 |
|---|---|
| `SKILL.md` | 10단계 제작 절차, 디자인 규격 |
| `agents/openai.yaml` | 코덱스 표시 이름과 호출 설정 |
| `scripts/` | `intake_solo.py` 저자 제출 묶음 접수·글자 대조 · `assemble_solo.py` 1인 저자 기본 구조 조립 · `profile_pdf.py` 원고 실측 · `pdf2chapters.py` PDF 변환·원문 검증 · `hwpx2chapters.py` HWPX 실측(`--profile`)·변환·원문 검증 · `overflow_check.py` 줄넘침·표 칸 조각 줄 검사 · `montage.py` 몽타주 · `finalize_pdf.py` 북마크·문서 정보 |
| `templates/book-solo.json` | 1인 저자 기본 구조 책 설정 틀(기본) |
| `templates/book.json` | 종전 A5 책 설정 틀(두온교육 판권 표준 포함) |
| `templates/cover.typ` | 표지 이미지가 없을 때 쓰는 타이포 표지(book.json 에서 글자를 읽음) |
| `references/` | `pitfalls.md` 조판 함정과 해법 · `publishing.md` 삭제 기준·판권·표지·도서정보·라이선스 |
| `LICENSE` | 저작권 및 이용 조건 전문 |
| `assets/logo_duonedu.png` | 두온교육 로고 |

## 저작권 및 이용 조건

**© 2026 두온교육(주). All rights reserved.** 이 저장소의 저작권은 두온교육(주)에 있습니다.

| 구분 | 가능 여부 |
|---|---|
| 개인 학습·비상업적 목적으로 원본 그대로 사용 | 가능 |
| 두온교육이 발행하는 도서 제작 | 가능 |
| 내용 수정·변경, 2차적 저작물 제작 | **불가** |
| 판매, 유료 강의·유료 서비스·영리 업무 등 상업적 이용 | **불가** |
| 저작권 표시 삭제·변경 | **불가** |

- 두온교육 로고는 두온교육의 자산이며 두온교육 도서에만 씁니다.
- `references/bookforge-*.patch` 2개는 [bookforge](https://github.com/gongnyang/bookforge)(© 2026 gongnyang, MIT)를 바탕으로 한 파일이라 위 조건이 아니라 MIT 라이선스를 따릅니다.
- 조판한 책의 원고 권리는 각 저자에게 있습니다.

금지된 이용이 필요하면 두온교육(주)의 사전 서면 허락을 받아야 합니다. 전문은 [LICENSE](LICENSE)에 있습니다.

문의: 두온교육(주) 070-5089-5960
