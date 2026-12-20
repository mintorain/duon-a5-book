# 조판 함정과 해법 (2026-09-24 『AI 에이전트 활용 글로벌 마케팅』 실측)

게이트가 FAIL 하면 먼저 이 목록에서 같은 증상을 찾는다. 대부분 practical-a5 테마에 이미 해법이 들어 있다.

| 증상 | 원인 | 해법 |
|---|---|---|
| `file not found ... assets/author.png` 로 빌드 실패 | 사진 없는 제출 묶음인데 book.json `author_photo` 가 템플릿 기본값 그대로 | 2026-12-20 `intake_solo.py` 가 비움. 예전 책은 `author_photo` 를 null 로 |
| 매뉴얼북에서 따라 하기 단계와 화면 그림이 다른 면으로 갈라짐, G7-FRAME 드리프트 | 그림이 `placement: auto` 로 떠다님 | book.json `figure_placement: "inline"` + `figure_width_pct: 75` (solo-basic.md) |
| 모든 장 머리 위에 13mm 빈 띠, G7-FRAME 드리프트 | 북마크용 숨은 제목 `hide(block(heading))`이 heading 위아래 간격을 흐름에 남김 | `place(top + left, hide(heading(...)))` 로 흐름 밖에 |
| `layout did not converge`, 목차 쪽번호 1~2쪽 어긋남(G14-A) | `here().position()` 으로 남은 공간을 재서 pagebreak | 고정 높이 예약 블록 `block(height: 48mm, breakable:false)` + `v(-48mm)` 를 sticky 머리 **뒤**에 |
| 면 맨 위 장 머리가 36pt 내려앉음 | 예약 블록을 머리 **앞**에 두면 앞 문단 간격이 새 면으로 따라감 | 예약 블록은 머리 뒤 |
| 부 앞 짧은 꼬리 면(패널 하나만), G7-TAIL HARD | 장이 전부 패널로 끝나는 원고 + 부 강제 개면 | 부를 **전면 간지 단독 면**으로 — 앞 면은 '다음 면 통짜 블록' 밀림 면제 |
| 간지가 전면 도판으로 인식 안 됨 | 판형 크기 색면 1장이 흰 바탕과 같은 bbox → qc '가구'로 제거 | 겹치는 두 장(0~106mm, 104~210mm)으로 그림 |
| 책 끝 단독 부속 면(특별 선물) 앞 면이 짧은 꼬리 | 부속 면을 장(heading)으로 둠 | 장이 아닌 카드(`::: warn`), 카드가 면 맨 위에서 시작(2pt 이하 괘선은 객체로 안 잡힘) |
| 부속 면 앞 면이 mid HARD(밀림 면제 실패) | 카드 높이 + 3행 < 앞 면 남은 공간 | 카드를 키움(QR 42mm 등) |
| 두 장이 같은 면에서 시작하면 뒤 장 전부 G14-A 오탐 | qc_gate 가 set 기반 ch_starts 를 넘김 | 포크 qc_gate 패치(북마크 순서 정렬) 필요 — mintorain/bookforge |
| 판권면이 본문 면으로 판정 | qc 판권 식별이 "bookforge"+"조판" 문자열뿐 | 포크 qc_gate 패치: "ISBN"+("펴낸곳"\|"발행인")도 판권 |
| KoPub 으로 바꾸자 행송 16pt 로 줄어듦 | KoPub 행 상자가 작다 | 20.55pt(24행) = `body-leading: 1.597em`, 18.28pt = 1.365em |
| 목차 표제 괘선이 "차례" 글자에 붙음 | 23pt 표제의 흐름 배치 | `place()` 고정 좌표 |
| 간지 제목 "준비하/기" 음절 중간 줄바꿈 | content 본문엔 keep-words 가 안 먹음 | `show regex("\S+"): it => box(it)` |
| 짧은 프롬프트 패널이 두 면으로 쪼개짐 | breakable 패널 | measure 해서 78mm 이하면 breakable:false |
| Bash heredoc 으로 파이썬 패치 시 SyntaxError, JSON 파싱 실패 | Git Bash 가 따옴표 heredoc 안의 `\n`·`\\` 도 풀어 버림 | 이스케이프가 든 소스·JSON 은 Write/Edit 도구로 |
| Windows python 이 `/tmp/...` 를 못 찾음 | Git Bash 경로 | `cygpath -w` 로 바꿔 넘기거나 작업 폴더 상대경로 |
| refit.py 가 "해 없음" | 자간 레버는 1행 미만만 움직임 | 구조(여백·예약·간지)로 해결, 원고는 건드리지 않음 |
| 중제목이 앞 문단에 붙어 보임(실측 15pt < 문단 간격 31pt) | 제목 위 여백을 약한 v() 로 주면 앞 간격과 겹칠 때 작은 쪽으로 정리됨 | 제목 블록 자신의 `above`/`below` 로(h2-above 2.35행) |
| 장 제목 → 중제목이 68pt 로 벌어짐 | 장 제목 블록 below 와 중제목 above 가 예약 블록을 사이에 두고 더해짐 | 장 제목 뒤는 `v(ch-head-below, weak: true)` — 약한 간격이 중제목 above 를 대신 |
| 패널 뒤 문단이 3pt 로 붙음 / 패널 뒤 중제목이 23pt | 패널 뒤 간격을 없애거나 외부 v() 로 줌 | 패널 블록 자체의 `below: grid-pitch` |
| 여백을 바꾼 뒤 G7-MID(85%) 한 면 | 3줄 문단이 외톨이 줄 규칙으로 통째 이동 | refit 안 되면 여백 상수를 ±0.1행 스윕해 통과 조합 선택 |
| 여백 실측 | 눈대중 금지 | 줄 bbox 간격을 급수 쌍(9.8→11.3 등)별로 중앙값 측정 |

## 2026-09-26 『AI 거버넌스 실무지침서』(docx 원고·삽화 30점·182쪽) 추가 실측

| 증상 | 원인 | 해법 |
|---|---|---|
| 원고가 PDF가 아니라 삽화 든 docx | pdf2chapters 는 PDF 전용 | 작업 폴더 `scripts/docx2chapters.py` 참고(Heading 1/2·굵은 "제N부/제N장"·이미지+캡션 → md, 원문 대조 내장). "제3부 데이터…" 같은 본문 문장이 부 정규식에 걸리므로 **굵기+짧은 길이** 조건 필수 |
| "제N장" 제목에 CHAPTER 라벨·칩이 안 붙음 | ch-info 정규식이 `^N장` 만 | theme.typ `^제?([0-9]+)장\s` (적용 완료), 머리 표시에서만 "제N장 " 제거 — **목차에서 떼면 G14-A 제목 미발견 FAIL** |
| 소제목 많은 책(106절)에서 G7-MID 0.85~0.89 가 10면 이상 | 소제목 결속(위 2.35행+제목+아래 0.8행+2행 ≈ 6행)이 면 끝 3~4행에 안 들어감 — 원고 흐름상 필연 | 여백 스윕·refit 모두 해 없음 확인 후 **사용자 예외 승인** → `qc/gate-exceptions.json` 기록 후 final 로 복사 |
| 표지 이미지 면이 G3-FIT FAIL | 텍스트 0행 앞부속 | `pageroles.json` = `{"roles":[{"page":1,"code":"FULL_BLEED_PLATE","why":"표지"}]}` (최상위는 **객체**, 리스트 아님) |
| 최종 PDF 44MB | docx 삽화 PNG 무손실 삽입 | finalize 뒤 `doc.rewrite_images(quality=90, lossy=True, ...)` → 10MB, 200dpi 확대 판독 무손상 |
| finalize 키워드가 이전 책 것 | 하드코딩 | book.json `keywords` 배열 사용으로 수정 완료 |
| 장 끝 그림이 다음 장 면으로 흘러감 | placement:auto 부동 | theme `bf-chapter` 첫머리 `place.flush()` (적용 완료). 그림이 새 장 머리 **위**에 앉으면 정상 — 쪽 번호만으로 이탈 판정 금지 |
| 종이책 병행 도서의 선물 면 제목 | theme 에 "전자책 구매자 특별 선물" 고정 | book.json `gift_head`(theme·finalize 북마크 모두 사용) |
| 판권 ISBN 두 줄(PDF·Print) | colophon `isbn` 에 `\n` | 판권은 두 줄로 찍히고, finalize 가 메타데이터에서 ` / ` 로 바꿈 |
| 저자가 원문 수정 허용 | 무수정 검증이 깨짐 | 작업 폴더 `scripts/apply_edits.py`: edits.json(old 1회 일치) 적용 + `--verify` 로 "docx 원본 + 수정 내역 = 현재 원고" 검증, 수정 내역 md 자동 작성 |
| 특별 선물 = 부록 다운로드 웹페이지 | — | 시놀로지 `I:/edu/<폴더>` 업로드 = `https://duonedu.net/edu/<폴더>/` 즉시 공개(슬래시 없으면 301). 포털 자동 목록(build_index.py)은 `26/` 만 스캔. QR 은 `qrcode` 생성 후 PDF 렌더에서 `zxingcpp` 로 재판독 |

## 2026-09-26 『AI는 우리 브랜드를 어떻게 말하는가』(HWPX 원고·표 85개·167쪽) 추가 실측

| 증상 | 원인 | 해법 |
|---|---|---|
| 원고가 한글 HWPX, 스타일이 "바탕글" 하나 | 스타일로 역할을 못 가름 | `scripts/hwpx2chapters.py --profile` 로 (크기·전체 굵게·왼쪽 여백) 분포를 보고 역할 지정. 표·그림 문단은 크기 판정보다 먼저 |
| 차례 문단의 쪽번호·탭 뒤 글자가 사라짐 | `<hp:t>` 의 `.text` 만 읽음 — `<hp:tab/>` 꼬리 누락 | `t.text` + 자식 `tail` 까지(`t_text`) |
| 원고 맨 끝 출판사 로고 그림 | 캡션 없는 그림 | 변환기가 캡션 없는 그림은 버리고 WARN |
| `**「해당 없음」**으로` 가 굵게 안 됨(`**` 가 그대로 찍힘) | CommonMark: 문장부호로 끝난 강조 뒤에 글자가 오면 닫히지 않음 | 끝 문장부호만 굵게 밖으로 빼기(변환기 내장). 굵게 파싱 수 = 표시쌍 수 확인 |
| 6·7열 표가 음절 단위로 찢어짐, 11열 표는 판면에 불가 | rebalance 가 2~5열 표만 잡음 / A5 판면 118mm | theme: 모든 1fr 표 rebalance(열 하한 = 가장 긴 어절), 6열 이상 7.6pt, 9열 이상은 변환기가 전치 |
| 표 칸 "가져/간다" 음절 중간 줄바꿈 | Typst 한글은 음절 사이 어디서나 끊음 | 표 안 `show regex("\S+"): box` (어절 단위) + runt 비용 |
| 면 끝에 표 머리 행 + 1행만 남음 | 모든 표 breakable | 판면 55% 이하 표는 breakable:false(measure) |
| 부록 참고 자료 URL 이 판면 밖으로 | 공백 없는 라틴 문자열은 줄바꿈 기회 없음 | `show link`: 표시 글자에만 "/"·"." 뒤 zws(링크 주소는 그대로). md 에 zws 를 넣으면 원문 대조가 깨짐 |
| `show link` 안에서 `link()` 를 다시 만들자 "maximum show rule depth" | 규칙이 자기 출력에 다시 걸림 | zws 가 이미 들어 있으면 원래 동작으로 빠지는 조건 |
| 장 10여 개 책의 2쪽 차례가 텅 빔 | a5-toc 는 장만 싣고 1fr 로 펼침 | book.json `toc_depth: 2`(장+절, 여러 면). G14-A 는 통과함 |
| G8-STRETCH 69면 | 1~2줄 짧은 문단 + 문단 간격 1행 → 면의 18% 이상이 빈 줄 | `para_spacing_rows` 0.35(→ 6면, 185→167쪽). 규격 변경이라 사용자 확인 |
| 정상 양끝맞춤 줄이 오른쪽 넘침으로 잡힘 | PyMuPDF 글리프 상자가 +2.8pt(따옴표 끝 +5.2pt) | overflow_check 는 +6pt 초과만 넘침으로 셈 |
| 원고 그림 번호가 5·4·8·7·6 순 | 원고 오류 | 캡션만 바꾸면 되더라도 원고 글자 변경 — 승인 후 `fig_renumber: true` |
| 장 머리에 "01 1장 고객은…" 번호 중복 | 머리 표시에서 "제N장"만 뗌 | `^제?[0-9]+장\s+` 로 떼기(적용 완료, 차례·북마크는 원문 제목 유지) |

## 2026-10-19 황혜진 『공부가 되는 아이 곁에는 어른이 있었다』(practical-154, POD + 전자책) 추가 실측

| 증상 | 원인 | 해법 |
|---|---|---|
| 전면 색면이 판형보다 6mm 넓게 계산됨 | 154×216 을 완성 크기로 보고 재단 여유를 더함 | 154×216 은 **재단 3mm 포함**. `TT.trim` 그대로 |
| post.py 패치 두 번째 실행에서 "패치 대상 없음" / 이전 draft 로 finalize | 공용 테마가 다른 세션에서 바뀜 + `make.sh \| tail` 이 실패를 숨김 | 패치 실패는 `sys.exit`, 로그를 파일로 받고 draft 시각 확인 후 finalize. 공용 연결점이 생기면 그걸 켜고 함수만 교체 |
| 전자책 꼬리말만 좌우 반대 | 판본별로 홀짝 뒤집기 패치를 다르게 적용 | 두 판본 모두 PDF 쪽 = 쪽번호, 홀수 쪽 = 오른쪽 면이 되게 앞부속을 맞추고(전자책은 표지 뒤 빈 면) 공용 꼬리말 그대로 |
| 장표지가 왼쪽 면에 옴 | 앞 장 끝 면 홀짝에 따라 | `pagebreak(weak: true, to: "odd")` + `<bf-pre>`/`<bf-chs>` 표지로 빈 면 꼬리말 생략 |
| 판권이 오른쪽 면 / 종이책 홀수 쪽 | 장표지·빈 면 추가로 쪽수 변동 | finalize 에서 홀수면 판권 앞 빈 면 |
| 장표지 추가 뒤 표지 책등이 그대로 | 표지는 내지 쪽수에서 책등을 계산 | 내지를 다시 만들면 펼침 표지도 다시 만들고 파일명 크기 갱신 |
| post.py 에 넣은 `"\n"` 이 실제 줄바꿈이 돼 SyntaxError | heredoc·패치 문자열 이스케이프 | `chr(10)` 사용 |
| 차례 표지·장표지 그림 요소가 바닥에서 뜸 | 비스듬한 바닥선 y 를 x 위치에서 계산 안 함 | 바닥선 y(x) = (H−30) − 32·x/W mm 로 뿌리 위치 계산 |
