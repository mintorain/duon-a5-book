// 두온교육 1인 저자 앞표지: 챗GPT 이미지(assets/cover-gpt.png) + 두온교육 출판사 로고.
// 책 폴더 tools/ 에 복사한 뒤(책 폴더에서):
//   typst compile --root . --font-path ~/bookforge/assets/fonts --ignore-system-fonts --ppi 300 tools/cover_art.typ assets/cover.png
// 면 크기 = book.json page.w·h(없으면 154×216, practical-154 판형). 그림은 비율이 달라도 면을 꽉 채우고(cover)
// 넘치는 위아래(또는 좌우)만 잘린다. 그래서 생성 프롬프트에서 가장자리 8% 안에는 글자를 두지 않게 한다.
// book.json "cover_art" (모두 선택):
//   "logo_pos": "bottom-center" | "bottom-left" | "bottom-right"   기본 bottom-center
//   "logo_h_mm": 6.5        로고 높이
//   "logo_bottom_mm": 12    판 아래 끝에서 로고 상자 아래 끝까지
//   "logo_pill": true       로고 뒤 흰 둥근 상자(어두운 그림 위에서도 로고가 보이게)
#let book = json("../book.json")
#let pg = book.at("page", default: (:))
#let W = pg.at("w", default: 154) * 1mm
#let H = pg.at("h", default: 216) * 1mm
#let ca = book.at("cover_art", default: (:))
#let pos = ca.at("logo_pos", default: "bottom-center")
#let lh = ca.at("logo_h_mm", default: 6.5) * 1mm
#let lb = ca.at("logo_bottom_mm", default: 12) * 1mm
#let pill = ca.at("logo_pill", default: true)
#set page(width: W, height: H, margin: 0mm, fill: rgb(book.at("cover_bg", default: "#00162c")))

#place(top + left, image("../assets/cover-gpt.png", width: W, height: H, fit: "cover"))

#let logo = image("../assets/" + book.at("publisher_logo", default: "logo_duon.png"), height: lh)
#let mark = if pill { box(fill: white, radius: lh * 0.9, inset: (x: lh * 0.9, y: lh * 0.45), logo) } else { logo }
#let al = if pos == "bottom-left" { bottom + left } else if pos == "bottom-right" { bottom + right } else { bottom + center }
#let dx = if pos == "bottom-left" { 12mm } else if pos == "bottom-right" { -12mm } else { 0mm }
#place(al, dx: dx, dy: -lb, mark)
