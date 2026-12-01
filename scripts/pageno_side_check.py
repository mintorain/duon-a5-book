#!/usr/bin/env python3
"""쪽번호 좌우 검사: PDF 쪽 기준 홀수 = 오른쪽, 짝수 = 왼쪽(바깥쪽). 전자책·POD 공통.
사용: python pageno_side_check.py a.pdf [b.pdf ...]
아래 12% 띠에서 숫자를 찾는다. 인쇄 번호 ≠ PDF 쪽인 쪽(차례·뒷표지 등)은 오탐이라 따로 표시만 한다.
위반 0 이어야 통과. (2026-11-06 교보 POD 반려 기준)"""
import re, sys
import pymupdf
rc = 0
for f in sys.argv[1:]:
    d = pymupdf.open(f); bad = []; skip = []
    for i, p in enumerate(d):
        W, H = p.rect.width, p.rect.height
        ws = [w for w in p.get_text("words") if w[1] > H * 0.88 and re.fullmatch(r"\d{1,3}", w[4])]
        if not ws: continue
        w = ws[0]
        if int(w[4]) != i + 1: skip.append(i + 1); continue
        side = "R" if (w[0] + w[2]) / 2 > W / 2 else "L"
        if side != ("R" if (i + 1) % 2 else "L"): bad.append(i + 1)
    print(f"{f}: {d.page_count}쪽 · 위반 {len(bad)} {bad[:15]} · 제외(번호≠쪽) {skip[:10]}")
    rc |= bool(bad)
sys.exit(rc)
