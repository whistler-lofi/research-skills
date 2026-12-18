# CLAUDE.md — 이 저장소에서 일하는 AI 를 위한 규칙

이 저장소를 고칠 때만 적용. 연구 프로젝트에서 skill 을 쓸 때는 적용 X

## 문서 문체

- 한 덩어리는 2~3줄 안에 끝낸다. 핵심만 남기고 본질을 축약해서, 처음 읽는 사람도 바로 이해하게 쓴다
- 짧게 쓰되 내용은 빼지 않는다
- 목록은 `라벨: 내용`. 라벨은 처음 보는 사람도 바로 이해하는 말로
- 하는 것 먼저, 안 하는 것은 뒤에
- 이 저장소에서만 쓰는 말은 풀어 쓴다
- 목적과 의의를 부풀리는 문장은 쓰지 않는다
- 문서의 표기 방식을 설명하지 않는다. 굵게 같은 표기는 설명 없이 그냥 쓴다

## 이름 · 구조 — 널리 쓰는 관례 따르기

- 폴더 · 파일 이름은 GitHub 오픈소스에서 많이 쓰는 이름을 쓴다 → 처음 보는 사람도 역할을 짐작할 수 있게
- 새 이름을 지어내기 전에 아래 표에 맞는 게 있는지 먼저 본다
- 이름은 영어 소문자. 여러 단어는 `-` 로 잇는다 — 예: `daily-research-wrapup`, `research-skills.example.yml`
  - 예외: 대문자가 관례인 파일 → `README.md` · `LICENSE` · `CLAUDE.md` · `SKILL.md` · `CHANGELOG.md`
  - 예외: 코드가 import 하는 Python 파일 → `_` 로 잇는다
- 예시 · 양식 파일은 `.example` 를 붙인다 — 예: `research-skills.example.yml`

**GitHub 이 특별히 알아보는 이름** — 웹에서 자동으로 보여 주거나 기능이 붙는다

| 이름 | 뜻 |
|---|---|
| `README.md` | 저장소 첫 화면에 보이는 소개 |
| `LICENSE` | 사용 조건. GitHub 이 라이선스 종류를 표시 |
| `.gitignore` | git 이 무시할 파일 목록 |
| `CHANGELOG.md` | 버전별 변경 기록 — 필요해지면 만든다 |
| `CONTRIBUTING.md` | 다른 사람이 기여하는 방법 — 공개 협업할 때 |
| `.github/` | GitHub 설정 — 이슈 양식 `ISSUE_TEMPLATE/`, 자동 실행 `workflows/` 등 |

**관례로 널리 쓰는 폴더 이름** — GitHub 기능은 아니지만 대부분 같은 뜻으로 읽는다

| 폴더 | 뜻 | 이 저장소 |
|---|---|---|
| `docs/` | 사용법 · 설계 문서 | 설치 · git 운영 · 테스트 · 설계 원칙 · skill 관계도 |
| `templates/` | 복사해서 출발점으로 쓰는 양식 | 맨 위 = 여러 skill 공통, `skills/<이름>/templates/` = 그 skill 전용 |
| `examples/` | 동작을 보여 주는 예시 · 테스트 입력 | `skills/<이름>/examples/sample-project/` |
| `scripts/` | 실행하는 스크립트 | `skills/<이름>/scripts/rwrap.py` |
| `references/` | skill 이 필요할 때만 여는 자세한 내용 | `skills/<이름>/references/format.md` |
| `assets/` | 다른 파일이 가져다 쓰는 그림 · 데이터 재료 | 아직 없음. 기록용 그림 사본은 `daily/.../assets/` |
| `tests/` | 자동 테스트 코드 | 아직 없음 |
| `src/` | 패키지 소스 코드 | 쓰지 않음 |

**이 저장소에서 정한 것** — 관례가 아니라 이 저장소의 약속

| 이름 | 뜻 |
|---|---|
| `skills/` | AI 가 실행하는 skill. 폴더 1개 = skill 1개, 안에 `SKILL.md` |
| `guides/` | 사람이 읽는 연구 팁 · 학습 자료. md 기준, 원본 docx · pptx 함께 |
| `CLAUDE.md` | Claude Code 가 읽는 작업 규칙 |
| `.claude-plugin/` | Claude Code 플러그인 설정 |
| `.research-skills.yml` | 연구 프로젝트 쪽 공통 설정. 저장소에는 양식만 |

## SKILL.md 를 쓸 때 — 자세히 → `docs/skill-writing.md`

- 150줄 안. 차례는 요약 2~3줄, Input / Output, 용어, 핵심 개념, 순서 표, 잘 됐다는 기준, 반드시 지킬 것, 예외 상황, Output format, 더 보기
- 맨 위 요약은 이 skill 이 무엇을 받아 무엇을 만드는지 2~3줄로. 단계를 나열하지 않는다
- 용어 표에 그 skill 에서만 쓰는 말을 한 줄씩 정의한다
- 핵심 개념은 판단 기준이 되는 개념. 뜻과 예를 함께 적는다
- 순서 표에서 사용자가 말하거나 정하는 부분은 굵게 쓴다
- 순서 표는 단계, Goal, Approach 세 칸
- 잘 됐다는 기준은 2~3줄. 스크립트가 검사하는 항목을 하나는 넣는다
- 예외 상황은 실행 중 자주 만나는 상황. 스크립트가 내는 오류와 경고 메시지는 `references/exceptions.md` 에 그대로 옮긴다
- Output format 은 결과물의 열과 값. 자주 보지 않으니 아래쪽에 두되 `references/` 로 빼지는 않는다
- 형식 세부, 자료원, 설정은 `references/`. 스크립트가 검사하는 세부 규칙은 SKILL.md 에 다시 쓰지 않는다
- 같은 규칙은 한 곳에만 · 예시 안에 `#` 제목 X
- 새 skill → `templates/SKILL.example.md` 를 복사해서 시작

## skill 을 고칠 때

- 규칙은 두 곳에 있다 → SKILL.md · `references/` = AI 가 읽는 설명, `scripts/*.py` = 실제 검사 · 실행
  → 규칙을 바꾸면 **둘 다** 고친다
- 필드 · 형식을 바꾸면 함께 고칠 것: `templates/` · `examples/` · `docs/testing.md` · `docs/design-principles.md`
- README 에 적힌 것이 바뀌면 → **같은 branch · 같은 작업에서** README 도 고친다
  - skill · guide 추가 · 삭제 · 이름 변경 → `## 구성` 표
  - 부르는 말 · 명령 · 설치 방법 변경 → `## 사용` · `## 설치`
  - 맨 위 폴더 추가 · 삭제 → `## 폴더`
  - 예정 skill 이 생기거나 만들어지면 → 예정 목록
  - README 와 상관없는 변경에는 README 를 고치지 않는다
- branch 에서 고친 README 는 merge 전까지 main · GitHub 첫 화면에 안 보인다 → 정상
- 예시 기록을 고쳤으면 예시 pptx 다시 빌드
  ```bash
  cd skills/daily-research-wrapup/examples/sample-project
  python ../../scripts/rwrap.py build 2026-11-30_2026-12-06_1W
  ```
- 필드 이름은 한글. `종류` 값은 영어 — `analysis` · `literature` · `planning` · `other`
- 필드 이름을 바꾸면 예전 이름도 별칭으로 계속 읽히게 한다
- 설정은 `.research-skills.yml` 한 곳, 표준 YAML. 새 설정 키는 `templates/research-skills.example.yml` 에도 추가
- pptx 모양은 스크립트에서만 바꾼다 → pptx 를 손으로 고친 게 있으면 스크립트에 옮긴 뒤 다시 빌드

## git

- main = 지금 바로 써도 되는 완성본
- 큰 변경 → branch 에서 작업, 확인 후 main 에 merge
  - 새 skill · SKILL.md 형식 변경 · 스크립트 수정 · 며칠 걸리는 작업
- 작은 변경 → main 에서 바로
  - 오타 · 문구 한두 줄 · 링크
- 되돌리기는 `git revert`. push 한 뒤 `reset` · force push X
- 자세한 명령 → `docs/github.md`
- commit 메시지는 한국어, 무엇을 바꿨는지 위주
- push 는 사용자가 직접 — AI 작업 환경에서는 push 가 막혀 있다
- 이 저장소는 Dropbox 안에 있다 → `.git/*.lock` 오류가 나면 잠시 기다렸다가 lock 파일을 지우고 다시
