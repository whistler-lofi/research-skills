#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""daily-research-wrapup — 주간 연구 기록(md) 관리 + pptx 빌드.

md 가 원본이고 pptx 는 생성물이다. pptx 를 직접 고치지 않는다 — md 를 고치고 다시 빌드한다.
형식 규정은 같은 폴더 상위의 SKILL.md 와 references/format.md 를 따른다. 필드가 빠지면 어느 날 어느 필드인지 찍고 멈춘다.

사용법
  python rwrap.py path     [DATE]     그 날짜가 속한 주의 md 경로를 찍는다 (기본: 오늘)
  python rwrap.py init     [DATE]     없으면 템플릿으로 만들고 경로를 찍는다
  python rwrap.py check    [TARGET]   파싱·검증만 한다 (pptx 를 만들지 않는다)
  python rwrap.py build    [TARGET]   md -> pptx
  python rwrap.py from-raw [TARGET]   daily-raw 가 쓴 <주ID>_raw.md -> wrapup draft 를 stdout 으로

DATE    = YYYY-MM-DD
TARGET  = md 파일 경로 | 주 ID(2026-11-30_2026-12-06_1W) | YYYY-MM-DD | 생략 시 오늘

설정: 현재 폴더부터 위로 올라가며 찾은 .research-skills.yml 을 모두 읽는다. 가까운 파일이 이긴다.
루트: 위로 올라가며 처음 만나는 .claude/ 또는 .research-skills.yml 이 있는 폴더 → daily/ 위치
의존성: PyYAML — 설정 파일이 있을 때, python-pptx · Pillow — build 에만
"""
import sys, os, re, math, datetime as dt

# ---------------------------------------------------------------- 설정

DEFAULTS = {
    "log_dir": "daily",        # 프로젝트 루트 기준 기록 폴더
    "source_root": "",         # '출처' 필드에 적는 산출물 루트 — 안내용, 검증에는 쓰지 않는다
    "font": "맑은 고딕",
    "accent": "2E7DB8",
    "slide_w_in": "13.333",
    "slide_h_in": "7.5",
    "backlog_file": "daily/backlog.md",   # backlog.md 목록 — daily-research-start · wrapup 이 같이 쓴다
    "project_file": "PROJECT.md",         # 프로젝트 설명 파일 — daily-research-start 가 기록이 없을 때 읽는다
    "ticktick_project": "",              # 미해결 항목을 알림용으로 넣을 TickTick 프로젝트 이름. 빈값 = 안 씀
    "raw_file_suffix": "_raw",            # daily-raw 가 쓰는 원문 파일의 접미사 (주간 md 와 같은 폴더)
}
DEFAULT_CATEGORIES = ["analysis", "literature", "planning", "other"]   # 세부종류 목록 없음 = 자유 입력
CONFIG_NAME = ".research-skills.yml"


def parse_categories(spec, where):
    """설정의 categories → 종류 이름 목록, {종류 소문자: 세부종류 목록}, {이름: 설명}.

    categories:
      analysis:
        description: 내 데이터를 직접 돌려서 답했다
        subcategories:
          QC: 세포 · 유전자 필터링
          RNA: RNA 데이터만 사용
      literature: 남이 쓴 자료를 읽고 답했다     ← 설명만 있어도 된다
      other:                                    ← 이름만 있어도 된다

    목록 형태 `categories: [analysis, literature]` 도 받는다.
    """
    def bad(msg):
        sys.exit("%s — categories %s" % (where, msg))
    names, subs, desc = [], {}, {}
    if isinstance(spec, list):
        names = [str(x) for x in spec]
    elif isinstance(spec, dict):
        for name, body in spec.items():
            name = str(name); names.append(name)
            if body is None:
                continue
            if isinstance(body, str):
                desc[name] = body; continue
            if not isinstance(body, dict):
                bad("'%s' 는 설명 문자열이나 description · subcategories 를 가진 항목이어야 한다" % name)
            if body.get("description"):
                desc[name] = str(body["description"])
            sc = body.get("subcategories")
            if sc is None:
                continue
            if isinstance(sc, dict):
                subs[name.lower()] = [str(k) for k in sc]
                for k, v in sc.items():
                    if v:
                        desc["%s/%s" % (name, k)] = str(v)
            elif isinstance(sc, list):
                subs[name.lower()] = [str(k) for k in sc]
            else:
                bad("'%s' 의 subcategories 는 '이름: 설명' 목록이어야 한다" % name)
    else:
        bad("는 종류 이름 목록이어야 한다")
    if not names:
        bad("가 비었다")
    return names, subs, desc


def load_config(start=None):
    """설정 · 프로젝트 루트를 정한다.

    설정: 현재 폴더부터 위로 올라가며 찾은 .research-skills.yml 을 모두 읽는다.
          같은 키는 가까운 파일이 이긴다 → 공통 설정은 상위 폴더 하나, 프로젝트별 차이만 프로젝트 안에.
    루트: 위로 올라가며 처음 만나는 '.claude/' 또는 '.research-skills.yml' 이 있는 폴더.
          install.sh 가 프로젝트마다 .claude/ 를 만들므로 daily/ 는 프로젝트별로 쌓인다.
    """
    cfg = dict(DEFAULTS)
    cfg["categories"], cfg["subcategories"], cfg["descriptions"] = list(DEFAULT_CATEGORIES), {}, {}
    here = os.path.abspath(start or os.getcwd())
    found, root, d = [], None, here
    while True:
        if root is None and (os.path.isdir(os.path.join(d, ".claude"))
                             or os.path.exists(os.path.join(d, CONFIG_NAME))):
            root = d
        p = os.path.join(d, CONFIG_NAME)
        if os.path.exists(p):
            found.append(p)
        parent = os.path.dirname(d)
        if parent == d:
            break
        d = parent
    cfg["_root"] = root or here
    cfg["_config_paths"] = list(reversed(found))        # 먼 것 → 가까운 것 순서로 덮어쓴다
    if not found:
        return cfg
    try:
        import yaml
    except ImportError:
        sys.exit("%s 를 읽으려면 PyYAML 이 필요하다 — pip install pyyaml" % found[0])
    for p in cfg["_config_paths"]:
        try:
            data = yaml.safe_load(open(p, encoding="utf-8")) or {}
        except yaml.YAMLError as e:
            sys.exit("%s 를 YAML 로 읽지 못했다:\n%s" % (p, e))
        if not isinstance(data, dict):
            sys.exit("%s — 맨 위는 '키: 값' 목록이어야 한다" % p)
        for k in DEFAULTS:
            if data.get(k) is not None:
                cfg[k] = str(data[k])
        if data.get("categories") is not None:
            cfg["categories"], cfg["subcategories"], cfg["descriptions"] = \
                parse_categories(data["categories"], p)
    return cfg


def log_root(cfg):
    return os.path.join(cfg["_root"], cfg["log_dir"])


# ---------------------------------------------------------------- 주 계산

def week_bounds(date):
    """월~일 주의 (월요일, 일요일)."""
    mon = date - dt.timedelta(days=date.weekday())
    return mon, mon + dt.timedelta(days=6)


def week_id(date):
    """2026-11-30_2026-12-06_1W — 뒤 숫자는 '끝나는 달 기준 몇째 주'."""
    mon, sun = week_bounds(date)
    n = math.ceil(sun.day / 7)
    return "%s_%s_%dW" % (mon, sun, n), sun.strftime("%Y-%m")


def week_md_path(cfg, date):
    wid, month = week_id(date)
    return os.path.join(log_root(cfg), month, wid + ".md")


def week_raw_path(cfg, date):
    """daily-raw 가 쓰는 주간 원문 파일 — 주간 md 와 같은 폴더, 접미사만 다름."""
    suf = cfg.get("raw_file_suffix") or DEFAULTS["raw_file_suffix"]
    wid, month = week_id(date)
    return os.path.join(log_root(cfg), month, wid + suf + ".md")


def assets_dir(cfg, date):
    _, month = week_id(date)
    return os.path.join(log_root(cfg), month, "assets", str(date))


WEEK_ID_RE = re.compile(r"^(\d{4}-\d{2}-\d{2})_(\d{4}-\d{2}-\d{2})_(\d+)W$")


def resolve_target(cfg, target):
    """TARGET -> md 파일 경로."""
    if not target:
        return week_md_path(cfg, dt.date.today())
    if target.endswith(".md"):
        return os.path.abspath(target)
    m = WEEK_ID_RE.match(target)
    if m:
        end = dt.date.fromisoformat(m.group(2))
        return os.path.join(log_root(cfg), end.strftime("%Y-%m"), target + ".md")
    try:
        return week_md_path(cfg, dt.date.fromisoformat(target))
    except ValueError:
        sys.exit("TARGET 을 못 읽었다: %r — md 경로 / 주 ID / YYYY-MM-DD 중 하나여야 한다" % target)


# ---------------------------------------------------------------- 파싱
#
#   ## YYYY-MM-DD            하루
#   ### 질문 1: ...          하루에 1개 이상
#   - 종류 / 세부종류 / 한 일 / 요약 / 도구/환경 / 스크립트 경로
#   #### 시도 1: ...         질문마다 0개 이상
#   - 결론 / 해석 / 다음 할 일 / 출처 / 그림 / 표

Q_FIELDS = ["종류", "한 일", "요약"]                      # 필수
Q_OPTIONAL = ["세부종류", "도구/환경", "스크립트 경로"]
TRY_FIELDS = ["결론", "해석", "다음 할 일", "출처"]          # 필수
TRY_OPTIONAL = ["그림", "표"]
ALIASES = {"도구/가상환경": "도구/환경", "도구": "도구/환경", "환경": "도구/환경",
           "script path": "스크립트 경로", "script": "스크립트 경로", "스크립트": "스크립트 경로",
           "다음 수": "다음 할 일",
           "type": "종류", "유형": "종류", "카테고리": "종류", "category": "종류",
           "table": "표", "csv": "표",
           "subtype": "세부종류", "세부 종류": "세부종류", "subtypes": "세부종류",
           "subcategory": "세부종류", "subcategories": "세부종류"}
ALL_KEYS = set(Q_FIELDS + Q_OPTIONAL + TRY_FIELDS + TRY_OPTIONAL)


def categories(cfg):
    return cfg.get("categories") or list(DEFAULT_CATEGORIES)

RE_DAY = re.compile(r"^##\s+(\d{4}-\d{2}-\d{2})\s*$")
PLAN_FIELDS = ["오늘 질문", "완료 조건", "첫 행동"]          # 계획 블록 필수 — daily-research-start 가 쓴다
PLAN_OPTIONAL = ["오늘 안 할 것", "이어받은 것"]
PLAN_KEYS = set(PLAN_FIELDS + PLAN_OPTIONAL)
RE_PLAN = re.compile(r"^###\s*계획\s*[:：]?\s*$")
WRAP_FIELDS = ["계획 대비"]                                 # 마무리 블록 필수 — wrapup 이 저녁에 쓴다
WRAP_KEYS = set(WRAP_FIELDS)
RE_WRAP = re.compile(r"^###\s*마무리\s*[:：]?\s*$")
RE_Q = re.compile(r"^###\s*질문\s*\d*\s*[:：]\s*(.+?)\s*$")
RE_TRY = re.compile(r"^####\s*시도\s*\d*\s*[:：]\s*(.+?)\s*$")
RE_KV = re.compile(r"^-\s*([^:：]+?)\s*[:：]\s*(.*)$")


def norm_key(k):
    k = re.sub(r"\s*/\s*", "/", k.strip())
    return ALIASES.get(k, ALIASES.get(k.lower(), k if k in ALL_KEYS else k.lower()))


def split_multi(v):
    return [x.strip() for x in str(v).split(",") if x.strip()]


def parse(path, cats=None, subcats=None):
    if not os.path.exists(path):
        sys.exit("없음: %s   — 먼저 `rwrap.py init` 로 만든다" % path)
    days, day, q, cur, last = [], None, None, None, None
    for no, ln in enumerate(open(path, encoding="utf-8"), 1):
        m = RE_DAY.match(ln)
        if m:
            day = {"date": m.group(1), "질문": [], "계획": None, "마무리": None, "_line": no}
            days.append(day); q, cur, last = None, None, None
            continue
        m = RE_PLAN.match(ln)
        if m:
            if day is None:
                sys.exit("%s:%d  '### 계획' 이 '## YYYY-MM-DD' 보다 먼저 나왔다" % (path, no))
            plan = {"_line": no, "_keys": PLAN_KEYS}
            day["계획"] = plan; q, cur, last = None, plan, None
            continue
        m = RE_WRAP.match(ln)
        if m:
            if day is None:
                sys.exit("%s:%d  '### 마무리' 가 '## YYYY-MM-DD' 보다 먼저 나왔다" % (path, no))
            wrap = {"_line": no, "_keys": WRAP_KEYS}
            day["마무리"] = wrap; q, cur, last = None, wrap, None
            continue
        m = RE_Q.match(ln)
        if m:
            if day is None:
                sys.exit("%s:%d  '### 질문:' 가 '## YYYY-MM-DD' 보다 먼저 나왔다" % (path, no))
            q = {"질문": m.group(1), "시도": [], "_line": no}
            day["질문"].append(q); cur, last = q, None
            continue
        m = RE_TRY.match(ln)
        if m:
            if q is None:
                sys.exit("%s:%d  '#### 시도:' 가 '### 질문:' 보다 먼저 나왔다" % (path, no))
            t = {"name": m.group(1), "_line": no}
            q["시도"].append(t); cur, last = t, None
            continue
        m = RE_KV.match(ln)
        if m and cur is not None and cur.get("_keys"):
            k = m.group(1).strip()
            if k in cur["_keys"]:
                cur[k] = m.group(2).strip(); last = k
                continue
        if m and cur is not None and not cur.get("_keys"):
            k = norm_key(m.group(1))
            if k in ALL_KEYS:
                cur[k] = m.group(2).strip(); last = k
                continue
        if cur is not None and last and ln.strip() and not ln.startswith(("#", "<!--")):
            cur[last] += " " + ln.strip()           # 이어지는 줄

    errs = []
    for d in days:
        pl = d["계획"]
        if pl is not None:
            for f in PLAN_FIELDS:
                if not pl.get(f):
                    errs.append("[%s/계획] 필드 '%s' 가 비었다 (%s:%d)" % (d["date"], f, path, pl["_line"]))
        wr = d["마무리"]
        if wr is not None:
            for f in WRAP_FIELDS:
                if not wr.get(f):
                    errs.append("[%s/마무리] 필드 '%s' 가 비었다 (%s:%d)" % (d["date"], f, path, wr["_line"]))
        if not d["질문"] and pl is None:
            errs.append("[%s] 질문도 계획도 없다 (%s:%d)" % (d["date"], path, d["_line"]))
        for j, q in enumerate(d["질문"], 1):
            for f in Q_FIELDS:
                if not q.get(f):
                    errs.append("[%s/질문 %d] 필드 '%s' 가 비었다 (%s:%d)" % (d["date"], j, f, path, q["_line"]))
            # 종류 쌍 추출. 두 포맷 지원:
            #   구: `- 종류: analysis` + `- 세부종류: Clustering, RNA`
            #   신: `- 종류:` 뒤 들여쓴 `- X / Y` 불릿 1~2개 (축 A 필수 + 선택적 축 B=paper)
            raw_k = str(q.get("종류", "")).strip()
            pairs = []   # [(종류, 세부종류), ...]
            if raw_k.startswith("-") or re.search(r"\s-\s", raw_k):
                for it in [x.strip() for x in re.split(r"\s*-\s+", raw_k) if x.strip()]:
                    if "/" in it:
                        kk, ss = [x.strip() for x in it.split("/", 1)]
                    else:
                        kk, ss = it.strip(), ""
                    pairs.append((kk, ss))
            elif raw_k:
                pairs.append((raw_k, str(q.get("세부종류", "")).strip()))

            # 카테고리 · 세부종류 검증. 결과물은 표기 표준화된 pairs
            fixed_pairs = []
            for kk, ss in pairs:
                if cats:
                    hit = [c for c in cats if c.lower() == kk.lower()]
                    if hit:
                        kk = hit[0]
                    else:
                        errs.append("[%s/질문 %d] 종류 '%s' 는 목록에 없다 — %s 중에서 (%s:%d)"
                                    % (d["date"], j, kk, " · ".join(cats), path, q["_line"]))
                        continue
                sub_items = split_multi(ss)
                allowed = (subcats or {}).get(kk.lower())
                if allowed and sub_items:
                    fixed = []
                    for v in sub_items:
                        hit = [a for a in allowed if a.lower() == v.lower()]
                        if hit:
                            fixed.append(hit[0])
                        else:
                            errs.append("[%s/질문 %d] 세부종류 '%s' 는 %s 목록에 없다 — %s 중에서 (%s:%d)"
                                        % (d["date"], j, v, kk, " · ".join(allowed), path, q["_line"]))
                    sub_items = fixed
                fixed_pairs.append((kk, ", ".join(sub_items)))

            # 축 A 1개 필수, 축 B(paper) 는 0 또는 1개
            a_pairs = [p for p in fixed_pairs if p[0].lower() != "paper"]
            b_pairs = [p for p in fixed_pairs if p[0].lower() == "paper"]
            if not a_pairs and fixed_pairs:
                errs.append("[%s/질문 %d] 축 A 종류 (analysis/literature/planning/other) 가 하나는 있어야 한다 (%s:%d)"
                            % (d["date"], j, path, q["_line"]))
            if len(b_pairs) > 1:
                errs.append("[%s/질문 %d] 'paper' 는 한 번만 달 수 있다 (%s:%d)"
                            % (d["date"], j, path, q["_line"]))

            q["쌍"] = a_pairs + b_pairs[:1]
            if a_pairs:
                q["종류"] = a_pairs[0][0]
                q["세부종류"] = a_pairs[0][1]
                q["_sub"] = split_multi(a_pairs[0][1])
            else:
                q["_sub"] = []
            q["_paper"] = b_pairs[0] if b_pairs else None
            for i, t in enumerate(q["시도"], 1):
                for f in TRY_FIELDS:
                    if not t.get(f):
                        errs.append("[%s/질문 %d/시도 %d] 필드 '%s' 가 비었다 (%s:%d)"
                                    % (d["date"], j, i, f, path, t["_line"]))
    if errs:
        sys.exit("\n".join(errs) + "\n— SKILL.md 의 Output format 과 references/format.md 를 지킬 것")
    return days


def counts(days):
    qs = [q for d in days for q in d["질문"]]
    return len(days), len(qs), sum(len(q["시도"]) for q in qs)


# ---------------------------------------------------------------- 빌드

def build(path, cfg):
    from pptx import Presentation
    from pptx.util import Inches, Pt, Emu
    from pptx.dml.color import RGBColor
    from pptx.enum.text import PP_ALIGN
    from pptx.enum.shapes import MSO_CONNECTOR
    from PIL import Image

    days = parse(path, categories(cfg), cfg.get("subcategories"))
    if not days:
        sys.exit("%s 에 '## YYYY-MM-DD' 블록이 없다" % path)

    HERE = os.path.dirname(os.path.abspath(path))
    FONT = cfg["font"]
    INK, GREY = RGBColor(0x22, 0x22, 0x22), RGBColor(0x88, 0x88, 0x88)
    ACCENT = RGBColor.from_string(cfg["accent"].replace("#", ""))
    KIND = RGBColor(0xA6, 0x38, 0x2B)       # 종류: 적갈색 bold
    SUBKIND = RGBColor(0xB8, 0x8A, 0x84)    # 세부종류: 채도 낮은 붉은색
    X_KIND, X_SUB, X_SUM = 1.05, 2.3, 4.4   # 색인 열 위치: 날짜 | 종류 | 세부종류 | 요약
    W, H = float(cfg["slide_w_in"]), float(cfg["slide_h_in"])
    MARGIN, BOTTOM = 0.6, H - 0.65
    BUMP = 2                      # 모든 글자 크기에 더하는 값, pt

    def tb(slide, x, y, w, h, text, size, bold=False, color=INK, align=PP_ALIGN.LEFT, space=4):
        box = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
        tf = box.text_frame; tf.word_wrap = True
        for i, line in enumerate(str(text).split("\n")):
            p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
            p.alignment = align; p.space_after = Pt(space)
            r = p.add_run(); r.text = line
            r.font.name = FONT; r.font.size = Pt(size + BUMP); r.font.bold = bold
            r.font.color.rgb = color
        return box

    def est_lines(text, width_in, size):
        """한글 한 글자 폭을 글자크기와 같게 보고 줄 수를 어림한다. 영문은 과대추정 = 안전."""
        per = max(8, int(width_in * 72 / (size + BUMP)))
        return sum(max(1, math.ceil(len(s) / per)) for s in str(text).split("\n"))

    def block_h(text, w, size):
        return 0.23 + est_lines(text, w - 0.1, size) * (size + BUMP) * 1.45 / 72 + 0.22

    def label_block(slide, x, y, w, label, body, size, bold=False, color=INK):
        tb(slide, x, y, w, 0.22, label, 8.5, color=GREY, space=0)
        tb(slide, x, y + 0.23, w, 0.1, body, size, bold=bold, color=color, space=2)
        return y + block_h(body, w, size)

    def fit_size(blocks, w, avail, start=11):
        for size in (14, 13, 12, 11, 10.5, 10, 9.5, 9, 8.5, 8, 7.5, 7):
            if size > start:
                continue
            if sum(block_h(b[1], w, size) for b in blocks) <= avail:
                return size
        return 7

    def put_image(slide, val, x, y, max_w, max_h):
        if not val or val.strip() == "없음":
            tb(slide, x, y, max_w, 0.3, "그림 없음", 10, color=GREY); return
        p = val if os.path.isabs(val) else os.path.join(HERE, val)
        if not os.path.exists(p):
            tb(slide, x, y, max_w, 0.3, "그림 파일을 못 찾았다: %s" % val, 10, color=GREY); return
        iw, ih = Image.open(p).size
        sc = min(max_w / iw, max_h / ih)
        slide.shapes.add_picture(p, Inches(x + (max_w - iw * sc) / 2),
                                 Inches(y + (max_h - ih * sc) / 2),
                                 width=Inches(iw * sc), height=Inches(ih * sc))

    def rule(slide, y):
        """제목 아래 가로선. 검정 1pt, 슬라이드 좌우 0.35in 안쪽."""
        ln = slide.shapes.add_connector(MSO_CONNECTOR.STRAIGHT, Inches(0.35), Inches(y), Inches(W - 0.35), Inches(y))
        ln.line.color.rgb = RGBColor(0, 0, 0); ln.line.width = Pt(1)

    def footer(slide, text):
        tb(slide, MARGIN, H - 0.48, W - 2 * MARGIN, 0.3, text, 8, color=GREY)

    def blocks_at(slide, blocks, x, y, w, start=11):
        size = fit_size(blocks, w, BOTTOM - y, start)
        for lab, body, bold, col in blocks:
            y = label_block(slide, x, y, w, lab, body, size, bold=bold, color=col)

    TABLE_ROWS = 12                  # 표 한 장에 넣는 최대 행 수, 넘으면 다음 장으로

    def read_table(val):
        """csv · tsv → 행 목록. 못 읽으면 사람이 읽을 메시지를 돌려준다."""
        import csv
        p = val if os.path.isabs(val) else os.path.join(HERE, val)
        if not os.path.exists(p):
            return "표 파일을 못 찾았다: %s" % val
        delim = "\t" if p.lower().endswith((".tsv", ".txt")) else ","
        with open(p, encoding="utf-8-sig", newline="") as f:
            rows = [r for r in csv.reader(f, delimiter=delim) if any(c.strip() for c in r)]
        if not rows:
            return "표 파일이 비었다: %s" % val
        n = max(len(r) for r in rows)
        return [r + [""] * (n - len(r)) for r in rows]

    def put_table(slide, header, body, x, y, w, max_h):
        ncol = len(header)
        size = 12 if ncol <= 6 else 10 if ncol <= 9 else 8
        row_h = (size + BUMP) * 1.9 / 72
        h = min(max_h, row_h * (len(body) + 1))
        shp = slide.shapes.add_table(len(body) + 1, ncol, Inches(x), Inches(y), Inches(w), Inches(h))
        tbl = shp.table
        # 열 너비: 각 열의 가장 긴 글자 수에 비례, 너무 좁거나 넓지 않게
        lens = [max(3, min(30, max(len(str(r[c])) for r in [header] + body))) for c in range(ncol)]
        for c in range(ncol):
            tbl.columns[c].width = Inches(w * lens[c] / sum(lens))
        for r in range(len(body) + 1):
            tbl.rows[r].height = Inches(row_h)
            for c in range(ncol):
                cell = tbl.cell(r, c)
                cell.text = str((header if r == 0 else body[r - 1])[c])
                cell.margin_top = cell.margin_bottom = Inches(0.03)
                cell.fill.solid()
                cell.fill.fore_color.rgb = RGBColor(0xE8, 0xEE, 0xF4) if r == 0 else RGBColor(0xFF, 0xFF, 0xFF)
                for para in cell.text_frame.paragraphs:
                    for run in para.runs:
                        run.font.name = FONT; run.font.size = Pt(size + BUMP)
                        run.font.bold = (r == 0); run.font.color.rgb = INK

    prs = Presentation()
    prs.slide_width = Emu(int(W * 914400)); prs.slide_height = Emu(int(H * 914400))
    blank = prs.slide_layouts[6]
    wid = os.path.splitext(os.path.basename(path))[0]

    def trial_slide(head, qtitle, ttitle):
        """시도 장의 공통 머리: 오른쪽 위 표시 · 질문 작게 · 시도 제목 · 가로선. 본문 시작 y 를 돌려준다."""
        s = prs.slides.add_slide(blank)
        tb(s, W - 4.0, 0.30, 3.4, 0.3, head, 10, color=GREY, align=PP_ALIGN.RIGHT)
        tb(s, MARGIN, 0.33, W - 4.6, 0.25, qtitle, 9, color=GREY)
        tsize = 18 if est_lines(ttitle, W - 4.2, 18) <= 2 else 15
        tb(s, MARGIN, 0.60, W - 4.2, 0.6, ttitle, tsize, bold=True)
        top = 0.62 + est_lines(ttitle, W - 4.2, tsize) * (tsize + BUMP) * 1.35 / 72 + 0.3
        rule(s, top - 0.12)
        return s, top
    n_day, n_q, n_try = counts(days)

    # --- 색인: 질문마다 '요약' 1줄 ---
    s = prs.slides.add_slide(blank)
    tb(s, MARGIN, 0.45, W - 2 * MARGIN, 0.6, wid, 22, bold=True)
    kinds = [q["종류"] for d in days for q in d["질문"]]
    by_kind = " · ".join("%s %d" % (c, kinds.count(c)) for c in categories(cfg) if c in kinds)
    tb(s, MARGIN, 1.05, W - 2 * MARGIN, 0.3,
       "%d일 · 질문 %d개 · 시도 %d개   |   %s" % (n_day, n_q, n_try, by_kind), 10, color=GREY)
    rule(s, 1.45)
    y, full = 1.65, False
    for d in days:
        if not d["질문"] and d["계획"]:              # 계획만 있고 아직 정리 전인 날
            if y + 0.42 > BOTTOM:
                tb(s, MARGIN, y, W - 2 * MARGIN, 0.3, "… 이어짐", 9, color=GREY); break
            tb(s, MARGIN, y, X_KIND, 0.3, d["date"][5:], 10.5, color=ACCENT, bold=True)
            tb(s, MARGIN + X_KIND, y, X_SUB - X_KIND, 0.3, "계획", 10.5, color=GREY, bold=True)
            tb(s, MARGIN + X_SUM, y, W - 2 * MARGIN - X_SUM, 0.3, d["계획"]["오늘 질문"], 10.5, color=GREY)
            y += 0.42
            continue
        for j, q in enumerate(d["질문"]):
            sub = ", ".join(q["_sub"])
            hh = max(0.42, block_h(q["요약"], W - 2 * MARGIN - X_SUM, 10.5) - 0.2,
                     block_h(sub, X_SUM - X_SUB - 0.1, 10.5) - 0.2 if sub else 0)
            if y + hh > BOTTOM:
                tb(s, MARGIN, y, W - 2 * MARGIN, 0.3, "… 이어짐", 9, color=GREY); full = True; break
            if j == 0:
                tb(s, MARGIN, y, X_KIND, 0.3, d["date"][5:], 10.5, color=ACCENT, bold=True)
            tb(s, MARGIN + X_KIND, y, X_SUB - X_KIND, 0.3, q["종류"], 10.5, color=KIND, bold=True)
            if sub:
                tb(s, MARGIN + X_SUB, y, X_SUM - X_SUB - 0.1, 0.3, sub, 10.5, color=SUBKIND, bold=True)
            tb(s, MARGIN + X_SUM, y, W - 2 * MARGIN - X_SUM, 0.3, q["요약"], 10.5)
            y += hh
        if full:
            break

    for d in days:
      for j, q in enumerate(d["질문"], 1):
        qtag = "질문%d" % j
        qtitle = "%s : %s" % (qtag, q["질문"])

        # --- 질문 1장: 질문 · 종류 | 세부종류 · 한 일 · 요약 · 도구/환경 · 스크립트 경로 ---
        s = prs.slides.add_slide(blank)
        tb(s, W - 3.6, 0.30, 3.0, 0.3, "%s · %s · %s" % (d["date"], qtag, q["종류"]), 10, color=GREY, align=PP_ALIGN.RIGHT)
        tsize = 18 if est_lines(qtitle, W - 3.3, 18) <= 2 else 15
        tb(s, MARGIN, 0.40, W - 3.3, 0.7, qtitle, tsize, bold=True)
        top = 0.40 + est_lines(qtitle, W - 3.3, tsize) * (tsize + BUMP) * 1.35 / 72 + 0.3
        rule(s, top - 0.12)
        # 종류 | 세부종류 를 한 줄에 — 축 A, 그 다음 (있으면) paper
        label_block(s, MARGIN, top, 2.4, "종류", q["종류"], 13, bold=True, color=KIND)
        if q.get("세부종류"):
            label_block(s, MARGIN + 2.8, top, W - 2 * MARGIN - 2.8, "세부종류", q["세부종류"], 13, bold=True, color=SUBKIND)
        top += block_h(q["종류"], 2.4, 13)
        if q.get("_paper"):
            pk, ps = q["_paper"]
            label_block(s, MARGIN, top, 2.4, "paper", pk, 13, bold=True, color=KIND)
            if ps:
                label_block(s, MARGIN + 2.8, top, W - 2 * MARGIN - 2.8, "section", ps, 13, bold=True, color=SUBKIND)
            top += block_h(pk, 2.4, 13)
        blocks = [("한 일", q["한 일"], False, INK), ("요약", q["요약"], True, ACCENT)]
        for k in Q_OPTIONAL:
            if k != "세부종류" and q.get(k):
                blocks.append((k, q[k], False, INK))
        if q["시도"]:
            blocks.append(("시도", "\n".join("%d. %s" % (i, t["name"]) for i, t in enumerate(q["시도"], 1)), False, INK))
        blocks_at(s, blocks, MARGIN, top, W - 2 * MARGIN, start=13)

        # --- 시도: 표가 있으면 표 장 → 결론 장, 없으면 결론 장 1장 ---
        for i, t in enumerate(q["시도"], 1):
            ttitle = "시도%d : %s" % (i, t["name"])
            head = "%s · %s · 시도 %d/%d" % (d["date"], qtag, i, len(q["시도"]))
            src = "출처: %s" % t["출처"]
            has_tab = t.get("표", "").strip() not in ("", "없음")

            if has_tab:
                rows = read_table(t["표"])
                if isinstance(rows, str):              # 못 읽었으면 그 사실을 한 장에 남긴다
                    s, top = trial_slide(head, qtitle, ttitle)
                    tb(s, MARGIN, top, W - 2 * MARGIN, 0.3, rows, 11, color=GREY)
                    footer(s, src)
                else:
                    header, body = rows[0], rows[1:]
                    pages = [body[k:k + TABLE_ROWS] for k in range(0, len(body), TABLE_ROWS)] or [[]]
                    for pi, chunk in enumerate(pages, 1):
                        tag = "" if len(pages) == 1 else " · 표 %d/%d" % (pi, len(pages))
                        s, top = trial_slide(head + tag, qtitle, ttitle)
                        put_table(s, header, chunk, MARGIN, top, W - 2 * MARGIN, BOTTOM - top)
                        footer(s, "%s   |   표: %s" % (src, t["표"]))

            # 결론 · 해석 · 다음 할 일 — 표가 있었으면 다음 장에 이어서
            s, top = trial_slide(head + (" · 이어서" if has_tab else ""), qtitle, ttitle)
            blocks = [("결론", t["결론"], True, ACCENT), ("해석", t["해석"], False, INK),
                      ("다음 할 일", t["다음 할 일"], False, INK)]
            if t.get("그림", "").strip() not in ("", "없음"):
                put_image(s, t["그림"], MARGIN, top, 7.4, BOTTOM - top)
                blocks_at(s, blocks, MARGIN + 7.7, top, W - MARGIN - 7.7 - MARGIN)
            else:
                blocks_at(s, blocks, MARGIN, top, W - 2 * MARGIN, start=13)
            footer(s, src)

    out = os.path.splitext(path)[0] + ".pptx"
    prs.save(out)
    print("%s  — %d일 · 질문 %d개 · 시도 %d개 · 슬라이드 %d장" % (out, n_day, n_q, n_try, len(prs.slides._sldIdLst)))
    return out


# ---------------------------------------------------------------- init

TEMPLATE = """# {wid}

형식은 `SKILL.md` 의 Output format 과 `references/format.md`. 이 파일이 원본이고 pptx 는
`python rwrap.py build {wid}` 로 만든다 — pptx 를 직접 고치지 않는다.

<!-- 하루치 블록을 이 아래에 append 한다. 같은 날짜가 이미 있으면 그 블록을 고친다. -->
"""


def init(cfg, date):
    path = week_md_path(cfg, date)
    if os.path.exists(path):
        print(path); return path
    os.makedirs(os.path.dirname(path), exist_ok=True)
    wid, _ = week_id(date)
    open(path, "w", encoding="utf-8").write(TEMPLATE.format(wid=wid))
    os.makedirs(assets_dir(cfg, date), exist_ok=True)
    print(path)
    return path


# ---------------------------------------------------------------- raw.md → wrapup draft
#
# daily-raw 가 쓰는 원문 포맷 (H3 머리글로 필드 구분):
#
#   ## YYYY-MM-DD (요일)
#   ### 질문
#   <text>
#   ### 종류
#   - literature / Method
#   - paper / method
#   ### 답
#   <multi-line>
#   ### 현재 상태     (선택)
#   ### 다음 할 일    (선택)
#
# wrapup 포맷 (리스트 KV) 로 draft 를 뽑는다. 자동 매핑이 가능한 필드만 채우고,
# 사람(또는 Claude) 판단이 필요한 요약·시도 분해·해석 등은 <TODO> 로 둔다.

RE_RAW_DAY = re.compile(r"^##\s+(\d{4}-\d{2}-\d{2})(?:\s*\([^)]*\))?\s*$")
RE_RAW_H3 = re.compile(r"^###\s+(\S.*?)\s*$")
RAW_FIELDS = ("질문", "종류", "답", "현재 상태", "다음 할 일")


def parse_raw(path):
    """raw.md 를 [{date, blocks: [{질문, 종류, 답, 현재 상태, 다음 할 일}]}] 로 파싱.

    각 '### 질문' 이 새 블록 시작. 그 블록 안에서 뒤따르는 H3 머리글들이 필드가 된다.
    인식하지 못하는 H3 는 무시 (내용도 흘려 보냄).
    """
    if not os.path.exists(path):
        sys.exit("없음: %s   — daily-raw 가 쓴 원문 파일이 있어야 한다" % path)
    days = []
    cur_day = None
    cur_block = None
    cur_field = None
    for ln in open(path, encoding="utf-8"):
        if ln.startswith("<!--"):
            continue                     # 머리 주석 한 줄 무시 (여러 줄 주석은 지원 안 함)
        m = RE_RAW_DAY.match(ln)
        if m:
            cur_day = {"date": m.group(1), "blocks": []}
            days.append(cur_day)
            cur_block = None
            cur_field = None
            continue
        m = RE_RAW_H3.match(ln)
        if m:
            name = m.group(1).strip()
            if name == "질문":
                cur_block = {k: "" for k in RAW_FIELDS}
                if cur_day is None:
                    sys.exit("%s  '### 질문' 이 '## YYYY-MM-DD' 보다 먼저 나왔다" % path)
                cur_day["blocks"].append(cur_block)
                cur_field = "질문"
            elif cur_block is not None and name in cur_block:
                cur_field = name
            else:
                cur_field = None
            continue
        if cur_block is not None and cur_field is not None:
            cur_block[cur_field] += ln
    for d in days:
        for b in d["blocks"]:
            for k in b:
                b[k] = b[k].strip()
    return days


def parse_raw_kinds(text):
    """raw 의 '### 종류' 아래 리스트 → [(종류, 세부종류), ...].

    각 줄이 '- X / Y' 또는 '- X'. '/' 가 없으면 세부종류는 빈 문자열.
    """
    pairs = []
    for ln in text.splitlines():
        s = ln.strip()
        if s.startswith("-"):
            s = s[1:].strip()
        if not s:
            continue
        if "/" in s:
            k, v = [x.strip() for x in s.split("/", 1)]
        else:
            k, v = s, ""
        if k:
            pairs.append((k, v))
    return pairs


def draft_from_raw(days, raw_path):
    """raw 블록들 → wrapup 포맷 draft 문자열.

    자동 채움: 질문 · 종류 · 출처 · (있으면) 결론·다음 할 일.
    <TODO>: 한 일 · 요약 · 시도 이름 · 해석. raw 에서 기계적으로 뽑아낼 수 없는 것들.
    """
    out = []
    for d in days:
        if not d["blocks"]:
            continue
        out.append("## %s" % d["date"])
        out.append("")
        for j, b in enumerate(d["blocks"], 1):
            q_text = " ".join(b["질문"].split())     # 질문을 한 줄로 평탄화
            out.append("### 질문 %d: %s" % (j, q_text or "<TODO: 질문>"))
            pairs = parse_raw_kinds(b["종류"])
            if pairs:
                out.append("- 종류:")
                for kk, ss in pairs:
                    out.append("  - %s / %s" % (kk, ss) if ss else "  - %s" % kk)
            else:
                out.append("- 종류: <TODO>")
            # 답 → '한 일' 힌트. raw 답 첫 줄을 보여 주지만 wrapup 의 '한 일' 은 짧아야 한다
            ans_first = (b["답"].split("\n", 1)[0] if b["답"] else "").strip()
            hint = ans_first[:80] + ("…" if len(ans_first) > 80 else "") if ans_first else "(답 비어 있음)"
            out.append("- 한 일: <TODO: raw 답 참고. 첫 줄 = %s>" % hint)
            out.append("- 요약: <TODO: 결론 한 줄>")
            out.append("")
            out.append("#### 시도 1: <TODO>")
            if b["현재 상태"]:
                cur = " ".join(b["현재 상태"].split())
                out.append("- 결론: %s" % cur)
            else:
                out.append("- 결론: <TODO>")
            out.append("- 해석: <TODO>")
            if b["다음 할 일"]:
                nxt = " ".join(b["다음 할 일"].split())
                out.append("- 다음 할 일: %s" % nxt)
            else:
                out.append("- 다음 할 일: <TODO>")
            out.append("- 출처: %s" % raw_path)
            out.append("")
    return "\n".join(out).rstrip() + "\n"


def resolve_raw_target(cfg, target):
    """TARGET (주간 md 경로 | 주 ID | YYYY-MM-DD | 생략) → raw.md 경로."""
    if target and target.endswith(".md"):
        if target.endswith(cfg.get("raw_file_suffix", "_raw") + ".md"):
            return target
        base = target[:-3]
        return base + (cfg.get("raw_file_suffix") or "_raw") + ".md"
    # 주 ID 또는 날짜 → 주간 raw 경로
    md = resolve_target(cfg, target)
    base = md[:-3]
    return base + (cfg.get("raw_file_suffix") or "_raw") + ".md"


# ---------------------------------------------------------------- main

def main(argv):
    if len(argv) < 2 or argv[1] in ("-h", "--help"):
        sys.exit(__doc__)
    cmd, arg = argv[1], (argv[2] if len(argv) > 2 else None)
    cfg = load_config()
    if cmd == "path":
        d = dt.date.fromisoformat(arg) if arg else dt.date.today()
        print(week_md_path(cfg, d))
    elif cmd == "init":
        init(cfg, dt.date.fromisoformat(arg) if arg else dt.date.today())
    elif cmd == "check":
        p = resolve_target(cfg, arg)
        print("%s  OK — %d일 · 질문 %d개 · 시도 %d개" % ((p,) + counts(parse(p, categories(cfg), cfg.get("subcategories")))))
    elif cmd == "build":
        build(resolve_target(cfg, arg), cfg)
    elif cmd == "from-raw":
        p = resolve_raw_target(cfg, arg)
        sys.stdout.write(draft_from_raw(parse_raw(p), p))
    else:
        sys.exit("모르는 명령: %s\n%s" % (cmd, __doc__))


if __name__ == "__main__":
    main(sys.argv)
