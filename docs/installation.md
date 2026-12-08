# 설치 · 호출 · 업데이트

공통 지침(`SKILL.md`)은 하나로 유지하고 환경별 **설치·호출 방식만** 분리한다.
모델·파일 접근 권한·도구가 달라 결과 문구까지 같을 수는 없다. 목표는 **작업 절차·출력 형식·저장 규칙의
일관성**이다.

> 아래 표의 "검증" 열은 이 저장소를 만들 때 실제로 확인한 것인지를 적는다.
> 미검증 항목은 쓰기 전에 해당 환경의 공식 문서로 확인한다.

---

## 0. 저장소 가져오기

### 방법 A — Claude Code 플러그인

이 저장소 자체가 Claude Code 마켓플레이스다 (`.claude-plugin/marketplace.json`).

```bash
claude plugin marketplace add https://github.com/<user>/research-skills
claude plugin install research-toolkit@research-skills
claude plugin list                       # research-toolkit@research-skills 가 enabled 인지
claude plugin details research-toolkit   # Component inventory 에 skill 이 잡히는지
```

업데이트: `claude plugin marketplace update research-skills`

### 방법 B — 직접 clone

```bash
git clone https://github.com/<user>/research-skills.git ~/research-skills
cd ~/research-skills && git pull          # 업데이트
```

심링크로 설치했다면 `git pull` 만으로 모든 프로젝트에 반영된다. `--copy` 로 설치한 프로젝트는
`install.sh` 를 다시 돌리거나 해당 폴더를 지우고 다시 설치한다.

올리고 받는 흐름 전체는 [github.md](github.md) 에 있다.

## 1. 프로젝트에 연결

```bash
cd ~/research-skills
./install.sh /path/to/project            # 심링크 (권장)
./install.sh /path/to/project --copy     # 복사
```

하는 일 두 가지:

1. `<project>/.claude/skills/daily-research-wrapup` 생성 (심링크 또는 복사). 이미 있으면 건너뛴다.
2. 설정 파일 확인. 프로젝트 폴더나 그 위 어딘가에 `.research-skills.yml` 이 있으면 그대로 쓰고,
   없으면 **프로젝트의 상위 폴더**에 공통 설정을 만든다.
   예: `./install.sh /home/user/project/projectA` → `/home/user/project/.research-skills.yml`.
   그 아래 projectB · projectC 도 같은 설정을 쓴다. 프로젝트별로 다르게 할 키만
   `projectA/.research-skills.yml` 에 따로 적는다 — 가까운 파일이 이긴다.

확인:

```bash
cd /path/to/project
python .claude/skills/daily-research-wrapup/scripts/rwrap.py path
```

---

## 2. 환경별 호출

| 환경 | 설치 | 호출 | 검증 |
|---|---|---|---|
| Claude Code | `claude plugin install research-toolkit@research-skills`, 또는 `install.sh` 가 만든 `<project>/.claude/skills/` | "오늘 정리해줘" | `claude plugin validate` 통과. 실제 install·호출은 미검증 |
| Claude Science | 프로젝트 지침에 `SKILL.md` 경로를 적어 세션 시작 시 읽게 한다 | "오늘 정리해줘" | 미검증 |
| ChatGPT Codex | 저장소 루트 `AGENTS.md` 에서 `SKILL.md` 를 참조하게 한다 | "오늘 정리해줘" | 미검증 — Codex 공식 문서 확인 필요 |
| 그 외 agent | `SKILL.md` 를 직접 읽히고 `scripts/rwrap.py` 를 쓰게 한다 | — | — |

어느 환경이든 **agent 없이도 동작한다.** `rwrap.py` 는 단독 CLI 라서, md 를 손으로 쓰고
`python rwrap.py build` 만 돌려도 같은 pptx 가 나온다. agent 는 md 를 대신 써 주는 역할이다.

### 프로젝트 지침에 적을 한 줄 (Claude Science / Codex)

```
"오늘 정리해줘" / "daily" / "퇴근 정리" 라고 하면
.claude/skills/daily-research-wrapup/SKILL.md 의 절차를 그대로 수행한다.
```

---

## 3. 의존성

| 명령 | 필요한 것 |
|---|---|
| `rwrap.py path` / `init` / `check` | 설정 파일이 있으면 `PyYAML`, 없으면 표준 라이브러리만 |
| `rwrap.py build` | `python-pptx`, `Pillow` + 위와 같음 |

```bash
pip install pyyaml python-pptx Pillow
```

한글 글꼴은 **pptx 를 여는 쪽**에 있어야 한다. 빌드하는 서버에는 없어도 된다
(pptx 에는 글꼴 이름만 들어간다). Windows PowerPoint 기준 기본값은 `맑은 고딕` 이고,
Linux·macOS 에서 열 일이 많으면 `.research-skills.yml` 의 `font` 를 그 환경에 있는 글꼴로 바꾼다.

---

## 4. 공개 전 점검

이 저장소에는 **공통 지침·템플릿·가상 예시만** 둔다. 실제 연구 데이터, 미출판 결과, 개인정보,
접근 토큰, 내부 절대경로는 올리지 않는다. 각 프로젝트의 `daily/` 는 그 프로젝트 안에 남는다.

```bash
git ls-files | xargs grep -nE '/home/[a-z]|/Users/[A-Za-z]|[A-Za-z0-9_]{32,}' | grep -v '^docs/'
```
