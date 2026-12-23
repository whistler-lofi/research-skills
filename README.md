# research-skills

연구 워크플로우를 재사용 가능한 Markdown skill 로 표준화한 저장소.

- 다루는 것: 연구를 정리하고 쌓는 절차 — 분석 방법은 다루지 않음
- 적용 범위: 연구 주제와 무관 — scRNA · ATAC · long-read 어디서나 같은 절차
- 사용 환경: Claude Code · Claude Science · Codex 등 → 같은 절차, 같은 출력 형식
- 목표: 연구를 더 많이 X → 매일 명확한 결론 & 결과물 남기기

```
Exploration → Analysis → Conclusion → Documentation → Knowledge accumulation
```

## 구성

| 이름 | 종류 | 내용 |
|---|---|---|
| [memo](skills/memo/SKILL.md) | skill | 떠오른 할 일 · 아이디어 → 묻지 않고 backlog.md 목록에 한 줄 |
| [daily-research-start](skills/daily-research-start/SKILL.md) | skill | 지난번 여기까지 → 오늘 질문 하나 + 15분 첫 행동, 5분 안에 시작 |
| [daily-research-wrapup](skills/daily-research-wrapup/SKILL.md) | skill | 하루 연구 → 질문별 결론 → 주간 md + pptx |
| [literature-search](skills/literature-search/SKILL.md) | skill | 주제 → 논문 · preprint · 학회 · 과제 · 데이터까지 비슷한 연구 → 세 축 비교 → 주제별 날짜 CSV |
| [발산에서 수렴으로 v2](guides/convergent_thinking_v2.md) | guide | 구조화 → 수렴 → 종결 사고 훈련 ([docx](guides/convergent_thinking_v2.docx) · [pptx](guides/convergent_thinking_v2.pptx)) |
| [컨텍스트 전달하기](guides/컨텍스트_배달부.md) | guide | AI 에게 줄 맥락 9가지 → 고정 · 변동으로 나눠 둘 곳 정하기, 질문할 때 붙일 3가지 |

- skill: AI 가 읽고 실행
- guide: 사람이 읽고 참고 (md 기준, docx·pptx 는 원본 보관)
- 예정 skill: paper-reading · hypothesis-evaluation · analysis-validation · figure-storytelling · weekly-research-review · research-planning
- 예정 skill: research-archive — 흩어진 연구 자료 한곳에 모으기
  - 모을 것: 프로젝트 폴더 곳곳의 산출물 · Claude Code · Claude Science 대화 · 서버와 연결 안 된 외부 AI 대화 — biology 지식 · 분석 방법 조언
  - 할 일: 폴더 정리 + AI 대화 모아 두기 → 나중에 다시 찾을 수 있게

## 설치

**A. Claude Code 플러그인 (권장)**

```bash
claude plugin marketplace add https://github.com/whistler-lofi/research-skills
claude plugin install research-toolkit@research-skills
```

- 업데이트: `claude plugin marketplace update research-skills`

**B. 직접 연결**

```bash
git clone https://github.com/whistler-lofi/research-skills.git   # 프로젝트 밖, 한 번만
cd research-skills
./install.sh /path/to/project          # 링크 (기본)
./install.sh /path/to/project --copy   # 복사 (프로젝트별 수정 시)
pip install pyyaml python-pptx Pillow
```

- 업데이트: `git pull` → 링크로 연결한 프로젝트 전부 자동 반영
- 상세: [docs/installation.md](docs/installation.md)
- skill 끼리 어떻게 이어지는지: [docs/skill-map.md](docs/skill-map.md)

## 사용

- 언제든 → AI 에게 **"메모: …"** → backlog.md 목록에 적고 끝
- 아침 → AI 에게 **"오늘 시작"** → 지난번 여기까지 · 오늘 질문 · 첫 행동
- 퇴근 → AI 에게 **"오늘 정리해줘"** → 계획 대비 실제 · 질문별 결론 → 주간 pptx
- 주제가 궁금할 때 · 매주 → AI 에게 **"문헌 검색: 주제"** → 비슷한 연구 비교표 & 빈 곳 → 같은 주제 다시 = 새것만 더해 새 날짜 표
- 직접 실행:

```bash
python .claude/skills/daily-research-start/scripts/rstart.py last       # 지난번 여기까지 + backlog.md 목록
python .claude/skills/daily-research-start/scripts/rstart.py backlog    # backlog.md 목록
python .claude/skills/daily-research-wrapup/scripts/rwrap.py init       # 이번 주 md 생성
python .claude/skills/daily-research-wrapup/scripts/rwrap.py build      # md → pptx
python .claude/skills/literature-search/scripts/litsearch.py topics     # 문헌 검색 주제 목록 · 최신 표
python .claude/skills/literature-search/scripts/litsearch.py check      # 주제 카드 · 표 형식 & 핵심 논문 검사
```

## 폴더

```
research-skills/
├── skills/      AI 가 실행하는 skill
├── guides/      사람이 읽는 자료
├── docs/        설치 · git 운영 · 테스트 · 설계 원칙 · SKILL.md 작성법 · skill 관계도
├── .claude-plugin/   Claude Code 플러그인 설정
├── templates/   공통 설정 템플릿 research-skills.example.yml
├── install.sh   직접 연결용 설치 스크립트
└── CLAUDE.md    이 저장소를 고칠 때 AI 가 따르는 규칙
```

## 원칙

- 지침 1개 → 모든 AI 공통 (환경별 차이는 설치 방법만)
- 연구 주제 종속 X → 설정은 `.research-skills.yml` 에만. 공통 설정 1개 + 프로젝트별 차이만 따로
- md = 원본, pptx = 생성물 → pptx 직접 수정 X
- AI 없이도 동작 → 스크립트 단독 실행 가능
- 공개 저장소: 지침 · 템플릿 · 가상 예시만 → 실제 데이터 & 미출판 결과 X
- 새 skill 작성 전: [docs/design-principles.md](docs/design-principles.md) 7가지 질문 확인
- 새 skill 작성: [docs/skill-writing.md](docs/skill-writing.md) & [templates/SKILL.example.md](templates/SKILL.example.md) 복사

## 라이선스

[MIT](LICENSE)
