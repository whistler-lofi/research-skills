# SKILL.md 작성법 — skill 을 쓸 때 이렇게 쓴다

[design-principles.md](design-principles.md) = 쓰기 전에 **무엇을 정할지** 7가지 질문.
이 문서 = 정한 것을 **어디에 어떻게 쓸지**.
빈 양식 → [templates/SKILL.example.md](../templates/SKILL.example.md). 좋은 예 → `skills/literature-search/`

---

## 1. 먼저 알아 둘 것 — 에이전트는 skill 을 세 번에 나눠 읽는다

| 단계 | 읽는 것 | 언제 |
|---|---|---|
| 1 | `description` 한 줄 | 늘. skill 이 수십 개여도 이것만 |
| 2 | SKILL.md 본문 | 요청이 description 과 맞을 때 |
| 3 | `references/` · `scripts/` | 본문이 가리킬 때만 |

여기서 규칙 세 개가 나온다

- **description = 스위치** → 부실하면 skill 이 있어도 안 불린다. 사용자가 실제로 쓸 말을 넣는다
- **SKILL.md 는 짧게** → 본문 전체가 매번 맥락을 차지한다. 자주 안 쓰는 것은 `references/` 로
- **본문이 가리키지 않는 파일 = 없는 파일** → 스크립트 · 참고 파일은 본문에서 이름을 부른다

## 2. 폴더 구조

```
skills/<이름>/
  SKILL.md              ← 한 화면 · 100줄 안. 에이전트가 매번 읽는다
  references/           ← 필요할 때만 여는 자세한 내용
    format.md           ← 기록 형식 · 필드 중 SKILL.md 에 안 넣은 것
    sources.md          ← 바깥 도구 · 자료원 쓰는 법 & 한계        — 있을 때만
    exceptions.md       ← 스크립트가 내는 오류 · 경고 메시지와 처리
    config.md           ← 설정 키 · 명령 목록
  scripts/              ← 매번 같아야 하는 일: 검사 · 합치기 · 빌드
  templates/            ← 출력 양식
  examples/sample-project/  ← 가상 데이터. 테스트 입력 — 사람이 쓴다
```

- `references/` 파일 이름은 내용대로. 위 넷은 출발점일 뿐 → 필요 없으면 안 만든다
- `examples/` 는 에이전트가 아니라 사람 · 테스트용 → SKILL.md 에서 가리키지 않아도 된다

## 3. SKILL.md 의 모양

차례는 읽는 사람이 묻는 순서로 둔다. 이게 뭐지, 뭘 받아 뭘 남기지, 판단 기준이 뭐지, 뭘 하지, 안 되는 건, 어긋나면, 결과물은 어떻게 생겼지.

| 블록 | 내용 | 분량 |
|---|---|---|
| frontmatter | `name`, `description` | description 2~4문장 |
| 요약 | 무엇을 받아 무엇을 만드는지. 단계를 나열하지 않는다 | 2~3줄 |
| Input / Output | Input, Output, Output path 세 줄 표 | 3줄 |
| 핵심 개념 | 그 skill 에서만 쓰는 판단 기준. 뜻과 예를 함께 | 표 1~2개 |
| 순서 | 단계, Goal, Approach | 단계 5~10개 |
| 반드시 지킬 것 | 어기면 결과가 틀리는 것만 | 5줄 이내 |
| 예외 상황 | 정상 흐름에서 벗어났을 때. 아래 4절 | 표 5~10줄 |
| Output format | 결과물의 열과 값 | 표 1개 |
| 더 보기 | `references/` 파일과 여는 때 | 파일 수만큼 |

- 요약은 흐름을 화살표로 늘어놓지 않는다. 이 skill 이 무엇을 만드는 물건인지 한 문장으로 말하고, 다시 부를 때 무엇이 달라지는지 한 문장을 더한다.
- 핵심 개념은 그 skill 을 이해하는 열쇠다. literature-search 의 세 축처럼, 이름만 쓰지 말고 각 항목의 뜻과 실제 예를 적는다.
- Output format 은 자주 보지 않으니 아래쪽에 두되 `references/` 로 빼지 않는다. 결과물을 읽고 쓸 때 필요하다.
- 형식의 세부 규칙은 뺀다. 열 목록은 SKILL.md 에, 파일 배치와 섹션별로 누가 쓰는지는 `format.md` 에.

## 4. 예외 상황 — 두 곳에 나눠 쓴다

| 어디 | 무엇 | 예 |
|---|---|---|
| SKILL.md `## 예외 상황` | **실행 중에 자주 만나는 상황** 5~10개. 사람도 알아야 하는 것 | 새것 0건 / 도구 연결 실패 / 결과가 너무 많음 / 원문 못 읽음 |
| `references/exceptions.md` | **스크립트가 내는 오류 · 경고 메시지**를 그대로 적고 고치는 법 | `[파일:행] 등급 '부분' = O 2개여야 하는데 O 가 3개` |

- 메시지는 **스크립트에서 복사**한다. 지어내면 에이전트가 못 찾는다
- 상상으로 채우기 X → 돌려 보고 실제로 나온 것만. 처음엔 비어 있어도 된다
- 한 줄 형식: `상황 | 처리` — 왜 그런지는 적지 않는다

## 5. 무엇을 어디에 — 7가지 질문의 자리

| design-principles 의 질문 | SKILL.md | references/ · scripts/ |
|---|---|---|
| Purpose | description & 흐름 한 줄 | — |
| Input / Output | Input / Output 표 & Output format | `format.md` 세부 규칙 |
| Workflow / State | 순서 표 | 단계별 세부 |
| Constraints | 반드시 지킬 것 & 예외 상황 | `exceptions.md` · 스크립트 검사 |
| Delegation | 순서 표 Approach 의 "사용자가 · 사람 승인" & 지킬 것 첫 줄 | — |
| Evaluation | 순서 표 마지막 단계의 Goal | `scripts/` check & `docs/testing.md` |
| Feedback | 예외 상황 갱신 | `놓친 것` 같은 기록 섹션 |

역할 분담 표를 따로 두지 않는다 → 순서 표 Approach 와 지킬 것에 녹이면 같은 말을 두 번 안 한다

## 6. 줄이는 규칙

- **같은 규칙은 한 곳에만** → 순서 표 · 지킬 것 · 예외 상황에 세 번 쓰기 X
- **지워도 행동이 안 바뀌는 줄은 지운다**
  - 지울 것: 모델이 이미 아는 일반 지식 · 설계 의도 설명 · "목표는 …" 같은 다짐
  - 남길 것: 학습 이후 바뀐 것 · 여러 방법 중 우리의 선택 · 모델이 자주 틀리는 것
- **스크립트가 검사하는 세부 규칙은 SKILL.md 에 다시 쓰지 않는다** → `references/` 에 한 번
- **예시 안에 `#` 제목을 쓰지 않는다** → 코드 블록 안이어도 제목처럼 읽힌다. 긴 예시는 `references/` 로
- 문체는 CLAUDE.md 문서 문체를 따른다

## 7. 체크리스트 — 새 skill · 큰 수정 뒤

- [ ] SKILL.md 100줄 안 · 결과물 형식과 순서 표가 한 화면에 보인다
- [ ] description 에 사용자가 실제로 쓸 말이 있다
- [ ] `예외 상황` · `exceptions.md` 가 **실제로 돌려 보고 나온 것**이다
- [ ] 순서 표가 가리키는 `scripts/` · `references/` 파일이 다 있다 & 가리키지 않는 참고 파일이 없다
- [ ] 같은 규칙이 두 곳에 없다
- [ ] 실제 주제 · 데이터 · 경로가 없다 → 공개 여부와 상관없이 가상 예시만
- [ ] `docs/testing.md` 에 정상 · 예외 경로가 있다
