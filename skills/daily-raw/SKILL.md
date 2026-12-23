---
name: daily-raw
description: 사용자가 수동으로 적은 research-note을 raw.md에 저장한다. 사용자가 작성한 텍스트(톤만 보정)와 AI가 다듬은 텍스트(학술 용어로 보정) 중 선택 가능. `/daily-raw 원본 유지` 로 부르면 두 버전을 만들지 않고 원본 그대로 저장한다 — 어떤 경우든 저장 전에 한 번 확인한다. 사용자가 "raw", "raw 적어", "오늘자 연구노트", "연구 노트 작성", `/daily-raw` 라고 할 때 쓴다.
---

# daily-raw

사용자가 손으로 적은 질문·답·종류를 그 주의 raw.md에 쌓는다.
사용자 원문을 받아 **두 가지 버전**을 만들어 사용자에게 고르게 한다 — 톤만 보정한 버전, AI가 학술 용어로 다듬은 버전.
`/daily-raw 원본 유지` 로 부르면 두 버전을 만들지 않고 원본 그대로 가는 경로. 이 경우에도 저장 전에 한 번 확인한다.
daily-research-wrapup이 이 파일을 우선 읽어 주간 md·pptx에 반영한다.

## Input / Output

| 구분 | 내용 |
|---|---|
| Input | 사용자가 적을 질문 하나 + 답(원문) + 종류(1개 이상, 필수) + 세부종류(종류마다 선택) |
| Output | 주간 raw.md 파일의 오늘 날짜 아래에 블록 하나 추가 |
| Output path | `<프로젝트 루트>/daily/<YYYY-MM>/<주 ID>_raw.md` |

## 용어

| 말 | 뜻 |
| --- | --- |
| raw.md | wrapup 주간 md와 같은 베이스 이름 + `_raw` 접미사. 사용자 원문 보존 |
| 블록 | 질문 하나 단위. 날짜 / 질문 / 종류·세부종류 쌍(1개 이상) / 답 / (선택) 현재상태 / (선택) 다음 할 일 |
| 종류 | wrapup 과 공유하는 큰 분류. 한 블록에 **1개 이상** 달 수 있다 (예: `literature` + `paper`). 아래 "카테고리" 참고 |
| 세부종류 | 종류 안의 하위 분류. 종류마다 하나씩. `analysis` · `literature` · `paper` 에 enum, `planning` · `other` 는 자유 입력 |
| 톤만 보정 ver | 사용자 원문을 그대로 두되 모순·중복·오타만 다듬은 버전. 어휘·문장 구조는 손대지 않는다 |
| AI 보정 ver | 원문의 의미는 유지하면서 ① 불필요한 정보 제거 ② 일반적으로 쓰지 않는 어휘·구어체를 **학계에서 자주 쓰는 학술 용어(대체로 영어)** 로 대체한 버전. 한글로 억지 번역하지 않는다 (예: "batch correction" 을 "배치 보정" 으로 바꾸지 않는다) |
| 원본 유지 모드 | `/daily-raw 원본 유지` 로 호출된 상태. 두 버전을 만들지 않고 사용자 원문 그대로 저장. 저장 전 확인만 받음 |

## 카테고리

읽는 순서: 프로젝트 루트 `.research-skills.yml` 의 `categories` 키 → 없으면 `research-skills/templates/categories.yml` 의 `categories`.
**wrapup 과 같은 키를 공유한다** — raw 와 wrapup 이 같은 체계로 분류하기 위함.

종류는 두 축으로 나뉘고, 한 블록에 두 축에서 각각 하나씩 달 수 있다 (즉 **1~2개**).

**축 A — 답한 방식** (필수, 1개):
- `analysis` — 내 데이터를 직접 돌려서 답했다
- `literature` — 남이 쓴 자료를 읽고 답했다 (논문·문서·URL)
- `planning` — 무엇을 할지 설계·계획했다
- `other` — 위에 안 맞는 것

**축 B — 논문 작성 위치** (선택, 0 또는 1개):
- `paper` — 논문 쓸 때 어디에 들어갈 내용인가. 축 A 와 **함께** 달 수 있다

**세부종류** (종류마다):
- `analysis` → `QC`, `Clustering`, `Annotation`, `GRN analysis`, `RNA`, `RNA+ATAC`
- `literature` → `Biology`, `Method`, `Tool`, `Docs`
- `paper` → `intro`, `result`, `method`, `discussion`, `limitation`
- `planning`, `other` → 자유 입력

종류 값이 목록에 없으면 저장하지 않고 멈춤. 세부종류는 해당 종류에 enum 이 있을 때만 검증.

## 필수 / 선택 필드

| 필드     | 필수  | 비고                                        |
| ------ | --- | ----------------------------------------- |
| 날짜     | ✓   | `## YYYY-MM-DD (요일)` — 이미 있으면 그 밑에 append |
| 질문     | ✓   | 원문 그대로. 요약 금지                             |
| 종류     | ✓   | 축 A 에서 1개 필수, 축 B(`paper`) 는 선택. 최대 2개      |
| 세부종류   | -   | 종류마다 하나. enum 있는 종류(analysis · literature · paper) 는 enum 안에서, 없으면 자유 입력 |
| 답      | ✓   | 원문 그대로. 길어도 됨                             |
| 현재 상태  | -   | 결정의 context                               |
| 다음 할 일 | -   | 있으면 적음                                    |

## 순서

"raw", "raw 적어", "오늘자 연구노트", "연구 노트 작성", `/daily-raw` 로 부르면 1단계부터.
"원본 유지" 라는 말이 호출 프롬프트에 들어 있으면 **원본 유지 모드** 로 간주 → 3·4단계를 건너뛰고 5단계로 간다.

| # | 단계 | Goal | Approach |
| --- | --- | --- | --- |
| 1 | 입력 받기 | 질문·답·종류 확보 | 사용자가 하나로 묶어 주면 그대로 받음. 쪼개져 오면 묶어서 확인만. 종류는 1~2개 — 축 A 1개 필수, 축 B(`paper`) 선택 |
| 2 | 종류 검증 | enum 안인지 확인 | 위 "카테고리" 절의 읽기 순서대로 매칭. 축 A 가 비었거나 enum 밖이면 사용 가능 목록을 보여주고 멈춤. 세부종류는 enum 있을 때만 검증 |
| 3 | 두 버전 생성 | 사용자가 고를 수 있게 2개 준비 | "톤만 보정 ver" 과 "AI 보정 ver" 을 **동시에** 한 화면에 나란히 보여준다. 변경한 어휘를 짧게 표시하면 좋다 (예: `어휘 치환: X → Y`). 원본 유지 모드면 이 단계는 건너뜀 |
| 4 | 사용자 선택 | 저장할 버전 하나 고름 | 사용자가 "1", "2", "톤", "AI" 등으로 고르면 그 버전을 저장 후보로 삼는다. 원본 유지 모드면 이 단계는 건너뜀 |
| 5 | 저장 전 확인 | 어떤 경우든 저장 직전 한 번 확인 | 저장할 블록을 그대로 보여 주고 "이대로 저장할까?" 로 한 번만 묻는다. 원본 유지 모드에서도 똑같이 묻는다 |
| 6 | 파일 append | raw.md에 블록이 들어감 | 오늘 날짜 섹션 찾아 그 밑에 블록 추가. 날짜 섹션 없으면 새로 만듦 |
| 7 | 보고 | 사용자가 블록 자리를 안다 | "적었다 — <파일경로> 의 YYYY-MM-DD 아래" 한 줄 |

## 잘 됐다는 기준

- raw.md 파일에 사용자가 적은 문장이 **글자 단위로** 보존돼 있다.
- 축 A 종류가 enum 안 값이다. 축 B 는 있으면 `paper`.
- 같은 날짜에 블록이 쌓이되 중복은 없다.
- wrapup이 이 파일을 열어 주간 md·pptx로 반영할 수 있다.

## 반드시 지킬 것

- 사용자 문장의 **의미를 바꾸지 않는다**. "AI 보정 ver" 도 어휘·문장 구조 수준의 손질까지만.
- "톤만 보정 ver" 에서는 요약·재작성·어휘 치환 금지 — 모순·중복·오타만.
- "AI 보정 ver" 에서 한글로 억지 번역하지 않는다. 학계에서 **영어 그대로** 쓰는 용어는 영어로 둔다 (batch correction, pseudotime, pipeline, QC, log transform 등).
- 종류는 enum 안에서만 — 자유 입력 금지. 축 A 는 1개 필수, 축 B 는 선택 (최대 2개). 세부종류는 종류별 규칙.
- **저장 전 확인 단계를 생략하지 않는다** — 원본 유지 모드에서도 한 번은 물어본다.
- raw.md를 wrapup이 읽기 전에 사용자가 수정하는 건 자유. skill은 append만 한다.
- 다음 할 일을 추정해 넣지 않는다.

## 예외

| 상황 | 처리 |
|---|---|
| 축 A 종류가 enum 밖임 | 사용 가능 4개 보여주고 멈춤 |
| 축 B 에 `paper` 가 아닌 값이 들어옴 | 축 B 는 `paper` 하나뿐임을 알리고 멈춤 |
| 세부종류가 해당 종류의 enum 밖임 (analysis · literature · paper) | 사용 가능 목록 보여주고 멈춤 |
| 축 A 하나만 왔는데 축 B 도 달 수 있어 보임 | 저장 전 확인 단계에서 `paper - ?` 를 달까 한 번만 묻고, 사용자가 안 달겠다 하면 그대로 진행 |
| 오늘 날짜 섹션 없음 | 새로 만들어 추가 |
| raw.md 파일이 없음 | 주간 범위로 새 파일 생성 (wrapup 주간 ID 규칙 재사용) |
| 같은 질문이 이미 있음 | 중복 경고, 사용자가 추가 여부 결정 |
| 모순된 두 문장 발견 | 어느 쪽 유지할지 사용자에게 한 번 묻고 처리 |
| 사용자가 두 버전 중 아무것도 못 고르겠다고 함 | "톤만 보정 ver" 을 기본으로 제안하고 최종 확인 |
| "원본 유지" 모드인데 원문에 명백한 오타가 보임 | 수정하지 않고 그대로 저장. 저장 전 확인에서만 "오타 같아 보이는 곳 있음" 한 줄로 알림 |
| AI 보정 ver 에서 바꿀 어휘가 없다고 판단됨 | 두 버전이 같음을 밝히고 그대로 저장 여부 확인 |

## 두 버전 보여주기 예시 (3단계)

사용자 원문:

> 왜 pseudotime 그릴 subset에서 pca랑 harmony 다시 안 돌렸냐? 다시 돌리면 batch correction이 너무 세게 들어갈까봐 피했어.

3단계에서 사용자에게 **나란히** 보여주는 모양:

```
[1] 톤만 보정 ver
왜 pseudotime 그릴 subset에서 PCA랑 Harmony 다시 안 돌렸냐?
다시 돌리면 batch correction이 너무 세게 들어갈까봐 피했다.

[2] AI 보정 ver
Why did we not re-run PCA and Harmony on the pseudotime subset?
To avoid over-correction of batch effects when re-running on the subset.
어휘 치환: "다시 안 돌렸냐" → "not re-run",
         "너무 세게 들어갈까봐" → "over-correction"

어느 쪽으로 갈까? (1 / 2)
```

사용자가 고르면 그 버전을 5단계의 "저장 전 확인" 으로 넘긴다.

## Output format (6단계에서 raw.md 에 들어가는 모양)

종류·세부종류 쌍을 한 줄에 하나씩 `- 종류 / 세부종류` 모양으로 적는다. 1개면 1줄, 2개면 2줄.

```
## 2026-12-21 (월)

### 질문
왜 pseudotime 그릴 subset에서 PCA 재계산 및 harmony batch correction 재실행을 하지 않았냐?

### 종류
- literature / Method
- paper / method

### 답
이유: 과하게 batch correction 되어서 피함

근거:
- batch(플랫폼)와 생물학적 조건이 교락되어 있음 ...
- ...

### 현재 상태
전체 celltype의 harmony batch correction한 좌표를 subset에 적용.
```

## 설정

`.research-skills.yml` 또는 `research-skills/templates/categories.yml` 의 `categories` 키 — **wrapup 과 같은 키를 공유**한다. 구조는 wrapup SKILL 참고.

| 키 | 기본값 | 뜻 |
|---|---|---|
| `raw_file_suffix` | `_raw` | 주간 md 베이스 + 이 접미사 |
| `categories` | wrapup 과 공유 | 종류·세부종류 enum. 변경은 wrapup 과 같이 |

## wrapup과의 관계

- wrapup은 같은 폴더의 `<주 ID>_raw.md`를 **우선 소스**로 읽음
- wrapup 쪽 `rwrap.py from-raw TARGET` 가 이 다리 — raw.md 를 읽어 wrapup draft 를 stdout 으로 뽑는다. 자동 채움: 질문 · 종류 쌍 · 출처 · (있으면) 결론·다음 할 일
- raw의 질문·답은 **그대로 복사** (요약 금지)
- raw가 없는 날만 세션 추출로 fallback
- 종류·세부종류 체계를 공유 — wrapup이 raw의 종류·세부종류를 그대로 받아 사용
