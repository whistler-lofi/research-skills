# at2_fate_determine

## 주제
- 질문: 폐 손상 후 AT2 lineage 가 acute 와 chronic 에서 어떤 fate 로 가는가
- 만든 날: 2026-12-15
- 리뷰: 포함
- 최신 표: at2_fate_determine_2026-12-22_updated.csv

## 3축 — 겹침을 판단하는 기준
- 질문: AT2 → AT1 분화 경로 · transitional state 유지 · fate 결정 인자
- 대상: mouse 폐 손상 모델 · AT2 · Krt8+ transitional · AT1
- 방법: scRNA-seq · trajectory 추론 · lineage tracing
- 출처: PROJECT.md 연구 질문 · 실험 설계 → 사용자 확인 2026-12-15

## 핵심 논문 — 검색이 제대로 됐는지 보는 기준
| 논문 | ID | 출처 | 마지막 확인 |
|---|---|---|---|
| 가상 핵심 A — Krt8 전이 상태 지도 | PMID:99000101 | 사용자 — PROJECT.md | O 2026-12-22 |
| 가상 핵심 B — AT2 lineage tracing | PMID:99000102 | 리뷰: 가상 리뷰 R 2025 | O 2026-12-22 |
| 가상 핵심 C — ADI 상태 정의 | PMID:99000103 | 리뷰: 가상 리뷰 R 2025 | O 2026-12-22 |
| 가상 — 만성 섬유화 AT2 fate probability | DOI:10.1101/2026.09.01.900201 | 첫 검색 승인 — 회귀용 | O 2026-12-22 |

## 검색식
- PubMed · Europe PMC: `("alveolar type 2" OR AT2) AND (fate OR trajectory) AND injury` — 리뷰 포함이라 유형 필터 없음
- 추가 2026-12-15: `Krt8 AND (transitional OR ADI) AND alveolar` ← 핵심 C 를 놓쳐서
- bioRxiv 거르는 단어: alveolar, AT2, transitional, fate
- 학회: ATS · ERS 초록 — "AT2 transitional fibrosis"
- 연구비: NIH RePORTER — "alveolar epithelial plasticity"
- 인용 추적: 핵심 논문을 인용한 논문

## 검색 기록

### 2026-12-22 — 소스마다 지난 성공 검색 이후
| 소스 | 결과 | 새것 | 표에 넣음 | 실패 |
|---|---|---|---|---|
| PubMed | 18 | 4 | 3 | — |
| Europe PMC | 20 | 2 | 0 | — |
| Europe PMC preprint | 9 | 2 | 1 | — |
| bioRxiv |  |  |  | 연결 실패 → 다음에 12-15 부터 다시 |
| 학회 초록 | 4 | 4 | 1 | — |
| NIH RePORTER | 6 | 1 | 0 | — |
| GEO | 3 | 1 | 0 | — |
| 인용 추적 | 41 | 5 | 0 | — |

### 2026-12-15 — 첫 검색, 기간 제한 없음
| 소스 | 결과 | 새것 | 표에 넣음 | 실패 |
|---|---|---|---|---|
| PubMed | 42 | 42 | 2 | — |
| Europe PMC | 51 | 9 | 0 | — |
| Europe PMC preprint | 14 | 14 | 1 | — |
| bioRxiv | 8 | 2 | 0 | — |
| 학회 초록 | 6 | 6 | 0 | — |
| NIH RePORTER | 5 | 5 | 1 | — |
| GEO | 7 | 7 | 0 | — |
| 인용 추적 | 63 | 20 | 1 | — |

## 이력
| 날짜 | 표 | 같음 의심 · 부분 · 인접 | 차별점 | 판정 |
|---|---|---|---|---|
| 2026-12-15 | at2_fate_determine_2026-12-15.csv | 0 · 4 · 1 | 상태 정의 · 급성 lineage 까지 → acute 와 chronic 의 fate 결정 인자 비교는 없음 | 계속 |
| 2026-12-22 | at2_fate_determine_2026-12-22_updated.csv | 1 · 6 · 2 | 같음 의심 1건 → 원문 확인 전까지 차별점 보류 | 대기 |

## 놓친 것 — 검색식을 고친 이유
- 2026-12-15: 가상 핵심 C 누락 — 리뷰에는 있는데 검색에 안 걸림 → 검색식에 "ADI" · "Krt8" 없음 → 추가
