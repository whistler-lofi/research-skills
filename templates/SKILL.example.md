---
name: skill-name
description: 무엇을 받아 무엇을 남기는지 한 문장. 사용자가 "…" · "…" 라고 할 때 쓴다.
---

# skill-name

입력 → 처리 → 결과

- 결과: `<저장 위치>` — 무엇이 남는지
- 핵심 개념: 이 skill 에서만 쓰는 말 한 줄

## 순서

"…" · `/skill-name` → 1단계부터. 명령은 `python <skill-name>/scripts/<스크립트>.py …`

| # | 단계 | Goal | Approach | Common error |
|---|---|---|---|---|
| 1 | 단계 이름 | 끝나면 무엇이 참인가 | 명령 · 도구 · 판단 기준 · 누가 | 실제로 틀렸던 것 → 고치는 법 |
| 2 |  |  |  |  |
| 3 | 검사 | 형식이 맞다 | `check` 통과 | — |

## 반드시 지킬 것

- 사람이 정할 것 → AI 는 초안만
- 어기면 결과가 틀리는 것만, 5줄 이내

## 더 보기

| 파일 | 열 때 |
|---|---|
| `references/format.md` | 기록 형식 · check 실패 · 막힐 때 |
| `references/config.md` | 설정 키 · 명령 목록 |
