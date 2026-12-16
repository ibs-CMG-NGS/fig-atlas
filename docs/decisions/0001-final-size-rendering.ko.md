# 0001. 그림은 최종 인쇄 크기(A4 페이지 프리셋)로 1:1 그린다

- 상태: 채택
- 날짜: 2026-09-30

## 배경

같은 config 글자 크기가 그림마다 다르게 보였다. 그림마다 캔버스 크기가 달랐기 때문이다(22–28 inch 캔버스를 그린 뒤 축소). 2026-09-30 인쇄 감사에서 compendium 그림은 26–38% 배율로 인쇄되었다. 가장 작은 글자는 2–3 pt였고, 어떤 그림은 A4 7쪽 높이였다. 대상 저널은 아직 정해지지 않았고, 논문은 여러 저널에 다시 투고되곤 한다.

## 결정

- 그림은 축소하지 않고 **최종 인쇄 크기로 1:1** 그린다.
- 기본 페이지는 A4 세로·좁은 여백이다(`styles/page_a4_portrait_narrow.yaml`, 본문 184.6 × 271.6 mm). 여기에 `styles/print.yaml`(본문 7 pt, 눈금 6 pt, 패널 태그 10 pt; 최소 5 pt 글자, 0.25 pt 선)을 겹친다.
- 저널이 정해지면 그 지침을 `styles/journal_<name>.yaml` 프리셋으로 만든다. 헤더에는 출처 URL과 확인 날짜를 적는다.
- 탐색 프로젝트(약 44개)는 필요할 때만 옮긴다.

## 결과

- config의 pt 값이 인쇄된 크기와 같아져, 연구자가 숫자만 보고 결과를 예측할 수 있다.
- compendium 6개 그림이 모두 A4 한 쪽, 배율 1.00에 들어간다. 넘치는 그림은 나누거나, 줄이거나, 보충 표로 돌린다.
- 지키는 장치: `figrism/page.py`(`PageSpec`, `save_page_figure`), `figrism/print_check.py`, `figrism audit-print`, `figrism build --preflight`(최소 글자·선 크기, 한 쪽 초과). `figrism new project`의 골격도 페이지 크기로 그린다.
