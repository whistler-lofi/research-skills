# research-skills

연구 워크플로우를 재사용 가능한 Markdown skill 로 표준화한 저장소.
여러 AI 환경(Claude Code · Claude Science · ChatGPT Codex · 그 외)에서 **같은 절차와 같은 출력 형식**을
쓰기 위한 공통 지침을 둔다.

목표는 연구를 더 많이 하는 것이 아니라, **매일의 연구가 명확한 결론과 결과물로 쌓이게** 하는 것이다.

```
Exploration → Analysis → Conclusion → Documentation → Knowledge accumulation
```

## 들어 있는 skill

| skill | 하는 일 |
|---|---|
| [`daily-research-wrapup`](skills/daily-research-wrapup/SKILL.md) | 하루의 연구를 매듭 하나로 정리해 주간 markdown 기록과 pptx 로 남긴다 |

확장 후보: `weekly-research-review`, `paper-reading`, `hypothesis-evaluation`,
`figure-storytelling`, `analysis-validation`, `research-planning`

## 빠른 시작

```bash
git clone https://github.com/<user>/research-skills.git ~/research-skills
cd ~/research-skills
./install.sh /path/to/your/project
pip install python-pptx Pillow
```

그 다음 AI 에게 **"오늘 정리해줘"** 라고 하면 된다. AI 없이 직접 쓸 수도 있다:

```bash
cd /path/to/your/project
python .claude/skills/daily-research-wrapup/scripts/rwrap.py init     # 이번 주 md 를 만든다
# md 에 하루치 블록을 적고
python .claude/skills/daily-research-wrapup/scripts/rwrap.py build    # pptx 를 만든다
```

## 저장소 구조

```
research-skills/
├── install.sh                       프로젝트에 skill 연결
├── skills/
│   └── daily-research-wrapup/
│       ├── SKILL.md                 공통 지침 — 절차·판단 기준·출력 형식
│       ├── scripts/rwrap.py         md 관리 + pptx 빌드 (단독 CLI)
│       ├── templates/               주간 기록 템플릿, 설정 예시
│       └── examples/sample-project/ 가상 데이터 1주일치 (회귀 테스트 입력)
└── docs/
    ├── installation.md              환경별 설치·호출·업데이트
    └── testing.md                   정상·예외 테스트 기준
```

## 설계 원칙

- **공통 지침은 하나, 환경별 차이는 설치 방법에만.** 모델이 달라 문구는 달라져도 절차와 저장 규칙은 같다.
- **md 가 원본, pptx 는 생성물.** pptx 를 손으로 고치지 않는다.
- **프로젝트·OS·절대경로에 종속되지 않는다.** 프로젝트별 차이는 `.research-skills.yml` 한 곳에 모은다.
- **공개 저장소에는 지침·템플릿·가상 예시만.** 실제 데이터와 미출판 결과는 각 연구 프로젝트 안에 남는다.

## 라이선스

[MIT](LICENSE)
