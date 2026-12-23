# 설정과 명령 — daily-research-wrapup

## 설정 파일

`.research-skills.yml`. 표준 YAML 이고 저장소 맨 위 `templates/research-skills.example.yml` 이 템플릿이다.

- 현재 폴더부터 위로 올라가며 찾은 설정을 모두 읽는다. 같은 키는 가까운 파일이 이긴다
- 공통 설정은 프로젝트들의 상위 폴더에 하나 둔다. `install.sh` 가 없으면 만들어 준다
- 프로젝트별 차이는 그 프로젝트 폴더의 `.research-skills.yml` 에 바꿀 키만 적는다
- `categories` 는 통째로 덮어쓴다. 프로젝트에서 바꾸면 종류와 세부종류 전체를 다시 적는다
- 설정 파일이 하나도 없으면 전부 기본값으로 돈다

| 키 | 기본값 | 뜻 |
|---|---|---|
| `log_dir` | `daily` | 주간 기록 폴더 |
| `source_root` | 빈값 | `출처` 에 적는 산출물 루트. 안내용이고 검증에 쓰지 않는다 |
| `font` | `맑은 고딕` | pptx 글꼴 |
| `accent` | `2E7DB8` | `요약` 과 `결론` 강조색. RRGGBB |
| `slide_w_in` / `slide_h_in` | `13.333` / `7.5` | 슬라이드 크기. 인치 |
| `raw_file_suffix` | `_raw` | daily-raw 가 쓰는 원문 파일의 접미사. 주간 md 와 같은 폴더에 `<주 ID><접미사>.md` |
| `categories` | 축 A: `analysis`, `literature`, `planning`, `other` / 축 B: `paper`. 세부종류 목록 없음 | 두 축의 종류와 세부종류 목록·뜻 |

## categories 구조

```yaml
categories:
  # 축 A — 답한 방식 (1개 필수)
  analysis:
    description: "내 데이터를 직접 돌려서 답했다"
    subcategories:
      QC: "세포 · 유전자 필터링, 품질 지표 확인"
      RNA+ATAC: "RNA 와 ATAC 을 함께 사용"
  literature:
    description: "남이 쓴 자료를 읽고 답했다"
    subcategories:
      Tool: "tool 개발 논문"
  planning: "무엇을 할지 설계 · 계획했다"
  # 축 B — 논문 작성 위치 (선택, 축 A 와 함께)
  paper:
    description: "논문 쓸 때 어디에 들어갈 내용인가"
    subcategories:
      intro: "Introduction"
      result: "Results"
      method: "Methods"
      discussion: "Discussion"
      limitation: "Limitations"
  other:
```

- `categories` 아래 이름이 `종류` 에 쓸 수 있는 값이다. 축 A 종류는 한 질문에 1개 필수, 축 B 종류(`paper`)는 선택 — 두 축을 **함께** 달 수 있다
- `subcategories` 아래 이름이 그 종류의 `세부종류` 에 쓸 수 있는 값이다. 없으면 자유 입력이다
- `description` 과 세부종류 뒤 설명은 AI 가 분류할 때 읽는 기준이다. 값을 추가하면 설명도 함께 적는다
- 설명은 큰따옴표로 감싼다. 콜론이 들어가도 깨지지 않는다
- 이름만 간단히 적을 수도 있다. `categories: [analysis, literature, meeting]`

## 명령

| 명령 | 하는 일 |
|---|---|
| `path [TARGET]` | 그 주의 md 경로 |
| `init [TARGET]` | 그 주 md 와 `assets/<날짜>/` 를 만든다. 있으면 덮어쓰지 않는다 |
| `check TARGET` | 필수 필드, 종류, 세부종류, 머리글 순서를 검사한다 |
| `build TARGET` | md 에서 pptx 를 만든다 |
| `from-raw [TARGET]` | daily-raw 가 쓴 `<주ID>_raw.md` 를 읽어 wrapup 포맷 draft 를 stdout 으로. 자동 채움 (질문·종류·출처·현재상태→결론·다음할일) 외에는 `<TODO>` 자리. 주간 md 에 직접 쓰지는 않는다 |

TARGET 은 md 경로, 주 ID, `YYYY-MM-DD` 중 하나다.
의존성은 `PyYAML` 이 설정 파일이 있을 때, `python-pptx` 와 `Pillow` 가 `build` 에만 필요하다.
