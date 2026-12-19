// 두온교육 1인 저자 뒷표지: 챗GPT 이미지(assets/backcover-gpt.png) + 두온교육 출판사 로고 + ISBN 바코드 자리.
// 책 폴더 tools/ 에 이 파일과 barcode.typ 를 복사한 뒤(책 폴더에서):
//   typst compile --root . --font-path ~/bookforge/assets/fonts --ignore-system-fonts tools/backcover_art.typ qc/backcover.pdf
//   (확인용 그림: --ppi 150 … qc/backcover.png)
// 바코드: book.json "back": {"isbn": "13자리 숫자", "addon": "5자리 부가기호", "price": "15,000"}
//   isbn 이 없으면 흰 상자에 「ISBN 바코드 자리」만 찍는다(ISBN 확정 뒤 다시 렌더).
//   생성 그림에서도 오른쪽 아래 바코드 자리(약 62×44mm)는 비워 두게 프롬프트를 쓴다.
// book.json "backcover_art" (모두 선택): "logo_h_mm": 6, "logo_pill": true, "barcode_right_mm": 12, "barcode_bottom_mm": 14
#import "barcode.typ": barcode
#let book = json("../book.json")
#let pg = book.at("page", default: (:))
#let W = pg.at("w", default: 154) * 1mm
#let H = pg.at("h", default: 216) * 1mm
#let ba = book.at("backcover_art", default: (:))
#let bk = book.at("back", default: (:))
#let lh = ba.at("logo_h_mm", default: 6) * 1mm
#let pill = ba.at("logo_pill", default: true)
#let br = ba.at("barcode_right_mm", default: 12) * 1mm
#let bb = ba.at("barcode_bottom_mm", default: 14) * 1mm
#set page(width: W, height: H, margin: 0mm, fill: rgb(book.at("cover_bg", default: "#00162c")))
#set text(font: "KoPubWorldDotum", lang: "ko")

#place(top + left, image("../assets/backcover-gpt.png", width: W, height: H, fit: "cover"))

// 로고: 왼쪽 아래, 바코드 상자 아래 끝과 같은 높이
#let logo = image("../assets/" + book.at("publisher_logo", default: "logo_duon.png"), height: lh)
#place(bottom + left, dx: 12mm, dy: -bb,
  if pill { box(fill: white, radius: lh * 0.9, inset: (x: lh * 0.9, y: lh * 0.45), logo) } else { logo })

// 바코드 + 정가: 오른쪽 아래 흰 상자(인쇄·판독 여백 포함)
#let isbn = bk.at("isbn", default: none)
#let isbn = if isbn != none { isbn.replace("-", "") } else { none }
#let price = bk.at("price", default: none)
#place(bottom + right, dx: -br, dy: -bb, box(fill: white, radius: 1.2mm, inset: (x: 2mm, y: 2mm), {
  set par(justify: false, spacing: 0pt)
  if isbn != none and isbn.len() == 13 { barcode(isbn, bk.at("addon", default: none)) } else {
    box(width: 52mm, height: 30mm, stroke: 0.4pt + rgb("#999999"), align(center + horizon,
      text(size: 8pt, fill: rgb("#555555"), [ISBN 바코드 자리])))
  }
  // 정가가 없거나 자리표시("NN")면 정가 줄을 찍지 않는다(확정 뒤 다시 렌더)
  if price != none and not str(price).contains("NN") {
    v(1.2mm)
    align(right, text(size: 9pt, weight: "bold", fill: black, bottom-edge: "descender", [값 #(price)원]))
  }
}))
