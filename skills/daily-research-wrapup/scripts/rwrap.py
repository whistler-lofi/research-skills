#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""daily-research-wrapup — 주간 연구 기록(md) 관리 + pptx 빌드.

md 가 원본이고 pptx 는 생성물이다. pptx 를 직접 고치지 않는다 — md 를 고치고 다시 빌드한다.
형식 규정은 같은 폴더 상위의 SKILL.md 를 따른다. 필드가 빠지면 어느 날 어느 필드인지 찍고 멈춘다.

사용법
  python rwrap.py path  [DATE]     그 날짜가 속한 주의 md 경로를 찍는다 (기본: 오늘)
  python rwrap.py init  [DATE]     없으면 템플릿으로 만들고 경로를 찍는다
  python rwrap.py check [TARGET]   파싱·검증만 한다 (pptx 를 만들지 않는다)
  python rwrap.py build [TARGET]   md -> pptx

DATE    = YYYY-MM-DD
TARGET  = md 파일 경로 | 주 ID(2026-11-30_2026-12-06_1W) | YYYY-MM-DD | 생략 시 오늘

설정: 현재 폴더부터 위로 올라가며 .research-skills.yml 을 찾는다. 없으면 기본값을 쓴다.
의존성: python-pptx, Pillow (build 에만 필요)
"""
import sys, os, re, math, datetime as dt

# ---------------------------------------------------------------- 설정

DEFAULTS = {
    "log_dir": "daily",        # 프로젝트 루트 기준 기록 폴더
    "source_root": "",         # '출처' 필드에 적는 산출물 루트 (문서용, 검증에는 쓰지 않는다)
    "font": "맑은 고딕",
    "accent": "2E7DB8",
    "slide_w_in": "13.333",
    "slide_h_in": "7.5",
}
CONFIG_NAME = ".research-skills.yml"


def load_config(start=None):
    """CONFIG_NAME 을 위로 올라가며 찾는다. flat 한 'key: value' 만 읽는다 (PyYAML 불필요)."""
    cfg = dict(DEFAULTS)
    cfg["_root"] = os.path.abspath(start or os.getcwd())
    d = os.path.abspath(start or os.getcwd())
    while True:
        p = os.path.join(d, CONFIG_NAME)
        if os.path.exists(p):
            for ln in open(p, encoding="utf-8"):
                ln = ln.split("#", 1)[0].strip()
                if not ln or ":" not in ln:
                    continue
                k, v = ln.split(":", 1)
                k, v = k.strip(), v.strip().strip("'\"")
                if k in DEFAULTS:
                    cfg[k] = v
            cfg["_root"] = d
            cfg["_config_path"] = p
            return cfg
        parent = os.path.dirname(d)
        if parent == d:
            return cfg          # 못 찾으면 기본값 + 현재 폴더를 루트로
        d = parent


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

DAY_FIELDS = ["질문", "한 일", "결론", "해석", "다음 수", "출처"]   # 전부 필수
DAY_OPTIONAL = ["그림"]
TRY_FIELDS = ["한 것", "결과", "그림"]                              # 전부 필수
ALL_KEYS = set(DAY_FIELDS + DAY_OPTIONAL + TRY_FIELDS)

RE_DAY = re.compile(r"^##\s+(\d{4}-\d{2}-\d{2})\s*$")
RE_TRY = re.compile(r"^###\s*시도\s*[:：]\s*(.+?)\s*$")
RE_KV = re.compile(r"^-\s*([^:：]+?)\s*[:：]\s*(.*)$")


def parse(path):
    if not os.path.exists(path):
        sys.exit("없음: %s   (먼저 `rwrap.py init` 로 만든다)" % path)
    days, day, cur, last = [], None, None, None
    for no, ln in enumerate(open(path, encoding="utf-8"), 1):
        m = RE_DAY.match(ln)
        if m:
            day = {"date": m.group(1), "시도": [], "_line": no}
            days.append(day); cur, last = day, None
            continue
        m = RE_TRY.match(ln)
        if m:
            if day is None:
                sys.exit("%s:%d  '### 시도:' 가 '## YYYY-MM-DD' 보다 먼저 나왔다" % (path, no))
            t = {"name": m.group(1), "_line": no}
            day["시도"].append(t); cur, last = t, None
            continue
        m = RE_KV.match(ln)
        if m and cur is not None:
            k = m.group(1).strip()
            if k in ALL_KEYS:
                cur[k] = m.group(2).strip(); last = k
                continue
        if cur is not None and last and ln.strip() and not ln.startswith(("#", "<!--")):
            cur[last] += " " + ln.strip()           # 이어지는 줄

    errs = []
    for d in days:
        for f in DAY_FIELDS:
            if not d.get(f):
                errs.append("[%s] 하루 필드 '%s' 가 비었다 (%s:%d)" % (d["date"], f, path, d["_line"]))
        for t in d["시도"]:
            for f in TRY_FIELDS:
                if not t.get(f):
                    errs.append("[%s/시도 %s] 필드 '%s' 가 비었다 (%s:%d)"
                                % (d["date"], t["name"], f, path, t["_line"]))
    if errs:
        sys.exit("\n".join(errs) + "\n— SKILL.md '기록 형식' 절을 지킬 것")
    return days


# ---------------------------------------------------------------- 빌드

def build(path, cfg):
    from pptx import Presentation
    from pptx.util import Inches, Pt, Emu
    from pptx.dml.color import RGBColor
    from pptx.enum.text import PP_ALIGN
    from PIL import Image

    days = parse(path)
    if not days:
        sys.exit("%s 에 '## YYYY-MM-DD' 블록이 없다" % path)

    HERE = os.path.dirname(os.path.abspath(path))
    FONT = cfg["font"]
    INK, GREY = RGBColor(0x22, 0x22, 0x22), RGBColor(0x88, 0x88, 0x88)
    ACCENT = RGBColor.from_string(cfg["accent"].replace("#", ""))
    W, H = float(cfg["slide_w_in"]), float(cfg["slide_h_in"])
    MARGIN, BOTTOM = 0.6, H - 0.65

    def tb(slide, x, y, w, h, text, size, bold=False, color=INK, align=PP_ALIGN.LEFT, space=4):
        box = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
        tf = box.text_frame; tf.word_wrap = True
        for i, line in enumerate(str(text).split("\n")):
            p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
            p.alignment = align; p.space_after = Pt(space)
            r = p.add_run(); r.text = line
            r.font.name = FONT; r.font.size = Pt(size); r.font.bold = bold
            r.font.color.rgb = color
        return box

    def est_lines(text, width_in, size):
        """한글 한 글자 폭을 글자크기와 같게 보고 줄 수를 어림한다 (영문은 과대추정 = 안전)."""
        per = max(8, int(width_in * 72 / size))
        return sum(max(1, math.ceil(len(s) / per)) for s in str(text).split("\n"))

    def block_h(text, w, size):
        return 0.21 + est_lines(text, w - 0.1, size) * size * 1.45 / 72 + 0.22

    def label_block(slide, x, y, w, label, body, size, bold=False, color=INK):
        tb(slide, x, y, w, 0.22, label, 8.5, color=GREY, space=0)
        tb(slide, x, y + 0.21, w, 0.1, body, size, bold=bold, color=color, space=2)
        return y + block_h(body, w, size)

    def fit_size(blocks, w, avail):
        for size in (11, 10.5, 10, 9.5, 9, 8.5, 8, 7.5, 7):
            if sum(block_h(b[1], w, size) for b in blocks) <= avail:
                return size
        return 7

    def resolve_img(val):
        if not val or val.strip() == "없음":
            return None
        p = val if os.path.isabs(val) else os.path.join(HERE, val)
        return p if os.path.exists(p) else val          # 없으면 원문을 돌려줘 경고로 찍는다

    def put_image(slide, val, x, y, max_w, max_h):
        p = resolve_img(val)
        if p is None:
            tb(slide, x, y, max_w, 0.3, "(그림 없음)", 10, color=GREY); return
        if not os.path.isabs(p) or not os.path.exists(p):
            tb(slide, x, y, max_w, 0.3, "(그림 파일을 못 찾았다: %s)" % val, 10, color=GREY); return
        iw, ih = Image.open(p).size
        sc = min(max_w / iw, max_h / ih)
        slide.shapes.add_picture(p, Inches(x + (max_w - iw * sc) / 2),
                                 Inches(y + (max_h - ih * sc) / 2),
                                 width=Inches(iw * sc), height=Inches(ih * sc))

    prs = Presentation()
    prs.slide_width = Emu(int(W * 914400)); prs.slide_height = Emu(int(H * 914400))
    blank = prs.slide_layouts[6]
    wid = os.path.splitext(os.path.basename(path))[0]

    # --- 색인: 그 주의 '결론' 만 ---
    s = prs.slides.add_slide(blank)
    tb(s, MARGIN, 0.45, W - 2 * MARGIN, 0.6, wid, 22, bold=True)
    n_try = sum(len(d["시도"]) for d in days)
    tb(s, MARGIN, 1.05, W - 2 * MARGIN, 0.3,
       "%d일치 · 시도 %d개" % (len(days), n_try), 10, color=GREY)
    y = 1.55
    for d in days:
        hh = max(0.42, block_h(d["결론"], W - 2.1, 10.5) - 0.2)
        if y + hh > BOTTOM:
            tb(s, MARGIN, y, W - 2 * MARGIN, 0.3, "… (이어짐)", 9, color=GREY); break
        tb(s, MARGIN, y, 1.3, 0.3, d["date"][5:], 10.5, color=ACCENT, bold=True)
        tb(s, MARGIN + 1.25, y, W - 2 * MARGIN - 1.25, 0.3, d["결론"], 10.5)
        y += hh

    for d in days:
        # --- 하루 요약 1장 ---
        s = prs.slides.add_slide(blank)
        tb(s, W - 3.2, 0.30, 2.6, 0.3, d["date"], 10, color=GREY, align=PP_ALIGN.RIGHT)
        tsize = 20 if len(d["질문"]) <= 42 else 17
        tb(s, MARGIN, 0.40, W - 3.3, 0.7, d["질문"], tsize, bold=True)
        top = 0.40 + est_lines(d["질문"], W - 3.3, tsize) * tsize * 1.35 / 72 + 0.22

        img = d.get("그림")
        if (not img or img.strip() == "없음") and len(d["시도"]) == 1:
            img = d["시도"][0]["그림"]                 # 시도가 하나면 그 그림을 요약 장에 쓴다
        has_img = bool(img) and img.strip() != "없음"

        blocks = [("한 일", d["한 일"], False, INK), ("결론", d["결론"], True, ACCENT),
                  ("해석", d["해석"], False, INK), ("다음 수", d["다음 수"], False, INK)]
        if has_img:
            put_image(s, img, MARGIN, top, 7.4, BOTTOM - top)
            x, w = MARGIN + 7.7, W - MARGIN - 7.7 - MARGIN
        else:
            x, w = MARGIN, W - 2 * MARGIN
        size = fit_size(blocks, w, BOTTOM - top)
        y = top
        for lab, body, bold, col in blocks:
            y = label_block(s, x, y, w, lab, body, size, bold=bold, color=col)
        tb(s, MARGIN, H - 0.48, W - 2 * MARGIN, 0.3, "출처: %s" % d["출처"], 8, color=GREY)

        # --- 시도 1개당 1장 (시도가 1개뿐이면 요약 장에 이미 들어갔으므로 생략) ---
        if len(d["시도"]) < 2:
            continue
        for i, t in enumerate(d["시도"], 1):
            s = prs.slides.add_slide(blank)
            tb(s, W - 3.2, 0.30, 2.6, 0.3, "%s · 시도 %d/%d" % (d["date"], i, len(d["시도"])),
               10, color=GREY, align=PP_ALIGN.RIGHT)
            tb(s, MARGIN, 0.33, W - 3.3, 0.25, d["질문"], 9, color=GREY)
            tsize = 18 if len(t["name"]) <= 46 else 15
            tb(s, MARGIN, 0.60, W - 3.3, 0.6, t["name"], tsize, bold=True)
            top = 0.60 + est_lines(t["name"], W - 3.3, tsize) * tsize * 1.35 / 72 + 0.22
            has = t["그림"].strip() != "없음"
            blocks = [("한 것", t["한 것"], False, INK), ("결과", t["결과"], True, ACCENT)]
            if has:
                put_image(s, t["그림"], MARGIN, top, 7.4, BOTTOM - top)
                x, w = MARGIN + 7.7, W - MARGIN - 7.7 - MARGIN
            else:
                x, w = MARGIN, W - 2 * MARGIN
            size = fit_size(blocks, w, BOTTOM - top)
            y = top
            for lab, body, bold, col in blocks:
                y = label_block(s, x, y, w, lab, body, size, bold=bold, color=col)
            tb(s, MARGIN, H - 0.48, W - 2 * MARGIN, 0.3, "출처: %s" % d["출처"], 8, color=GREY)

    out = os.path.splitext(path)[0] + ".pptx"
    prs.save(out)
    print("%s  (%d일 · 시도 %d개 · 슬라이드 %d장)" % (out, len(days), n_try, len(prs.slides._sldIdLst)))
    return out


# ---------------------------------------------------------------- init

TEMPLATE = """# {wid}

형식은 `SKILL.md` '기록 형식' 절. 이 파일이 원본이고 pptx 는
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
        days = parse(p)
        print("%s  OK — %d일 · 시도 %d개" % (p, len(days), sum(len(d["시도"]) for d in days)))
    elif cmd == "build":
        build(resolve_target(cfg, arg), cfg)
    else:
        sys.exit("모르는 명령: %s\n%s" % (cmd, __doc__))


if __name__ == "__main__":
    main(sys.argv)
