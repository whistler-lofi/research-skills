# CLAUDE.md — 이 저장소에서 일하는 AI 를 위한 규칙

이 저장소를 고칠 때만 적용. 연구 프로젝트에서 skill 을 쓸 때는 적용 X

## 문서 문체

- 키워드형: 문장 대신 `→` · `X` · `O` · `&` · `=` · `—`, 한 줄에 한 가지
- 내용은 빼지 말고 표현만 줄이기
- 목록은 `라벨: 내용`. 라벨은 처음 보는 사람도 바로 이해하는 말로
- 하는 것 먼저, 안 하는 것은 뒤에 덧붙이기
- 이 저장소에서만 쓰는 말은 풀어 쓰기
- 예: `목표: 연구를 더 많이 X → 매일 명확한 결론 & 결과물 남기기`
- SKILL.md 에는 괄호 X → 쉼표 · `—` · `→` 로 대신
- 목적 · 의의를 부풀리는 문장 X. "이 파일 하나만 읽으면…" 같은 문구 X

## 폴더 역할

| 폴더 | 두는 것 |
|---|---|
| `skills/` | AI 가 실행하는 skill — SKILL.md + scripts · templates · examples |
| `guides/` | 사람이 읽는 자료. md 기준, 원본 docx · pptx 함께 보관 |
| `docs/` | 이 저장소 사용법 — 설치 · git 운영 · 테스트 · 설계 원칙 |
| `templates/` | 여러 skill 이 같이 쓰는 템플릿 — `research-skills.example.yml` |
| `assets/` | 다른 파일이 가져다 쓰는 재료 — 필요해지면 만든다 |

## skill 을 고칠 때

- 규칙은 두 곳에 있다 → SKILL.md = AI 가 읽는 설명, `scripts/*.py` = 실제 검사 · 실행
  → 규칙을 바꾸면 **둘 다** 고친다
- 필드 · 형식을 바꾸면 함께 고칠 것: `templates/` · `examples/` · `docs/testing.md` · `docs/design-principles.md`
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
