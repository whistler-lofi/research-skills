# research-skills

생물정보 연구에서 **주제가 바뀌어도 그대로 쓰는 연구 운영 절차**를 재사용 가능한 Markdown skill 로
표준화한 저장소. 여러 AI 환경(Claude Code · Claude Science · ChatGPT Codex · 그 외)에서 같은 절차와
같은 출력 형식을 쓰기 위한 공통 지침을 둔다.

분석 방법(어떻게 군집화할지, 어떤 검정을 쓸지)은 여기 두지 않는다. 그건 연구 주제마다 다르다.
여기 두는 것은 **연구를 매듭짓고 쌓는 절차** — 주제가 scRNA 든 ATAC 든 long-read 든 같은 것들이다.

```
Exploration → Analysis → Conclusion → Documentation → Knowledge accumulation
```

목표는 연구를 더 많이 하는 것이 아니라, 매일의 연구가 **명확한 결론과 결과물로 쌓이게** 하는 것이다.

## 들어 있는 skill

| skill | 하는 일 | 상태 |
|---|---|---|
| [`daily-research-wrapup`](skills/daily-research-wrapup/SKILL.md) | 하루의 연구를 매듭 하나로 정리해 주간 markdown 기록과 pptx 로 남긴다 | v0.1 |

예정: `literature-search`(문헌 검색·선별 절차), `paper-reading`, `hypothesis-evaluation`,
`analysis-validation`, `figure-storytelling`, `weekly-research-review`, `research-planning`

## 설치

### A. Claude Code 플러그인 (권장)

```bash
claude plugin marketplace add https://github.com/<user>/research-skills
claude plugin install research-toolkit@research-skills
```

세션 안에서는 `/plugin marketplace add ...` · `/plugin install ...` 로도 같다.
업데이트는 `claude plugin marketplace update research-skills`.

### B. 프로젝트에 직접 연결

```bash
git clone https://github.com/<user>/research-skills.git ~/research-skills
cd ~/research-skills
./install.sh /path/to/your/project          # 심링크 (복사본을 만들지 않는다)
./install.sh /path/to/your/project --copy   # 복사 (프로젝트별로 고칠 때만)
pip install python-pptx Pillow
```

업데이트는 `cd ~/research-skills && git pull` — 심링크로 설치한 프로젝트는 전부 같이 따라온다.

## 쓰는 법

AI 에게 **"오늘 정리해줘"** 라고 하면 된다. AI 없이 직접 쓸 수도 있다:

```bash
cd /path/to/your/project
python .claude/skills/daily-research-wrapup/scripts/rwrap.py init     # 이번 주 md 를 만든다
# md 에 하루치 블록을 적고
python .claude/skills/daily-research-wrapup/scripts/rwrap.py build    # pptx 를 만든다
```

## 저장소 구조

```
research-skills/
├── .claude-plugin/
│   ├── marketplace.json             Claude Code 마켓플레이스 정의
│   └── plugin.json                  플러그인 manifest (skills/ 를 자동으로 읽는다)
├── install.sh                       플러그인을 안 쓸 때 프로젝트에 직접 연결
├── skills/
│   └── daily-research-wrapup/
│       ├── SKILL.md                 공통 지침 — 절차·판단 기준·출력 형식
│       ├── scripts/rwrap.py         md 관리 + pptx 빌드 (단독 CLI)
│       ├── templates/               주간 기록 템플릿, 설정 예시
│       └── examples/sample-project/ 가상 데이터 1주일치 (회귀 테스트 입력)
└── docs/
    ├── installation.md              환경별 설치·호출·업데이트
    ├── github.md                    git/GitHub 운영 — 올리기, 받기, 고치기
    └── testing.md                   정상·예외 테스트 기준
```

## 설계 원칙

새 skill 은 [docs/design-principles.md](docs/design-principles.md) 의 7가지 질문
(Purpose · I/O · Workflow/State · Constraints · Delegation · Evaluation · Feedback)에
답한 뒤에 쓴다. 저장소 전체에 걸친 규칙은 다음 다섯 가지다.

- **공통 지침은 하나, 환경별 차이는 설치 방법에만.** 모델이 달라 문구는 달라져도 절차와 저장 규칙은 같다.
- **연구 주제에 종속되지 않는다.** 특정 생물학 프로젝트·OS·절대경로를 skill 에 적지 않는다.
  프로젝트별 차이는 `.research-skills.yml` 한 곳에 모은다.
- **md 가 원본, pptx 는 생성물.** pptx 를 손으로 고치지 않는다.
- **agent 가 없어도 돌아간다.** 스크립트는 단독 CLI 이고, agent 는 md 를 대신 써 주는 역할이다.
- **공개 저장소에는 지침·템플릿·가상 예시만.** 실제 데이터와 미출판 결과는 각 연구 프로젝트 안에 남는다.

## 라이선스

[MIT](LICENSE)
