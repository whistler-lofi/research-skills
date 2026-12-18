# 설정 — literature-search

`.research-skills.yml` — 프로젝트 폴더부터 위로 올라가며 찾고, 가까운 파일이 이긴다

| 키 | 기본값 | 뜻 |
|---|---|---|
| `project_file` | `PROJECT.md` | 프로젝트 설명 파일, 프로젝트 루트 기준. 3축 · 핵심 논문 초안의 재료. 빈값 = 안 읽음 |
| `literature_dir` | `daily/literature` | 주제 폴더를 두는 곳 |
| `literature_sources` | PubMed · Europe PMC · Europe PMC preprint · bioRxiv · medRxiv · 학회 초록 · NIH RePORTER · GEO · 인용 추적 | 매번 도는 소스 = 검색 기록 표의 줄 |

- 주제별 검색식 · 3축 · 핵심 논문 → 설정 X, 각 주제의 `topic.md` 에
- 폴더 전체를 읽지 않는다 → `project_file` 하나만

## 명령

| 명령 | 하는 일 |
|---|---|
| `topics` | 주제 목록 · 최신 표 · 등급 개수 |
| `new <주제> --question "…" [--reviews]` | 주제 폴더 & topic.md 뼈대. PROJECT.md 경로를 알려 준다 |
| `last <주제>` | 소스별 시작일 · 검색식 · 핵심 논문 상태 |
| `init <주제>` | 오늘 검색 기록 표 뼈대 |
| `seen <주제> ID …` | 새것 · 이미 표에 있음 |
| `save <주제> [new.csv]` | 최신 표 + 새 줄 → 날짜 표 & topic.md 최신 표 · 핵심 논문 O/X · 이력 |
| `check [<주제>]` | 형식 · 개수 · 핵심 논문 검사. 오류는 전부 모아서 |

의존성: Python 3 & PyYAML — 설정 파일이 있을 때만
