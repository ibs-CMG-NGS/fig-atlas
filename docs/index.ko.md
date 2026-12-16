# Figrism

*FIGures Reproducible In Scientific Manuscripts* · 피그리즘

논문 그림을 **설정(config)으로 그리고, 인쇄 전에 검사하고, 출처를 기록하고, 논문의 생애주기(탐색 → 논문 그림 → 은퇴)에 따라 관리하는** 도구입니다. 분야와 무관한 코어에 분야 팩(오믹스 등)을 더해 씁니다.

- **그림은 config로 조정합니다.** 색·크기·임계값·레이아웃이 모두 주석 달린 YAML에 있어, 파이썬을 읽지 않고도 바꿀 수 있습니다.
- **인쇄 크기 그대로 그립니다.** A4 본문 폭에 1:1로 그리고, `--preflight`가 글자 겹침·잘림·최소 크기·색각이상 구분·폰트를 검사합니다.
- **출처가 남습니다.** 그림마다 입력 데이터·코드·파라미터의 해시가 기록되고, 데이터가 바뀌면 어떤 그림이 낡았는지 알려 줍니다.
- **절차는 명령입니다.** 프로젝트 생성, 데이터 반입, 승격, 은퇴가 `figrism` 명령이고, AI 에이전트는 같은 명령을 MCP 도구로 부릅니다.

## 어디서 시작할까

| 하고 싶은 일 | 문서 |
|---|---|
| 이 도구가 무엇이고 어떻게 쓰는지 알고 싶다 (연구자용, 비전문가 대상) | [연구자 안내서](guide/00-how-to-read.md) |
| 처음 써 본다 | [튜토리얼: 첫 그림 (15분)](tutorials/first_figure.md) |
| 내 데이터를 그림으로 | [데이터 번들 계약서](contracts/README.md) → `figrism ingest bundle` |
| 현미경·블롯 이미지 그림 | [튜토리얼: 현미경 이미지 그림](tutorials/imaging_figure.md) |
| 그림 옆에 둘 요약 표 그리기 | [요약 표 그리기](howto/tables.md) |
| AI 에이전트와 함께 쓴다 | [AI 에이전트 연결](howto/ai_agents.md) |
| 다른 분야에 쓴다 | [새 분야 팩 만들기](howto/new_domain_pack.md) |
| 논문 그림을 조립한다 | [그림의 생애주기](guide/12-lifecycle.md) |
| 왜 이렇게 설계했나 | [설계 결정 (ADR)](decisions/README.md) |

명령은 `figrism --help`로 모두 볼 수 있습니다. 저장소의 규칙(사람과 AI 모두에게)은 [`AGENTS.md`](../AGENTS.md)에 있습니다.
