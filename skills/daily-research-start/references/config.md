# 설정과 명령 — daily-research-start

## 설정

`.research-skills.yml` 을 현재 폴더부터 위로 올라가며 모두 읽고, 가까운 파일이 이긴다.

| 키 | 기본값 | 뜻 |
|---|---|---|
| `backlog_file` | `daily/backlog.md` | 할 일과 아이디어를 모아두는 파일. 프로젝트 루트 기준 |
| `project_file` | `PROJECT.md` | 연구 설명 파일. 프로젝트 루트 기준. 지난 기록이 없을 때 1단계에서 읽는다 |
| `ticktick_project` | 빈값 | 미해결 항목을 알림용으로 넣을 TickTick 프로젝트 이름. 빈값이면 쓰지 않는다 |

주간 md 경로와 주 계산은 daily-research-wrapup 의 `log_dir` 을 따른다.

## 명령

| 명령 | 하는 일 |
|---|---|
| `last [날짜]` | 지난 기록의 질문, 요약, 다음 할 일과 backlog.md 목록 앞부분. 기록이 없으면 `PROJECT.md` 경로도 |
| `plan --question "…" --done "…" --first "…" [--skip "…"] [--from "…"] [--date …]` | 그날 계획 블록을 쓴다. 이미 있으면 바꾼다 |
| `backlog` | backlog.md 목록 보기 |
| `backlog add "…"` | 할 일 섹션에 추가 |
| `backlog idea "…"` | 생각/아이디어 섹션에 추가 |
| `backlog done N` | N번 할 일에 완료 표시 |
| `path [날짜]` | 그 날짜가 속한 주의 md 경로 |

의존성은 없다. 혼자 동작한다. `PyYAML` 은 설정 파일을 읽을 때만 쓰고, 없으면 기본값으로 돈다.
daily-research-wrapup 이 같이 설치돼 있으면 그 `rwrap.py` 로 설정, 주 계산, 형식 검사까지 한다.
