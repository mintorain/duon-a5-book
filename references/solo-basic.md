# 1인 저자 기본 구조 (book.json "layout": "solo-basic", 2026-12-19 이신우 확정)

## 책 구성

| 순서 | 구성 | 만드는 곳 |
|---|---|---|
| 1 | 표지 | 챗GPT 이미지(`assets/cover-gpt.png`) + 두온교육 출판사 로고 → `tools/cover_art.typ` → `assets/cover.png` |
| 2 | 저자 소개 | 원고의 저자 소개 장(없으면 `front/author.md`) → `assemble_solo.py` 가 차례 앞 카드로 |
| 3 | 목차 | 테마 차례(장·프롤로그·에필로그). **면 수 자동**: 한 면에 들어가면 한 면, 넘치면 두 면, 그래도 넘치면 세 면(`"toc_pages": "auto"`, solo-basic 기본). `toc_depth: 2` 면 절까지 넣고 면을 넘겨 흐른다 |
| 4 | 프롤로그 | 원고 첫 장. 제목이 「프롤로그…」「들어가며…」 |
| 5 | 본문 | 장마다 **장표지**(`chapter_cover`) → 본문, **장마다 새 면**(`chapter_newpage`). 장 제목은 「N장 …」 또는 「제N장 …」 |
| 6 | 에필로그 | 원고 끝 장. 「에필로그…」「나가며…」「맺음말」 |
| 7 | 판권 | 두온 판권 양식(`colophon`) |
| 8 | 뒷표지 | 챗GPT 이미지(`assets/backcover-gpt.png`, 바코드 자리 비움) + 로고 + ISBN 바코드 → `tools/backcover_art.typ` → `qc/backcover.pdf` → `finalize_pdf.py` 가 맨 끝에 붙임 |

- 속표지는 없다. 필요하면 book.json `"title_page": true`
- 스타일은 **practical-154 만** 지원(154×216, 쪽번호 = PDF 면 번호, 홀수 오른쪽·짝수 왼쪽)
- layout 키가 없으면 종전 구성(표지 → 속표지 → 차례 → 저자 소개 → 본문 → 판권)과 같게 조판된다(2026-12-19 견본 24면 그림 대조 같음)

## book.json 필수 키 (templates/book-solo.json 이 기본값)

```json
"style": "practical-154", "layout": "solo-basic",
"chapter_cover": true, "chapter_newpage": true, "chapter_numbering": "korean", "page_numbering": "physical",
"back": {"isbn": "13자리(확정 뒤)", "addon": "5자리 부가기호", "price": "15,000"},
"cover_art": {"logo_pos": "bottom-center", "logo_h_mm": 6.5, "logo_bottom_mm": 12, "logo_pill": true},
"backcover_art": {"logo_h_mm": 6, "barcode_right_mm": 12, "barcode_bottom_mm": 14}
```

- 저자 사진: `assets/author.png` 가 없으면 `intake_solo.py` 가 `author_photo` 를 null 로 비운다(사진 없이 저자 소개만 그림). 사진이 나중에 오면 다시 접수하면 채워진다

### 매뉴얼북(화면 그림이 많은 따라 하기 책) 선택 키 (2026-12-20 연습 원고 실측)

```json
"figure_placement": "inline"
```
- `figure_placement: "inline"`: 그림을 위·아래로 떠다니게 하지 않고 본문 그 자리(따라 하기 단계 바로 아래)에 두고, 위아래 간격을 격자 0.75행으로 묶는다. 기본값 `auto` 로 두면 그림이 다음 면 머리로 밀려 단계와 그림이 떨어지고 G7-FRAME 드리프트가 난다
- `figure_width_pct`(선택): 판면 폭 대비 %. 지정하지 않으면 100%. 연습 원고에서는 100% 가 품질 검사 실패가 가장 적었고(장 끝 꼬리 1건) 화면 글자도 가장 잘 읽혔다. 화면이 세로로 긴 그림만 많은 책이면 80~90 을 시험한다
- 짧은 장의 끝 면이 덜 차는 G7-TAIL 은 분량 문제다. 문장을 늘리거나 줄여 맞추지 않고, 저자(수업에서는 강사) 확인 뒤 `pageroles.json` 에 `{"page": N, "code": "CH_CLOSE_APPROVED", "why": "…", "anchor": "그 면의 실제 문장"}` 을 넣는다. 그래야 `qc_gate` 가 PASS 하고 `final/` 을 만든다(`finalize_pdf.py` 는 `final/` 만 읽음)
- 표 캡션: 원고가 `[표] 표 1 제목` 처럼 번호를 직접 쓰면 엔진은 자동 번호를 붙이지 않는다(2026-12-20 이전에는 「표 3-1 표 1」로 두 번 찍힘)

## 표지 이미지 (챗GPT)

생성 경로는 둘 중 하나. 결과 파일 이름만 맞추면 뒤 단계는 같다.
- **A. 힉스필드 GPT Image(챗GPT 이미지 엔진)**: `generate_image` model `gpt_image_2_6`, `aspect_ratio: "2:3"`, use_case `ads_social`, **`resolution: "4k"`, `quality: "high"`**(장당 3.25크레딧). 2026-12-19 실측: 옵션 없음 688×1024, `2k` 1360×2048(154×216mm 에서 약 224ppi)로 인쇄 300ppi(1819×2551)에 모자람. 4k 는 비용만 확인했고 결과 크기는 아직 실측 전이라 받으면 크기부터 확인. 모자라면 `upscale_image`(4k)
- **B. 챗GPT 앱**: 아래 프롬프트를 붙여넣고 받은 그림을 저장

| 파일 | 넣을 곳 |
|---|---|
| 앞표지 그림 | `assets/cover-gpt.png` |
| 뒷표지 그림 | `assets/backcover-gpt.png` |

⚠️ 원본 그림을 `cover-art.png`·`cover.png` 로 두지 않는다. build.py 가 그 이름을 표지로 바로 집어 가 로고가 빠진다(2026-12-19 실측).

### 앞표지 프롬프트 틀

```text
Korean nonfiction book FRONT cover, portrait 2:3. Title in large bold Korean sans-serif: "<제목>".
Subtitle smaller below: "<부제>". Author line: "<저자> 지음".
<주제에 맞는 그림·색 설명: 예) deep navy background, warm golden morning-sun circle, flat illustration of a desk with laptop>.
Keep all text inside the central 84% of the width and away from the top and bottom 8% edges.
Leave the bottom 14% of the cover as calm empty background with no text and no logo (a publisher logo will be added later).
Do not draw any publisher logo, barcode, or extra text. Spell every Korean character exactly as given.
```

### 뒷표지 프롬프트 틀

```text
Korean nonfiction book BACK cover, portrait 2:3, same style as the front cover (<앞표지 색·소재>).
Upper area: short Korean hook line in bold: "<한 줄 카피>". Below it two short lines of smaller Korean text: "<소개 1>" and "<소개 2>".
IMPORTANT: leave the entire lower-right corner (right 45% of width, bottom 25% of height) as a completely empty plain background area
with nothing in it, reserved for an ISBN barcode. Also leave the lower-left corner empty for a publisher logo.
No barcode, no logo, no price, no other text. Keep text away from the top 8% edge. Spell every Korean character exactly as given.
```

뒷표지 카피·앞표지 카피는 원고 밖 글이라 사용자 확인 항목. 생성 뒤 한글 글자를 그림에서 한 자씩 확인한다(틀리면 다시 생성).

## 검증 기준 (2026-12-19 견본 실측)

- 면 순서: 표지 → 저자 소개 → 차례 → 프롤로그 → [장표지 → 본문] × N → 에필로그 → 판권 → 뒷표지, 빈 면 없음
- 북마크 1단: 표지 · 저자 소개 · 차례 · 프롤로그 · 장 … · 에필로그 · 판권 · 뒷표지
- 바코드: `zxingcpp.read_barcodes(img, ean_add_on_symbol=zxingcpp.EanAddOnSymbol.Read)` 로 ISBN + 부가기호 판독(400ppi 렌더)
- `"page_numbering": "physical"` 필수: practical-154 쪽번호는 PDF 면 번호 그대로(되감지 않음)라, 이 키가 없으면 qc_gate G14-A 가 차례 숫자를 본문 1쪽 기준으로 잘못 따져 FAIL 한다(조판 결과는 키 유무와 같음, 2026-12-19 실측)
- qc_gate 에 남는 것: **G7-TAIL**(장마다 새 면이라 장 끝 면이 짧음). 목록으로 사용자 승인 후 `qc/gate-exceptions.json`. 게이트가 FAIL 이면 `final/` 의 옛 PDF 를 지우는 것은 원래 동작이다(마무리는 게이트 통과 뒤에)
- 게이트 PASS 면 게이트가 `final/<폴더명>.pdf` 를 만든다. 예외가 남으면 승인을 `qc/gate-exceptions.json` 에 적은 뒤 `draft/book.pdf` 를 `final/<폴더명>.pdf` 로 손으로 복사하고 `finalize_pdf.py` 를 돌린다(SKILL.md 7단계와 같음)
- 속표지(`"title_page": true`): 표지 → 속표지 → 저자 소개 → 차례, 북마크 「속표지」 2면(2026-12-19 견본 29면 확인)
- 저자 소개 면은 쪽번호를 찍지 않는다(번호 없는 차례 앞이라서, 테마가 layout 으로 가른다)
