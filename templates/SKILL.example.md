---
name: skill-name
description: 무엇을 받아 무엇을 남기는지 한 문장. 사용자가 "…" · "…" 라고 할 때 쓴다.
---

# skill-name

입력 → 처리 → 결과

## Input / Output

| 구분 | 내용 |
|---|---|
| Input | 사용자가 주는 것 · 선택 입력 |
| Output | 무엇이 남는가 |
| Output path | `<저장 위치>` |

## Output format

| 열 · 항목 | 값 |
|---|---|
|  |  |

결과물을 읽고 쓰는 데 매번 필요한 것만. 세부 규칙은 `references/format.md`

## 순서

"…" · `/skill-name` → 1단계부터. 명령은 `python <skill-name>/scripts/<스크립트>.py …`

| # | 단계 | Goal | Approach |
|---|---|---|---|
| 1 | 단계 이름 | 끝나면 무엇이 참인가 | 명령 · 도구 · 판단 기준 · 누가 |
| 2 |  |  |  |
| 3 | 검사 | 형식이 맞다 | `check` 통과 |

## 반드시 지킬 것

- 사람이 정할 것 → AI 는 초안만
- 어기면 결과가 틀리는 것만, 5줄 이내

## 예외 상황

실제로 돌려 보고 나온 것만. 처음엔 비어 있어도 된다

| 상황 | 처리 |
|---|---|
|  |  |

스크립트가 내는 오류 · 경고와 그 처리 → `references/exceptions.md`

## 더 보기

| 파일 | 열 때 |
|---|---|
| `references/format.md` | 형식 세부 규칙 |
| `references/exceptions.md` | 오류 · 경고가 났을 때 |
| `references/config.md` | 설정 키 · 명령 목록 |
