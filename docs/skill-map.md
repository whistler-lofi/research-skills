---
name: skill-map
description: skill 끼리 어떤 파일을 사이에 두고 이어지는지. 누가 쓰고 누가 읽는지
---

# skill 관계도

skill 끼리 서로를 부르지 않는다. 같은 파일을 쓰고 읽어서 이어진다.
그래서 하나만 써도 돌아가고, 셋을 같이 쓰면 하루가 이어진다.

## 그림

```
                      ┌─────────────────────────┐
       memo ──써──▶   │  daily/backlog.md       │ ◀──써── wrapup
                      │  할 일 · 생각/아이디어  │
      start ◀─읽──    └─────────────────────────┘
                                  │
                                  ▼
                      ┌─────────────────────────────┐
                      │  daily/<달>/<주>.md         │
      start ──써──▶   │    ## 날짜                  │
                      │      ### 계획     ← start   │
     wrapup ──써──▶   │      ### 마무리   ← wrapup  │
      start ◀─읽──    │      ### 질문     ← wrapup  │
                      └─────────────────────────────┘
```

## 파일

| 파일 | 무엇 | 쓰는 쪽 | 읽는 쪽 |
|---|---|---|---|
| `daily/backlog.md` | 아직 안 한 일과 아이디어 | memo, wrapup | start |
| `daily/<달>/<주>.md` | 그날 계획과 기록 | start(계획), wrapup(마무리·질문) | start, wrapup |
| `PROJECT.md` | 연구 설명 | 사용자 | start(기록이 없을 때), literature-search |
| `.research-skills.yml` | 경로 설정 | 사용자 | 전부 |

## 하루 순서

| 때 | skill | 읽는 것 | 쓰는 것 |
|---|---|---|---|
| 아침 | daily-research-start | 어제 기록, backlog.md 목록 | 주간 md `### 계획` |
| 낮 | memo | 없음 | backlog.md 목록 |
| 저녁 | daily-research-wrapup | 오늘 계획, backlog.md 목록 | 주간 md `### 마무리` · `### 질문`, backlog.md 목록 |

## 규칙

- backlog.md 목록을 채우는 건 memo, 비우는 건 wrapup. start 는 읽기만 한다.
- 고른 것과 끝낸 것은 다르다. 아침에 고른 항목도 저녁에 완료 조건을 채웠을 때만 완료로 표시한다.
- `### 계획` 은 아침의 의도다. 저녁에 고치지 않고, 판단은 `### 마무리` 에 따로 쓴다.
- 기록이 8주 안에 없으면 start 가 `PROJECT.md` 를 읽는다. 기록이 있으면 읽지 않는다.

## literature-search 는 따로 돈다

`daily/literature/<주제>/` 안에서만 쓰고 읽는다. backlog.md 목록도 주간 md 도 건드리지 않는다.
겹치는 것은 `PROJECT.md` 하나다. 두 skill 이 같은 파일에서 연구 설명을 읽는다.

## 더 보기

| 파일 | 언제 |
|---|---|
| `docs/skill-writing.md` | 새 skill 을 쓸 때 |
| `docs/design-principles.md` | skill 을 만들지 말지 정할 때 |
| `docs/testing.md` | 스크립트를 고친 뒤 |
