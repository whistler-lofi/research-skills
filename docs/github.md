# git / GitHub 운영 — 올리기, 받기, 고치기

이 문서는 "내 서버에서 고친 skill 이 어떻게 GitHub 로 가고, 다른 데서 어떻게 받아 쓰는가" 만 다룬다.

---

## 0. 용어 세 개

| 말 | 실제로 뭔가 |
|---|---|
| **working tree** | 눈에 보이는 파일들. `~/research-skills/skills/...` |
| **local repository** | 같은 폴더 안의 숨은 `.git/` 폴더. 커밋 이력 전부가 여기 있다 |
| **remote (origin)** | GitHub 에 있는 복제본. `origin` 은 그 주소에 붙인 별명이다 |

중요한 것: `~/research-skills` **한 폴더가 working tree 이자 local repository** 다.
별도의 "git 폴더" 를 따로 두지 않는다. `git push` 는 이 폴더의 커밋을 GitHub 로 밀어 올리는 것이고,
`git clone` 은 GitHub 의 것을 **새 폴더로** 내려받는 것이다.

---

## 1. 처음 한 번 — GitHub 에 올리기

이미 `git init` 과 커밋은 되어 있다. 남은 것은 GitHub 저장소를 만들고 연결해 밀어 올리는 것뿐이다.

```bash
cd ~/research-skills
```

**1) 브랜치 이름을 main 으로** — GitHub 기본값과 맞춘다.

```bash
git branch -M main
```

`-M` 은 "이름을 바꾼다(move), 같은 이름이 있어도 덮어쓴다". 커밋 내용은 그대로이고 이름만 바뀐다.

**2) 올라갈 것이 정확히 무엇인지 먼저 본다.**

```bash
git status            # 커밋 안 된 변경이 남아 있는지
git ls-files          # 추적 중인 파일 전체 목록 — 이 목록이 통째로 GitHub 에 올라간다
```

`git ls-files` 에 없는 파일은 올라가지 않는다 (`.gitignore` 가 걸렀거나 `git add` 를 안 한 것).
반대로 **여기 있는 것은 전부 공개된다.** 공개 전 점검:

```bash
git ls-files | xargs grep -nE '/home/[a-z]|/Users/[A-Za-z]|[A-Za-z0-9_]{32,}' | grep -v '^docs/'
```

내부 절대경로·토큰처럼 보이는 긴 문자열을 찾는다. 아무것도 안 나오면 통과다.

**3) GitHub 저장소를 만들고 연결해서 올린다.** `gh` (GitHub CLI) 가 있으면 한 줄이다.

```bash
gh repo create research-skills --public --source=. --remote=origin --push
```

- `--public` : 공개 저장소. 비공개로 두려면 `--private`
- `--source=.` : 지금 폴더의 기존 local repository 를 쓴다 (빈 저장소를 새로 만들지 않는다)
- `--remote=origin` : 만들어진 GitHub 주소를 `origin` 이라는 별명으로 등록
- `--push` : 현재 브랜치를 바로 밀어 올린다

`gh` 없이 손으로 하면 이렇게 된다 (GitHub 웹에서 빈 저장소를 먼저 만든 뒤):

```bash
git remote add origin https://github.com/<user>/research-skills.git
git push -u origin main
```

- `git remote add origin <주소>` : 주소에 `origin` 이라는 별명을 붙인다. 파일은 아직 안 움직인다
- `git push -u origin main` : 로컬 `main` 의 커밋을 `origin` 으로 보낸다.
  `-u` 는 "앞으로 이 브랜치의 기본 상대를 origin/main 으로 기억해라" — 다음부터는 `git push` 만 치면 된다

**4) 확인.**

```bash
git remote -v          # origin 주소가 fetch/push 두 줄로 보이면 연결됨
gh repo view --web     # 브라우저로 열어 올라간 파일 확인
```

---

## 2. 그 뒤 — 고치고 다시 올리기

서버에서 skill 을 고치거나 새 skill 폴더를 만든 다음:

```bash
cd ~/research-skills
git status                                  # 뭐가 바뀌었는지
git add -A                                  # 바뀐 것 전부를 다음 커밋에 담는다
git commit -m "literature-search skill 추가"  # 스냅샷 하나를 이력에 기록 (아직 로컬)
git push                                    # 그 커밋을 GitHub 로 보낸다
```

네 명령의 역할이 다르다는 점이 핵심이다.

- `git add` 는 **담는다** (staging). 파일을 고친 것만으로는 아무 기록도 안 남는다
- `git commit` 은 **로컬에 기록한다**. 이 시점까지 GitHub 는 아무것도 모른다
- `git push` 가 **처음으로 네트워크를 쓴다**. 이때 GitHub 가 바뀐다

> 새 skill 을 만들면 `skills/<이름>/SKILL.md` 를 추가하는 것만으로 끝이다.
> 플러그인 manifest 는 `skills/` 폴더 전체를 자동으로 읽으므로 `.claude-plugin/` 은 안 고쳐도 된다.

---

## 3. 다른 곳에서 받아 쓰기

```bash
git clone https://github.com/<user>/research-skills.git ~/research-skills
```

`clone` 은 **GitHub 의 저장소를 통째로(이력 포함) 새 폴더에 복제**하고, 그 주소를 `origin` 으로
자동 등록한다. 그래서 clone 한 폴더에서는 바로 `git pull` / `git push` 가 된다.

그 뒤 GitHub 에 새 커밋이 생기면:

```bash
cd ~/research-skills && git pull
```

`pull` 은 "origin 의 새 커밋을 가져와 내 브랜치에 합친다". 내려받은 것을 **덮어쓰는 게 아니라 합친다** —
내가 같은 파일을 고쳐 둔 상태라면 충돌이 나고 git 이 멈춰서 알려준다.

---

## 4. "올리고 다시 받으면 내 서버에 2벌이 되는가?"

**아니다.** 이미 그 저장소가 있는 머신에서는 `git clone` 을 다시 하지 않는다.

| 상황 | 그 머신에 있는 벌수 |
|---|---|
| 서버에서 만들고 `git push` | **1벌** (`~/research-skills`). GitHub 에 있는 건 원격 복제본이지 내 디스크가 아니다 |
| 서버에서 수정 후 `git push` | **1벌** — 같은 폴더가 계속 유일한 작업본이다 |
| GitHub 에서 뭔가 바뀌어 받아올 때 | **1벌** — `git clone` 이 아니라 `git pull` 로 **같은 폴더를 갱신**한다 |
| 노트북에서 처음 받을 때 | 노트북에 1벌 (`git clone`). 서버의 1벌과는 **다른 머신**이다 |

`clone` 은 "그 머신에 아직 없을 때 한 번" 쓰는 명령이고, `pull` 은 "이미 있을 때 갱신" 하는 명령이다.
한 머신에서 clone 을 두 번 하면 그제서야 2벌이 된다 — 그럴 일이 없다.

### 그런데 프로젝트마다 설치하면 복사본이 생기지 않나?

`install.sh` 는 기본이 **심링크**다. `<project>/.claude/skills/daily-research-wrapup` 은
파일이 아니라 `~/research-skills/skills/daily-research-wrapup` 을 가리키는 **바로가기**다.

```
~/research-skills/skills/daily-research-wrapup/     ← 실체 1벌
  ↑ ↑ ↑ (심링크)
~/project/lung_multiome/.claude/skills/daily-research-wrapup
~/project/kidney_drs/.claude/skills/daily-research-wrapup
```

그래서 프로젝트가 열 개여도 실체는 1벌이고, `git pull` 한 번이면 열 개 전부에 반영된다.
`--copy` 로 설치했을 때만 진짜 복사본이 생긴다 — 프로젝트별로 skill 을 다르게 고쳐야 할 때만 쓴다.

Claude Code 플러그인(`claude plugin install`)으로 설치하면 Claude Code 가 자체 캐시 폴더에
저장소를 따로 받아 둔다. 이건 `~/research-skills` 와 별개의 관리 영역이고,
`claude plugin marketplace update research-skills` 로 갱신한다. 개발하면서 쓸 거라면
`~/research-skills` 한 벌 + `install.sh` 심링크 쪽이 단순하다.

---

## 5. branch 로 작업하기

규칙: **main = 지금 바로 써도 되는 완성본.** 확인이 필요한 작업은 branch 에서 하고, 완성되면 main 에 합친다.
오타 · README 한 줄 같은 작은 수정은 main 에서 바로 해도 된다 — 문제가 생기면 revert.

| 상황 | 어디서 |
|---|---|
| 새 skill, SKILL.md 형식 변경, rwrap.py 수정, 며칠 걸리는 작업 | branch |
| 오타, 문구 한두 줄, 링크 수정 | main |

```bash
cd ~/research-skills

# 1) branch 만들기 — 최신 main 에서 출발한다
git switch main
git pull
git switch -c literature-skill          # 새 branch 를 만들고 그리로 옮겨 간다

# 2) 작업 — 중간 commit · push 는 branch 에만 올라간다. main 은 그대로
git add .
git commit -m "literature-review skill 초안"
git push -u origin literature-skill     # 첫 push 만 -u. 다음부터는 git push

# 3) 완성 확인 — 예시가 오류 없이 빌드되고, 슬라이드를 직접 열어 봤다
cd skills/daily-research-wrapup/examples/sample-project
python ../../scripts/rwrap.py build 2026-11-30_2026-12-06_1W
cd ~/research-skills

# 4) main 에 합치기
git switch main
git pull                                # 그사이 main 에 바뀐 게 있으면 먼저 받는다
git merge literature-skill
git push                                # 이제 연구 서버에서 git pull 하면 완성본이 온다

# 5) 다 쓴 branch 지우기
git branch -d literature-skill          # 내 컴퓨터에서
git push origin --delete literature-skill   # GitHub 에서
```

- `git switch -c 이름` = branch 를 만들면서 옮겨 간다. 이미 있는 branch 로 옮길 때는 `-c` 없이 `git switch 이름`
- 지금 어느 branch 인지 = `git branch` → `*` 표시가 현재 branch
- 4) 에서 같은 줄을 main 과 branch 가 서로 다르게 고쳤으면 충돌이 난다 → git 이 그 파일에 양쪽 내용을 표시해 두니 골라서 고치고 `git add` · `git commit`

### main 에 올린 게 별로일 때 — 되돌리기

```bash
git log --oneline                       # 되돌릴 commit 번호 확인
git revert 661682d                      # 그 commit 을 취소하는 새 commit 을 만든다
git push
```

- `revert` = 기록은 남기고 취소 commit 을 하나 더 쌓는다 → push 한 뒤에도 안전
- `reset` 은 기록 자체를 잘라낸다 → push 한 뒤에는 쓰지 않는다. 다른 곳에서 이미 pull 했으면 기록이 꼬인다
- 파일 하나만 예전으로: `git restore --source=661682d -- skills/daily-research-wrapup/SKILL.md`

---

## 6. 자주 쓰는 확인 명령

| 명령 | 답해 주는 것 |
|---|---|
| `git status` | 지금 뭐가 바뀌었고 뭐가 커밋 대기 중인가 |
| `git log --oneline` | 지금까지의 커밋 목록 |
| `git ls-files` | GitHub 에 올라가는 파일 전체 |
| `git remote -v` | 어느 GitHub 저장소에 연결돼 있나 |
| `git diff` | 아직 `add` 안 한 변경 내용 |
| `git show <커밋>` | 그 커밋이 정확히 뭘 바꿨나 |
| `git branch` | branch 목록, `*` = 지금 있는 branch |
| `git log --oneline --graph --all` | branch 가 갈라지고 합쳐진 모양 |
