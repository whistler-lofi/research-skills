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
- **본문이 가리키지 않는 파일 = 없는 파일** → 스크립트 · 참고 파일은 본문 순서 표에서 이름을 부른다

## 2. 폴더 구조

```
skills/<이름>/
  SKILL.md              ← 한 화면 · 100줄 안. 에이전트가 매번 읽는다
  references/           ← 필요할 때만 여는 자세한 내용
    format.md           ← 기록 형식 · 필드 — 스크립트가 검사하는 것
    sources.md          ← 바깥 도구 · 자료원 쓰는 법 & 한계        — 있을 때만
    config.md           ← 설정 키 · 명령 목록
  scripts/              ← 매번 같아야 하는 일: 검사 · 합치기 · 빌드
  templates/            ← 출력 양식
  examples/sample-project/  ← 가상 데이터. 테스트 입력 — 사람이 쓴다
```

- `references/` 파일 이름은 내용대로. 위 셋은 출발점일 뿐 → 필요 없으면 안 만든다
- `examples/` 는 에이전트가 아니라 사람 · 테스트용 → SKILL.md 에서 가리키지 않아도 된다

## 3. SKILL.md 의 모양

순서는 **실행 중인 에이전트가 묻는 순서**: 무엇을 하는 skill? → 지금 뭘 하지? → 절대 안 되는 건? → 더 필요하면?

| 블록 | 내용 | 분량 |
|---|---|---|
| frontmatter | `name` · `description` | description 2~4문장 |
| 목적 | 흐름 한 줄 `A → B → C` & 결과물 위치 · 핵심 개념 3줄 이내 | 5줄 |
| 순서 | **순서 표** — 아래 4절 | 단계 5~10개 |
| 반드시 지킬 것 | 어기면 결과가 틀리는 것만 | 5줄 이내 |
| 특별한 실행 상황 | 예: 예약 작업으로 부를 때 — 있을 때만 | 3줄 |
| 더 보기 | `references/` 파일 · 여는 때 표 | 파일 수만큼 |

## 4. 순서 표 — 이 문서의 핵심

| # | 단계 | Goal | Approach | Common error |
|---|---|---|---|---|

| 칸 | 쓰는 법 | 나쁜 예 → 좋은 예 |
|---|---|---|
| 단계 | 명사 1~2단어 | "검색을 수행한다" → "검색" |
| Goal | 이 단계가 끝나면 무엇이 참인가 | "검색하기" → "소스마다 빠짐없이" |
| Approach | 명령 · 도구 · 판단 기준. 누가 하는지 섞여 있으면 여기서 | "적절히 검색" → "`last` 의 기간으로 소스마다, 끝날 때마다 기록" |
| Common error | **실제로 틀렸던 것** → 고치는 법 | "주의해서 할 것" → "상위 N건만 봄 → 100건 넘으면 식을 좁힌다" |

- **Common error 가 skill 의 값어치다** → 공개 skill 에 없는 것, 내 연구를 돌려 봐야만 나오는 것
- 처음엔 비어 있어도 된다 → 써 보고 틀린 것을 채운다. 상상으로 채우기 X
- 한 칸이 3줄 넘게 길어지면 → 세부는 `references/` 로, 칸에는 파일 이름만

## 5. 무엇을 어디에 — 7가지 질문의 자리

| design-principles 의 질문 | SKILL.md | references/ · scripts/ |
|---|---|---|
| Purpose | 목적 한 줄 & description | — |
| Input / Output | 목적의 결과물 위치 | `format.md` 전체 형식 |
| Workflow / State | **순서 표** | 단계별 세부 |
| Constraints | 반드시 지킬 것 & Common error | `format.md` 막힐 때 · 스크립트 검사 |
| Delegation | 순서 표 Approach 의 "사용자가 · 사람 승인" & 지킬 것 첫 줄 | — |
| Evaluation | 순서 표 마지막 단계의 Goal | `scripts/` check & `docs/testing.md` |
| Feedback | Common error 갱신 | `놓친 것` 같은 기록 섹션 |

역할 분담 표를 따로 두지 않는다 → 순서 표의 Approach 와 지킬 것에 녹이면 같은 말을 두 번 안 한다

## 6. 줄이는 규칙

- **스크립트가 검사하는 규칙은 SKILL.md 에 다시 쓰지 않는다** → `references/format.md` 에 한 번 & "check 통과" 한 줄
- **같은 규칙은 한 곳에만** → 순서 표 · 지킬 것 · 막힐 때에 세 번 쓰기 X
- **지워도 행동이 안 바뀌는 줄은 지운다** → 모델이 이미 아는 일반 지식 X
  - 남길 것: 학습 이후 바뀐 것 · 여러 방법 중 우리의 선택 · 모델이 자주 틀리는 것
- **예시 안에 `#` 제목을 쓰지 않는다** → 코드 블록 안이어도 제목처럼 읽힌다. 예시는 `references/` 로
- 문체는 CLAUDE.md 문서 문체 → 키워드형 · SKILL.md 에 괄호 X

## 7. 체크리스트 — 새 skill · 큰 수정 뒤

- [ ] SKILL.md 100줄 안 · 한 화면에 순서 표가 보인다
- [ ] description 에 사용자가 실제로 쓸 말이 있다
- [ ] 순서 표가 가리키는 `scripts/` · `references/` 파일이 다 있다 & 가리키지 않는 참고 파일이 없다
- [ ] 같은 규칙이 두 곳에 없다
- [ ] 실제 주제 · 데이터 · 경로가 없다 → 공개 여부와 상관없이 가상 예시만
- [ ] `docs/testing.md` 에 정상 · 예외 경로가 있다
