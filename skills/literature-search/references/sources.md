# 소스 — literature-search 5단계

설정 `literature_sources` 의 소스를 전부 돈다. 건너뛴 소스 → 검색 기록 실패 칸에 이유

## 소스별 찾는 법

| 소스 | 찾는 법 | 왜 |
|---|---|---|
| PubMed | PubMed connector → 없으면 웹 검색 `site:pubmed.ncbi.nlm.nih.gov` | 출판 논문 기본. bioRxiv · Research Square preprint 일부도 색인 |
| Europe PMC | `https://www.ebi.ac.uk/europepmc/webservices/rest/search?query=…&format=json` | PubMed 밖 저널 · 전문 검색 |
| Europe PMC preprint | 같은 주소, 검색식 끝에 `AND SRC:PPR` | bioRxiv · medRxiv · Research Square 를 키워드로 한 번에 → preprint 의 주 소스 |
| bioRxiv · medRxiv | bioRxiv connector → 기간 · 분야로 받고 거르는 단어로 걸러 낸다 | 보조. 키워드 검색 X → 아래 도구 한계 |
| 학회 초록 | 웹 검색: 학회 이름 · 연도 · abstract · 핵심 단어 | 논문보다 1~2년 먼저 |
| NIH RePORTER | 웹 검색 `site:reporter.nih.gov` 또는 사이트에서 키워드 | 지금 누가 같은 것을 하고 있나. PubMed 로는 안 잡힌다 |
| GEO | 웹 검색 `site:ncbi.nlm.nih.gov/geo` · 데이터셋 제목 · 요약 | 논문 전에 데이터가 먼저. PubMed 식이 놓친 논문을 데이터 설명으로 잡기도 한다 |
| 인용 추적 | 핵심 논문마다 Europe PMC `…/MED/<PMID>/citations`. 핵심 논문 없음 → 같음 의심 논문으로 | 검색어가 달라 놓친 연구를 잡는 가장 확실한 길 |

## 검색 규칙

- 검색식 = topic.md 그대로 먼저. 동의어 확장은 소스마다 최대 2개 & 확장한 식을 날짜와 함께 검색식에 적는다
- 기간 = `last` 가 알려 주는 소스별 시작일 ~ 오늘. 첫 검색은 제한 없음
- AND 로 단어를 많이 묶기 X → 결과 0건. 비슷한 말은 OR 로 묶고 AND 는 3~4덩어리까지
- 결과 100건 넘음 → 식이 넓다 → 좁혀서 다시. 그래도 넘으면 본 수 · 전체 수를 실패 칸에 `부분 — 60/284 봄` 처럼
- 리뷰 제외 주제 → PubMed `NOT Review[pt]` · Europe PMC `NOT PUB_TYPE:review`

## 도구 한계 — 실제로 걸린 것

| 도구 | 한계 | 처리 |
|---|---|---|
| PubMed 검색 | 관련도 순 상위 N건만 돌려준다 | 전체 건수를 보고 위 100건 규칙 |
| PubMed 메타데이터 | 한 번에 20개까지 · 논문당 수 KB | 20개씩 나눠 받고, 결과 파일에서 코드로 PMID · DOI · 제목 · 날짜 · 초록만 뽑는다 |
| bioRxiv connector | 키워드 검색 X, 날짜순 · 분야만 | 3개월 = 수천 건 → 실효 없음. Europe PMC preprint 를 먼저 |
| WebFetch → Europe PMC | URL 길이 제한 · 여러 사용자 공유 한도 | 검색식을 짧게. 두 번 실패하면 실패 칸에 적고 넘어간다. 셸에서 네트워크가 되면 curl |
| 모든 도구 | — | ID 는 도구 결과에서 복사. 저장 전에 표의 PMID · DOI 를 받은 메타데이터와 코드로 대조 |

## 소스 도구가 없을 때

- connector 없음 · 연결 실패 → 웹 검색으로 대신
- 그것도 안 됨 → 실패 칸에 이유 → 다음 검색 때 그 소스만 기간이 넓어진다
