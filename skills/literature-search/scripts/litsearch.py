#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""literature-search — 주제별 비슷한 연구 비교표 관리.

검색은 AI 가 가진 도구로 한다 — PubMed · Europe PMC · bioRxiv connector, 웹 검색 등.
이 스크립트는 검색하지 않는다. 주제 폴더를 만들고, 이미 본 것을 거르고,
날짜별 CSV 를 합쳐 저장하고, 형식 · 핵심 논문을 검사한다. AI 없이도 혼자 돈다.

사용법
  python litsearch.py topics                      주제 목록 — 최신 표 · 마지막 검색 · 등급 개수
  python litsearch.py new TOPIC --question Q [--reviews]
                                                  주제 폴더 + topic.md 뼈대. --reviews = 리뷰 포함
  python litsearch.py last TOPIC [DATE]           소스별 검색 시작일 · 검색식 · 핵심 논문 상태
  python litsearch.py init TOPIC [--date DATE]    topic.md 에 오늘 검색 기록 표 뼈대
  python litsearch.py seen TOPIC ID [ID ...]      새것 / 이미 표에 있음 으로 나눠 찍는다
  python litsearch.py save TOPIC [NEW.csv] [--date DATE]
                                                  최신 표 + 새 줄 → <TOPIC>_<DATE>[_updated].csv
                                                  topic.md 의 최신 표 · 핵심 논문 · 이력을 갱신
  python litsearch.py check [TOPIC]               형식 검사. 생략 시 주제 전부

설정 project_file = 프로젝트 설명 파일, 기본 PROJECT.md → new · last 가 경로를 알려 준다. 읽는 건 AI

TOPIC = 영어 소문자 · 숫자 · _ · -   예: at2_fate_determine
ID    = PMID:123 · DOI:10.1101/… · GSE123 · 과제 번호 · URL. 한 연구의 여러 판은 ' / ' 로
DATE  = YYYY-MM-DD, 생략 시 오늘
"""
import sys, os, re, csv, glob, argparse, datetime as dt

CONFIG_NAME = ".research-skills.yml"
DEFAULT_SOURCES = ["PubMed", "Europe PMC", "Europe PMC preprint", "bioRxiv", "medRxiv",
                   "학회 초록", "NIH RePORTER", "GEO", "인용 추적"]
DEFAULTS = {"literature_dir": "daily/literature", "literature_sources": DEFAULT_SOURCES, "project_file": "PROJECT.md"}

COLUMNS = ["상태", "등급", "제목", "저자", "날짜", "종류", "논문 유형", "게재처", "ID", "링크",
           "질문 겹침", "대상 겹침", "방법 겹침", "겹치는 점", "다른 점", "처음 본 날"]
REQUIRED = ["등급", "제목", "날짜", "종류", "ID", "질문 겹침", "대상 겹침", "방법 겹침", "겹치는 점", "다른 점"]
AXES = ["질문 겹침", "대상 겹침", "방법 겹침"]
GRADES = {"같음 의심": 3, "부분": 2, "인접": 1}          # 등급 = O 개수. 0개 = 무관 → 표에 넣지 않는다
KINDS = ["논문", "preprint", "학회", "과제", "데이터", "웹"]
PAPER_KINDS = ("논문", "preprint")                   # 논문 유형을 채우는 종류
PAPER_TYPES = ["Article", "Review"]
REVIEW_OPTS = ["포함", "제외"]
VERDICTS = ["계속", "조정", "전환", "대기"]
SECTIONS = ["주제", "3축", "핵심 논문", "검색식", "검색 기록", "이력", "놓친 것"]
EMPTY = ("", "-", "—", "…")

RE_TOPIC = re.compile(r"^[a-z0-9][a-z0-9_-]*$")
RE_DATE = re.compile(r"^\d{4}(-\d{2}(-\d{2})?)?$")
RE_LOGHEAD = re.compile(r"^###\s+(\d{4}-\d{2}-\d{2})\b(.*)$")
RE_CSVNAME = re.compile(r"_(\d{4}-\d{2}-\d{2})(_updated)?\.csv$")
RE_PMID = re.compile(r"PMID\s*[:：]?\s*(\d+)", re.I)
RE_DOI = re.compile(r"(?:DOI\s*[:：]?\s*|doi\.org/)?(10\.\d{4,9}/[^\s,;·|]+)", re.I)


class FormatError(Exception):
    pass


# ---------------------------------------------------------------- 설정 · 경로

def load_config():
    """현재 폴더부터 위로 올라가며 .research-skills.yml 을 모두 읽는다. 가까운 파일이 이긴다."""
    cfg = {"literature_dir": DEFAULTS["literature_dir"], "literature_sources": list(DEFAULT_SOURCES),
           "project_file": DEFAULTS["project_file"]}
    here = os.getcwd()
    found, root, d = [], None, here
    while True:
        if root is None and (os.path.isdir(os.path.join(d, ".claude")) or os.path.exists(os.path.join(d, CONFIG_NAME))):
            root = d
        if os.path.exists(os.path.join(d, CONFIG_NAME)):
            found.append(os.path.join(d, CONFIG_NAME))
        if os.path.dirname(d) == d:
            break
        d = os.path.dirname(d)
    cfg["_root"] = root or here
    if not found:
        return cfg
    try:
        import yaml
    except ImportError:
        raise FormatError("%s 를 읽으려면 PyYAML 이 필요하다 — pip install pyyaml" % found[0])
    for p in reversed(found):
        try:
            data = yaml.safe_load(open(p, encoding="utf-8")) or {}
        except yaml.YAMLError as e:
            raise FormatError("%s 를 YAML 로 읽지 못했다: %s" % (p, e))
        if not isinstance(data, dict):
            continue
        for k in ("literature_dir", "project_file"):
            if data.get(k) is not None:
                cfg[k] = str(data[k])
        v = data.get("literature_sources")
        if v:
            cfg["literature_sources"] = [str(x) for x in v] if isinstance(v, list) else [str(v)]
    return cfg


def project_file(cfg):
    """프로젝트 설명 파일 경로 — 없으면 None"""
    if not cfg.get("project_file"):
        return None
    p = os.path.join(cfg["_root"], cfg["project_file"])
    return p if os.path.exists(p) else None


def lit_dir(cfg):
    return os.path.join(cfg["_root"], cfg["literature_dir"])


def topic_dir(cfg, topic):
    if not RE_TOPIC.match(topic):
        raise FormatError("주제 이름 '%s' 는 영어 소문자 · 숫자 · _ · - 만 — 예: at2_fate_determine" % topic)
    return os.path.join(lit_dir(cfg), topic)


def topic_md(cfg, topic):
    return os.path.join(topic_dir(cfg, topic), "topic.md")


def need_topic(cfg, topic):
    p = topic_md(cfg, topic)
    if not os.path.exists(p):
        raise FormatError("주제 없음: %s — 먼저 litsearch.py new %s --question \"…\"" % (topic, topic))
    return p


def csv_files(cfg, topic):
    """날짜순 [(date, path)]"""
    out = []
    for p in glob.glob(os.path.join(topic_dir(cfg, topic), topic + "_*.csv")):
        m = RE_CSVNAME.search(os.path.basename(p))
        if m:
            out.append((m.group(1), p))
    return sorted(out)


def latest_csv(cfg, topic):
    f = csv_files(cfg, topic)
    return f[-1] if f else (None, None)


def all_topics(cfg):
    return sorted(os.path.basename(os.path.dirname(p)) for p in glob.glob(os.path.join(lit_dir(cfg), "*", "topic.md")))


# ---------------------------------------------------------------- ID

def norm_one(s):
    s = s.strip()
    if not s:
        return None
    m = RE_PMID.search(s) or re.match(r"^(\d+)$", s)
    if m:
        return "PMID:" + m.group(1)
    m = RE_DOI.search(s)
    if m:
        return "DOI:" + m.group(1).rstrip(".").lower()
    m = re.match(r"^(GSE|GSM|SRP|PRJNA|E-MTAB-)\s*[:：]?\s*(\w+)$", s, re.I)
    if m:
        return (m.group(1) + m.group(2)).upper()
    s = re.sub(r"^https?://", "", s, flags=re.I).rstrip("/")
    return s.lower()


def norm_ids(field):
    """'PMID:1 / DOI:10.1101/x' → {'PMID:1', 'DOI:10.1101/x'}"""
    out = set()
    for part in re.split(r"\s+/\s+|\s*\|\s*|\s*;\s*", field or ""):
        n = norm_one(part)
        if n:
            out.add(n)
    return out


# ---------------------------------------------------------------- CSV

def read_csv(path):
    with open(path, encoding="utf-8-sig", newline="") as fh:
        r = csv.DictReader(fh)
        cols = r.fieldnames or []
        rows = [dict((k.strip(), (v or "").strip()) for k, v in row.items() if k) for row in r]
    return [c.strip() for c in cols], rows


def write_csv(path, rows):
    # utf-8-sig = BOM → Windows 엑셀에서 한글이 안 깨진다
    with open(path, "w", encoding="utf-8-sig", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=COLUMNS, extrasaction="ignore")
        w.writeheader()
        for r in rows:
            w.writerow({c: r.get(c, "") for c in COLUMNS})


def row_errors(rows, where, need_state=True, reviews="포함"):
    errs, seen = [], {}
    for i, r in enumerate(rows, 2):            # 1행 = 머리
        tag = "%s:%d" % (where, i)
        for c in REQUIRED + (["상태", "처음 본 날"] if need_state else []):
            if r.get(c, "") in EMPTY:
                errs.append("[%s] '%s' 가 비었다" % (tag, c))
        g = r.get("등급", "")
        if g and g not in GRADES:
            errs.append("[%s] 등급 '%s' 는 %s 중 하나 — 무관은 표에 넣지 않는다" % (tag, g, " · ".join(GRADES)))
        bad_axis = [a for a in AXES if r.get(a, "") not in ("O", "X", "")]
        for a in bad_axis:
            errs.append("[%s] '%s' 는 O · X 중 하나 — '%s'" % (tag, a, r[a]))
        if g in GRADES and not bad_axis and all(r.get(a) for a in AXES):
            n = sum(r[a] == "O" for a in AXES)
            if n != GRADES[g]:
                errs.append("[%s] 등급 '%s' = O %d개여야 하는데 O 가 %d개" % (tag, g, GRADES[g], n))
        k = r.get("종류", "")
        if k and k not in KINDS:
            errs.append("[%s] 종류 '%s' 는 %s 중 하나" % (tag, k, " · ".join(KINDS)))
        pt = r.get("논문 유형", "")
        if k in PAPER_KINDS and pt not in PAPER_TYPES:
            errs.append("[%s] 종류 '%s' 는 논문 유형 %s 중 하나를 채운다 — '%s'" % (tag, k, " · ".join(PAPER_TYPES), pt))
        elif k and k not in PAPER_KINDS and pt not in EMPTY:
            errs.append("[%s] 종류 '%s' 는 논문 유형을 비운다 — 논문 · preprint 만" % (tag, k))
        if reviews == "제외" and pt == "Review":
            errs.append("[%s] Review 인데 이 주제는 '리뷰: 제외' — 사용자가 '리뷰 포함' 이라고 할 때만" % tag)
        for c in ("날짜", "처음 본 날"):
            v = r.get(c, "")
            if v and not RE_DATE.match(v):
                errs.append("[%s] %s '%s' 는 YYYY-MM-DD · YYYY-MM · YYYY" % (tag, c, v))
        if need_state and r.get("상태") and r["상태"] not in ("새것", "기존"):
            errs.append("[%s] 상태 '%s' 는 새것 · 기존" % (tag, r["상태"]))
        for n in norm_ids(r.get("ID", "")):
            if n in seen:
                errs.append("[%s] ID %s 가 %d행과 겹친다 — 한 연구는 한 줄, 여러 판은 ID 에 ' / ' 로" % (tag, n, seen[n]))
            else:
                seen[n] = i
    return errs


def grade_counts(rows):
    return [sum(r.get("등급") == g for r in rows) for g in GRADES]


def sort_rows(rows):
    """같음 의심 → 부분 → 인접, 같은 등급 안에서는 최신 날짜부터"""
    rows = sorted(rows, key=lambda r: r.get("날짜", ""), reverse=True)
    return sorted(rows, key=lambda r: -GRADES.get(r.get("등급"), 0))


# ---------------------------------------------------------------- topic.md

def read_md(path):
    return open(path, encoding="utf-8").read().split("\n")


def write_md(path, lines):
    open(path, "w", encoding="utf-8", newline="").write("\n".join(lines))


def section_range(lines, name):
    """'## name…' 의 [시작, 끝) — 머리줄 다음부터 다음 '## ' 전까지"""
    start = None
    for i, ln in enumerate(lines):
        if ln.startswith("## "):
            if start is not None:
                return start, i
            if ln[3:].strip().startswith(name):
                start = i + 1
    return (start, len(lines)) if start is not None else (None, None)


def kv_in(lines, a, b):
    out = {}
    for ln in lines[a:b]:
        m = re.match(r"^-\s*([^:：]+?)\s*[:：]\s*(.*)$", ln)
        if m:
            out[m.group(1).strip()] = m.group(2).strip()
    return out


def table_rows(lines, a, b):
    """표의 본문 줄 [(줄번호, [칸...])] — 머리줄 · 구분줄 제외"""
    out, seen_head = [], False
    for i in range(a, b):
        ln = lines[i].strip()
        if not ln.startswith("|"):
            continue
        cells = [c.strip() for c in ln.strip("|").split("|")]
        if not seen_head:
            seen_head = True; continue
        if all(re.match(r"^:?-+:?$", c) for c in cells if c):
            continue
        out.append((i, cells))
    return out


def topic_reviews(lines):
    """주제 섹션 '리뷰: 포함 · 제외'. 없으면 제외"""
    a, b = section_range(lines, "주제")
    return kv_in(lines, a, b).get("리뷰", "제외") if a is not None else "제외"


def search_logs(lines):
    """검색 기록 → [(date, {소스: 실패칸}, 줄번호)]"""
    a, b = section_range(lines, "검색 기록")
    if a is None:
        return []
    logs, cur = [], None
    for i in range(a, b):
        m = RE_LOGHEAD.match(lines[i])
        if m:
            cur = (m.group(1), {}, i); logs.append(cur)
    # 표 읽기 — 각 기록 머리 아래부터 다음 머리 전까지
    out = []
    for n, (d, _, i) in enumerate(logs):
        end = logs[n + 1][2] if n + 1 < len(logs) else b
        src = {}
        for j, cells in table_rows(lines, i + 1, end):
            if len(cells) >= 5:
                src[cells[0]] = (cells, j)
        out.append((d, src, i))
    return out


def source_since(lines, sources):
    """소스마다 마지막으로 성공한 검색 날짜. 없으면 None = 기간 제한 없음"""
    since = {s: None for s in sources}
    for d, src, _ in search_logs(lines):
        for s, (cells, _) in src.items():
            fail = cells[4] if len(cells) > 4 else ""
            if cells[1] not in EMPTY and fail in EMPTY:
                if s not in since or since[s] is None or d > since[s]:
                    since[s] = d
    return since


CORE_COLS = ["논문", "ID", "출처", "마지막 확인"]


def core_kind(src):
    """출처 → 독립 = 검색과 무관하게 들어온 것 · 회귀 = 검색 결과에서 승인한 것 · None = 형식 오류"""
    s = src.strip()
    if s.startswith("사용자") or s.startswith("리뷰"):
        return "독립"
    if "회귀" in s:
        return "회귀"
    return None


def core_papers(lines):
    """[{line, 논문, ID, 출처, 확인, cells}] — 표는 논문 · ID · 출처 · 마지막 확인"""
    a, b = section_range(lines, "핵심 논문")
    if a is None:
        return []
    out = []
    for i, cells in table_rows(lines, a, b):
        if not any(cells):
            continue
        c = (cells + [""] * 4)[:4]
        out.append({"line": i, "논문": c[0], "ID": c[1], "출처": c[2], "확인": c[3], "n": len(cells)})
    return out


def set_core_status(lines, ids_in_table, date):
    """핵심 논문 표 '마지막 확인' 칸을 O/X + 날짜로"""
    missing = []
    for c in core_papers(lines):
        ids = norm_ids(c["ID"])
        if not ids:
            continue
        ok = bool(ids & ids_in_table)
        if not ok:
            missing.append(c["논문"])
        c["확인"] = "%s %s" % ("O" if ok else "X", date)
        lines[c["line"]] = "| " + " | ".join(c[k] for k in ("논문", "ID", "출처", "확인")) + " |"
    return missing


def set_latest(lines, name):
    a, b = section_range(lines, "주제")
    for i in range(a, b):
        if re.match(r"^-\s*최신 표\s*[:：]", lines[i]):
            lines[i] = "- 최신 표: " + name
            return
    lines.insert(a, "- 최신 표: " + name)


def upsert_history(lines, date, name, counts):
    a, b = section_range(lines, "이력")
    rows = table_rows(lines, a, b)
    cnt = " · ".join(str(c) for c in counts)
    for i, cells in rows:
        if cells[0] == date:
            cells = (cells + [""] * 5)[:5]
            cells[1], cells[2] = name, cnt
            lines[i] = "| " + " | ".join(cells) + " |"
            return
    last = rows[-1][0] if rows else None
    if last is None:
        # 머리 · 구분 줄 다음
        for i in range(a, b):
            if lines[i].strip().startswith("|---") or re.match(r"^\|\s*:?-", lines[i].strip()):
                last = i; break
    lines.insert(last + 1, "| %s | %s | %s |  | 대기 |" % (date, name, cnt))


# ---------------------------------------------------------------- 명령

def cmd_topics(cfg):
    ts = all_topics(cfg)
    if not ts:
        print("주제 없음: %s" % lit_dir(cfg)); return
    for t in ts:
        lines = read_md(topic_md(cfg, t))
        a, b = section_range(lines, "주제")
        q = kv_in(lines, a, b).get("질문", "") if a is not None else ""
        d, p = latest_csv(cfg, t)
        if p:
            _, rows = read_csv(p)
            c = grade_counts(rows)
            nrev = sum(r.get("논문 유형") == "Review" for r in rows)
            print("%s — %s\n  최신 표 %s · 같음 의심 %d · 부분 %d · 인접 %d · 리뷰 %s %d편"
                  % (t, q, os.path.basename(p), *c, topic_reviews(lines), nrev))
        else:
            print("%s — %s\n  표 없음" % (t, q))


def skeleton(topic, question, date, reviews="제외"):
    return "\n".join([
        "# %s" % topic, "",
        "## 주제", "- 질문: %s" % question, "- 만든 날: %s" % date, "- 리뷰: %s" % reviews, "- 최신 표: 없음", "",
        "## 3축 — 겹침을 판단하는 기준",
        "- 질문: ", "- 대상: ", "- 방법: ", "- 출처: ", "",
        "## 핵심 논문 — 검색이 제대로 됐는지 보는 기준",
        "| 논문 | ID | 출처 | 마지막 확인 |", "|---|---|---|---|", "",
        "## 검색식", "", "",
        "## 검색 기록", "",
        "## 이력",
        "| 날짜 | 표 | 같음 의심 · 부분 · 인접 | 차별점 | 판정 |", "|---|---|---|---|---|", "",
        "## 놓친 것 — 검색식을 고친 이유", "",
    ])


def cmd_new(cfg, topic, question, date, reviews=False):
    d = topic_dir(cfg, topic)
    p = os.path.join(d, "topic.md")
    if os.path.exists(p):
        print("이미 있음: %s — 새로 만들지 않고 이어서 쓴다" % p); return
    if not question:
        raise FormatError("--question 이 필요하다 — 주제 질문 한 줄")
    os.makedirs(d, exist_ok=True)
    rv = "포함" if reviews else "제외"
    open(p, "w", encoding="utf-8", newline="").write(skeleton(topic, question, date.isoformat(), rv))
    print("만듦: %s — 리뷰 %s. 3축 · 핵심 논문 · 검색식을 채운다" % (p, rv))
    pf = project_file(cfg)
    print("프로젝트 설명: %s" % (pf + " → 3축 초안 · 핵심 논문을 여기서 먼저" if pf else "없음 — %s" % cfg["project_file"]))


def cmd_last(cfg, topic, today):
    p = need_topic(cfg, topic)
    lines = read_md(p)
    a, b = section_range(lines, "주제")
    print("주제: %s — %s" % (topic, kv_in(lines, a, b).get("질문", "-")))
    print("리뷰: %s" % topic_reviews(lines))
    d, cp = latest_csv(cfg, topic)
    if cp:
        _, rows = read_csv(cp)
        print("최신 표: %s — %d줄 · 같음 의심 %d · 부분 %d · 인접 %d" % (os.path.basename(cp), len(rows), *grade_counts(rows)))
    else:
        print("최신 표: 없음 — 첫 검색. 기간 제한 없이 본다")
    print("소스별 검색 기간")
    for s, since in source_since(lines, cfg["literature_sources"]).items():
        print("  %-20s %s ~ %s" % (s, since or "제한 없음", today))
    a, b = section_range(lines, "검색식")
    qs = [ln for ln in lines[a:b] if ln.strip()] if a is not None else []
    print("검색식:" + ("" if qs else " 없음 — topic.md 검색식을 먼저 채운다"))
    for ln in qs:
        print("  " + ln)
    cores = core_papers(lines)
    ind = [c for c in cores if core_kind(c["출처"]) == "독립"]
    print("핵심 논문: %d편 · 사각지대 검사용 %d편" % (len(cores), len(ind))
          + ("" if ind else " — 사용자 · 리뷰 출처가 없다. 아는 논문이나 리뷰를 정하면 놓친 것을 잴 수 있다"))
    for c in cores:
        print("  %s · %s · %s · %s" % (c["논문"], c["ID"], c["출처"] or "출처 없음", c["확인"] or "확인 전"))
    pf = project_file(cfg)
    print("프로젝트 설명: %s" % (pf or "없음 — %s" % cfg["project_file"]))


def cmd_init(cfg, topic, date):
    p = need_topic(cfg, topic)
    lines = read_md(p)
    ds = date.isoformat()
    if any(d == ds for d, _, _ in search_logs(lines)):
        print("이미 있음: %s 검색 기록 — 그 표를 고친다" % ds); return
    since = source_since(lines, cfg["literature_sources"])
    first = all(v is None for v in since.values())
    head = "### %s — %s" % (ds, "첫 검색, 기간 제한 없음" if first else "소스마다 지난 성공 검색 이후")
    block = [head, "| 소스 | 결과 | 새것 | 표에 넣음 | 실패 |", "|---|---|---|---|---|"]
    block += ["| %s |  |  |  |  |" % s for s in cfg["literature_sources"]]
    block.append("")
    a, b = section_range(lines, "검색 기록")
    if a is None:
        raise FormatError("%s 에 '## 검색 기록' 이 없다" % p)
    # 새 기록이 위로 — 섹션 첫 줄 빈칸 다음
    ins = a + 1 if a < len(lines) and lines[a].strip() == "" else a
    lines[ins:ins] = block
    write_md(p, lines)
    print("만듦: %s 검색 기록 표 — 소스마다 결과 · 새것 · 표에 넣음, 실패면 이유" % ds)


def cmd_seen(cfg, topic, raw):
    need_topic(cfg, topic)
    _, cp = latest_csv(cfg, topic)
    have = set()
    if cp:
        for r in read_csv(cp)[1]:
            have |= norm_ids(r.get("ID", ""))
    new, old = [], []
    for r in raw:
        n = norm_one(r)
        if not n:
            continue
        (old if n in have else new).append(n)
    print("새것 %d: %s" % (len(new), " ".join(dict.fromkeys(new)) or "-"))
    print("이미 표에 있음 %d: %s" % (len(old), " ".join(old) or "-"))


def cmd_save(cfg, topic, new_csv, date):
    p = need_topic(cfg, topic)
    ds = date.isoformat()
    files = csv_files(cfg, topic)
    base = []
    if files:
        base = read_csv(files[-1][1])[1]
    n_rev_drop = 0
    if topic_reviews(read_md(p)) == "제외":
        # 리뷰 포함 → 제외 로 바꾼 주제 → 새 표에서 리뷰를 뺀다. 지난 파일은 그대로
        kept = [r for r in base if r.get("논문 유형") != "Review"]
        n_rev_drop = len(base) - len(kept); base = kept
    added = []
    if new_csv:
        if not os.path.exists(new_csv):
            raise FormatError("없음: %s" % new_csv)
        cols, added = read_csv(new_csv)
        miss = [c for c in REQUIRED if c not in cols]
        if miss:
            raise FormatError("%s 에 열이 없다: %s — 열 이름은 %s" % (new_csv, " · ".join(miss), " · ".join(COLUMNS)))
        errs = row_errors(added, os.path.basename(new_csv), need_state=False, reviews=topic_reviews(read_md(p)))
        if errs:
            print("\n".join(errs)); raise SystemExit(1)
    have = {}
    for r in base:
        for n in norm_ids(r.get("ID", "")):
            have[n] = r
    n_new, n_dup, n_pub = 0, 0, 0
    for r in added:
        ids = norm_ids(r.get("ID", ""))
        hit = next((have[i] for i in ids if i in have), None)
        if hit:
            # 같은 연구의 다른 판 → 한 줄로. ID 를 합치고, preprint 가 출판되면 출판본 정보로
            extra = ids - norm_ids(hit["ID"])
            if extra:
                hit["ID"] = r["ID"] if norm_ids(hit["ID"]) <= ids else hit["ID"] + " / " + " / ".join(sorted(extra))
            if hit.get("종류") == "preprint" and r.get("종류") == "논문":
                for c in ("종류", "게재처", "날짜", "링크"):
                    if r.get(c):
                        hit[c] = r[c]
                n_pub += 1
            n_dup += 1; continue
        r = dict(r); r["처음 본 날"] = ds
        base.append(r); n_new += 1
        for i in ids:
            have[i] = r
    for r in base:
        r["상태"] = "새것" if r.get("처음 본 날") == ds else "기존"
    rows = sort_rows(base)
    earlier = [f for f in files if f[0] < ds]
    name = "%s_%s%s.csv" % (topic, ds, "_updated" if earlier else "")
    out = os.path.join(topic_dir(cfg, topic), name)
    write_csv(out, rows)
    # topic.md 갱신
    lines = read_md(p)
    set_latest(lines, name)
    ids_all = set()
    for r in rows:
        ids_all |= norm_ids(r.get("ID", ""))
    missing = set_core_status(lines, ids_all, ds)
    upsert_history(lines, ds, name, grade_counts(rows))
    write_md(p, lines)
    print("저장: %s — %d줄 · 새것 %d · 이미 있던 것 %d" % (out, len(rows), n_new, n_dup)
          + (" · preprint → 출판 %d" % n_pub if n_pub else ""))
    print("  같음 의심 %d · 부분 %d · 인접 %d" % tuple(grade_counts(rows)))
    if n_rev_drop:
        print("  리뷰: 제외 → 지난 표의 리뷰 %d편을 이번 표에서 뺐다" % n_rev_drop)
    if missing:
        print("경고: 핵심 논문 %d편이 표에 없다 — %s → 검색식 · 소스를 다시 본다" % (len(missing), " · ".join(missing)))
    print("다음: topic.md 이력의 %s 차별점을 채우고 check" % ds)


def check_topic(cfg, topic):
    p = need_topic(cfg, topic)
    lines = read_md(p)
    errs, warns = [], []
    for s in SECTIONS:
        if section_range(lines, s)[0] is None:
            errs.append("[%s] topic.md 에 '## %s' 가 없다" % (topic, s))
    if errs:
        return errs, warns, 0
    a, b = section_range(lines, "주제")
    kv0 = kv_in(lines, a, b)
    if kv0.get("질문", "") in EMPTY:
        errs.append("[%s] 주제 '질문' 이 비었다 (%s)" % (topic, p))
    if kv0.get("리뷰", "") not in REVIEW_OPTS:
        errs.append("[%s] 주제 '리뷰' 는 %s 중 하나 — '%s' (%s)" % (topic, " · ".join(REVIEW_OPTS), kv0.get("리뷰", ""), p))
    a, b = section_range(lines, "3축")
    kv = kv_in(lines, a, b)
    for k in ("질문", "대상", "방법", "출처"):
        if kv.get(k, "") in EMPTY:
            errs.append("[%s] 3축 '%s' 가 비었다 (%s)" % (topic, k, p))
    cores = core_papers(lines)
    for c in cores:
        if c["n"] < 4:
            errs.append("[%s/핵심 논문] '%s' — 칸은 %s (%s:%d)" % (topic, c["논문"], " · ".join(CORE_COLS), p, c["line"] + 1))
        elif core_kind(c["출처"]) is None:
            errs.append("[%s/핵심 논문] '%s' 출처 '%s' 는 '사용자' · '리뷰: <리뷰 논문>' · '첫 검색 승인 — 회귀용' 중 하나 (%s:%d)"
                        % (topic, c["논문"], c["출처"], p, c["line"] + 1))
        if not norm_ids(c["ID"]):
            errs.append("[%s/핵심 논문] '%s' ID 가 비었다 (%s:%d)" % (topic, c["논문"], p, c["line"] + 1))
    if not any(core_kind(c["출처"]) == "독립" for c in cores):
        warns.append("[%s] 사각지대 검사 없음 — 사용자 · 리뷰 출처 핵심 논문이 하나도 없다. 핵심 논문 O 는 놓친 것이 없다는 뜻이 아니다" % topic)
    # 검색 기록 — 소스 줄마다 결과 숫자 or 실패 이유
    for d, src, i in search_logs(lines):
        for s, (cells, j) in src.items():
            res, fail = cells[1], cells[4] if len(cells) > 4 else ""
            if res in EMPTY and fail in EMPTY:
                errs.append("[%s/검색 기록 %s] '%s' — 결과 숫자 또는 실패 이유를 적는다 (%s:%d)" % (topic, d, s, p, j + 1))
            elif res not in EMPTY and not res.isdigit():
                errs.append("[%s/검색 기록 %s] '%s' 결과 '%s' 는 숫자 (%s:%d)" % (topic, d, s, res, p, j + 1))
    d, cp = latest_csv(cfg, topic)
    nrows = 0
    if cp:
        cols, rows = read_csv(cp)
        nrows = len(rows)
        miss = [c for c in COLUMNS if c not in cols]
        if miss:
            errs.append("[%s] %s 에 열이 없다: %s" % (topic, os.path.basename(cp), " · ".join(miss)))
        errs += row_errors(rows, os.path.basename(cp), reviews=topic_reviews(lines))
        # 이력 — 최신 표 줄의 숫자 · 차별점 · 판정
        a, b = section_range(lines, "이력")
        hist = {cells[0]: (cells, i) for i, cells in table_rows(lines, a, b)}
        if d not in hist:
            errs.append("[%s] 이력에 %s 줄이 없다 — litsearch.py save 로 만든다" % (topic, d))
        else:
            cells, i = hist[d]
            cells = (cells + [""] * 5)[:5]
            want = " · ".join(str(c) for c in grade_counts(rows))
            if cells[2].replace(" ", "") != want.replace(" ", ""):
                errs.append("[%s/이력 %s] 개수 '%s' 와 표의 '%s' 가 다르다 (%s:%d)" % (topic, d, cells[2], want, p, i + 1))
            if cells[3] in EMPTY:
                errs.append("[%s/이력 %s] '차별점' 이 비었다 — 새것이 없으면 '변화 없음' (%s:%d)" % (topic, d, p, i + 1))
            if cells[4] not in VERDICTS:
                errs.append("[%s/이력 %s] 판정 '%s' 는 %s 중 하나 (%s:%d)" % (topic, d, cells[4], " · ".join(VERDICTS), p, i + 1))
        ids_all = set()
        for r in rows:
            ids_all |= norm_ids(r.get("ID", ""))
        for c in cores:
            if norm_ids(c["ID"]) and not (norm_ids(c["ID"]) & ids_all):
                warns.append("[%s] 핵심 논문 '%s' 가 최신 표에 없다 → 검색식 · 소스를 다시 본다" % (topic, c["논문"]))
    return errs, warns, nrows


def cmd_check(cfg, topic):
    topics = [topic] if topic else all_topics(cfg)
    if not topics:
        print("주제 없음: %s" % lit_dir(cfg)); return
    errs, warns, n = [], [], 0
    for t in topics:
        e, w, k = check_topic(cfg, t)
        errs += e; warns += w; n += k
    if warns:
        print("\n".join("경고: " + w for w in warns))
    if errs:
        print("\n".join(errs)); raise SystemExit(1)
    print("통과 — 주제 %d개 · 표 %d줄" % (len(topics), n))


def parse_date(s):
    if not s:
        return dt.date.today()
    try:
        return dt.date.fromisoformat(s)
    except ValueError:
        raise FormatError("날짜를 못 읽었다: '%s' — YYYY-MM-DD" % s)


def main(argv):
    if not argv or argv[0] in ("-h", "--help"):
        print(__doc__); return
    cmd, rest = argv[0], argv[1:]
    cfg = load_config()
    ap = argparse.ArgumentParser(prog="litsearch.py " + cmd)
    if cmd == "topics":
        cmd_topics(cfg)
    elif cmd == "new":
        ap.add_argument("topic"); ap.add_argument("--question", default=""); ap.add_argument("--date")
        ap.add_argument("--reviews", action="store_true")
        a = ap.parse_args(rest); cmd_new(cfg, a.topic, a.question, parse_date(a.date), a.reviews)
    elif cmd == "last":
        ap.add_argument("topic"); ap.add_argument("date", nargs="?")
        a = ap.parse_args(rest); cmd_last(cfg, a.topic, parse_date(a.date))
    elif cmd == "init":
        ap.add_argument("topic"); ap.add_argument("--date")
        a = ap.parse_args(rest); cmd_init(cfg, a.topic, parse_date(a.date))
    elif cmd == "seen":
        ap.add_argument("topic"); ap.add_argument("ids", nargs="+")
        a = ap.parse_args(rest); cmd_seen(cfg, a.topic, a.ids)
    elif cmd == "save":
        ap.add_argument("topic"); ap.add_argument("new_csv", nargs="?"); ap.add_argument("--date")
        a = ap.parse_args(rest); cmd_save(cfg, a.topic, a.new_csv, parse_date(a.date))
    elif cmd == "check":
        cmd_check(cfg, rest[0] if rest else None)
    else:
        raise FormatError("모르는 명령: '%s' — topics · new · last · init · seen · save · check" % cmd)


if __name__ == "__main__":
    try:
        main(sys.argv[1:])
    except FormatError as e:
        print(e); sys.exit(1)
