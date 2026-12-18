#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""daily-research-start — 하루 연구 시작 돕기.

지난 기록을 읽어 '어디까지 했나' 를 보여 주고, 오늘 계획을 주간 md 에 쓰고, backlog.md 목록을 관리한다.
daily-research-wrapup 이 같이 설치돼 있으면 그 rwrap.py 로 설정 · 주 계산 · 형식 검사를 한다.
없어도 혼자 돈다 — 기록이 없으면 'last' 는 "지난 기록 없음" 만 찍는다.

사용법
  python rstart.py last [DATE]                 DATE 이전 마지막 기록 + 오늘 계획 + backlog.md 목록 앞부분
  python rstart.py plan --question Q --done D --first F [--skip S] [--from P] [--date DATE]
                                               오늘 '### 계획' 블록을 주간 md 에 쓴다. 있으면 바꾼다
  python rstart.py backlog                     열린 할 일 — 번호와 함께 + 생각/아이디어
  python rstart.py backlog add "할 일"          '할 일' 섹션에 추가
  python rstart.py backlog idea "생각"          '생각/아이디어' 섹션에 추가
  python rstart.py backlog done N              할 일 N 번을 완료로 표시. 지우지 않는다

DATE = YYYY-MM-DD, 생략 시 오늘
"""
import sys, os, re, math, argparse, datetime as dt

# daily-research-wrapup 이 같이 설치돼 있으면 설정 · 주 계산 · 형식 검사를 그대로 쓴다.
# 없어도 혼자 돈다 — 같은 규칙을 아래에 최소한으로 갖고 있다.
HERE = os.path.dirname(os.path.realpath(__file__))
WRAP = os.path.normpath(os.path.join(HERE, "..", "..", "daily-research-wrapup", "scripts"))
rwrap = None
if os.path.exists(os.path.join(WRAP, "rwrap.py")):
    sys.path.insert(0, WRAP)
    import rwrap  # noqa: E402

WEEKDAY = "월화수목금토일"
LOOKBACK_WEEKS = 8                     # 지난 기록을 찾을 때 거슬러 올라가는 주 수
CONFIG_NAME = ".research-skills.yml"
DEFAULTS = {"log_dir": "daily", "backlog_file": "daily/backlog.md", "ticktick_project": "",
            "project_file": "PROJECT.md"}
RE_DAY = re.compile(r"^##\s+(\d{4}-\d{2}-\d{2})\s*$")
RE_PLAN = re.compile(r"^###\s*계획\s*[:：]?\s*$")
RE_WRAP = re.compile(r"^###\s*마무리\s*[:：]?\s*$")
RE_Q = re.compile(r"^###\s*질문\s*\d*\s*[:：]\s*(.+?)\s*$")
RE_TRY = re.compile(r"^####\s*시도\s*\d*\s*[:：]\s*(.+?)\s*$")
RE_KV = re.compile(r"^-\s*([^:：]+?)\s*[:：]\s*(.*)$")


# ---------------------------------------------------------------- 설정 · 주 계산

def load_config():
    if rwrap:
        return rwrap.load_config()
    cfg = dict(DEFAULTS)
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
    if found:
        try:
            import yaml
            for p in reversed(found):
                data = yaml.safe_load(open(p, encoding="utf-8")) or {}
                for k in DEFAULTS:
                    if isinstance(data, dict) and data.get(k) is not None:
                        cfg[k] = str(data[k])
        except ImportError:
            print("경고: PyYAML 이 없어 설정 파일을 건너뛰고 기본값을 쓴다 — pip install pyyaml")
    return cfg


def week_md_path(cfg, date):
    if rwrap:
        return rwrap.week_md_path(cfg, date)
    mon = date - dt.timedelta(days=date.weekday()); sun = mon + dt.timedelta(days=6)
    wid = "%s_%s_%dW" % (mon, sun, math.ceil(sun.day / 7))
    return os.path.join(cfg["_root"], cfg["log_dir"], sun.strftime("%Y-%m"), wid + ".md")


def ensure_week_md(cfg, date):
    p = week_md_path(cfg, date)
    if os.path.exists(p):
        return p
    if rwrap:
        return rwrap.init(cfg, date)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    wid = os.path.splitext(os.path.basename(p))[0]
    open(p, "w", encoding="utf-8").write("# %s\n\n<!-- 하루치 블록을 이 아래에 쓴다 -->\n" % wid)
    return p


def validate(cfg, path):
    """wrapup 이 있으면 그 형식 검사를 돌린다. 없으면 건너뛴다."""
    if rwrap:
        rwrap.parse(path, rwrap.categories(cfg), cfg.get("subcategories"))


def day_label(s):
    d = dt.date.fromisoformat(s)
    return "%s %s" % (s, WEEKDAY[d.weekday()])


def read_week(cfg, date):
    """주간 md 를 가볍게 읽는다 — 형식이 조금 틀려도 멈추지 않는다.
    하루 = {date, 계획: {...} 또는 None, 질문: [{질문, 종류, 요약, 다음: [..]}]}"""
    p = week_md_path(cfg, date)
    if not os.path.exists(p):
        return []
    days, day, cur = [], None, None
    for ln in open(p, encoding="utf-8"):
        ln = ln.rstrip("\n")
        m = RE_DAY.match(ln)
        if m:
            day = {"date": m.group(1), "계획": None, "마무리": None, "질문": []}; days.append(day); cur = None; continue
        if day is None:
            continue
        if RE_PLAN.match(ln):
            day["계획"] = {}; cur = day["계획"]; continue
        if RE_WRAP.match(ln):
            day["마무리"] = {}; cur = day["마무리"]; continue
        m = RE_Q.match(ln)
        if m:
            cur = {"질문": m.group(1), "종류": "", "요약": "", "다음": []}; day["질문"].append(cur); continue
        if RE_TRY.match(ln):
            cur = day["질문"][-1] if day["질문"] else None; continue
        m = RE_KV.match(ln)
        if m and cur is not None:
            k, v = m.group(1).strip(), m.group(2).strip()
            if "다음" in cur and k in ("다음 할 일", "다음 수"):
                cur["다음"].append(v)
            else:
                cur[k] = v
    return days


# ---------------------------------------------------------------- backlog.md 목록
#
#   # 생각/아이디어
#   - SCENIC+ 로 GRN 돌리기 #2026-12-07
#
#   # 할 일
#   - [ ] doublet 후보 제외하고 다시 돌리기 #2026-12-09
#   - [x] GRN tool 후보 비교 #2026-12-05 — 완료 2026-12-09
#
# 예전 형식 '- [ ] 2026-12-09 · 내용' 도 읽는다 — 섹션 머리글이 없으면 할 일로 본다

SEC_IDEA, SEC_TODO = "생각/아이디어", "할 일"
BACKLOG_HEAD = """<!-- memo · daily-research-start · wrapup 이 같이 쓴다. 날짜 = 적은 날. 할 일은 끝나면 지우지 말고 [x] -->

# %s

# %s
""" % (SEC_IDEA, SEC_TODO)
RE_SEC = re.compile(r"^#\s+(.+?)\s*$")
RE_TODO = re.compile(r"^[-*] \[( |x|X)\] (.*)$")
RE_IDEA = re.compile(r"^[-*] (?!\[)(.*)$")


def project_file(cfg):
    """프로젝트 설명 파일 경로 — 없으면 None"""
    if not cfg.get("project_file"):
        return None
    p = os.path.join(cfg["_root"], cfg["project_file"])
    return p if os.path.exists(p) else None


def backlog_path(cfg):
    p = cfg["backlog_file"]
    return p if os.path.isabs(p) else os.path.join(cfg["_root"], p)


def backlog_lines(cfg):
    p = backlog_path(cfg)
    return open(p, encoding="utf-8").read().split("\n") if os.path.exists(p) else []


def backlog_items(cfg):
    """[{line, sec, done, text}] — sec 는 SEC_TODO 또는 SEC_IDEA"""
    items, sec = [], SEC_TODO
    for no, ln in enumerate(backlog_lines(cfg)):
        m = RE_SEC.match(ln)
        if m:
            sec = SEC_IDEA if "아이디어" in m.group(1) or "생각" in m.group(1) else SEC_TODO
            continue
        m = RE_TODO.match(ln)
        if m:
            items.append({"line": no, "sec": SEC_TODO, "done": m.group(1) != " ", "text": m.group(2)})
            continue
        m = RE_IDEA.match(ln)
        if m and sec == SEC_IDEA:
            items.append({"line": no, "sec": SEC_IDEA, "done": False, "text": m.group(1)})
    return items


def backlog_open(cfg):
    return [it for it in backlog_items(cfg) if it["sec"] == SEC_TODO and not it["done"]]


def backlog_ideas(cfg):
    return [it for it in backlog_items(cfg) if it["sec"] == SEC_IDEA]


def _norm(t):
    t = re.sub(r"^\d{4}-\d{2}-\d{2}\s*·\s*", "", t)          # 예전 형식 앞 날짜
    t = re.sub(r"\s*#\d{4}-\d{2}-\d{2}.*$", "", t)            # 뒤 날짜 태그 · 완료 표시
    return re.sub(r"\s+", " ", t).strip().lower()


def backlog_add(cfg, text, today, sec=SEC_TODO):
    text = text.strip()
    pool = backlog_open(cfg) if sec == SEC_TODO else backlog_ideas(cfg)
    for i, it in enumerate(pool, 1):                          # 같은 항목이 있으면 적지 않는다
        if _norm(it["text"]) == _norm(text):
            print("이미 있음: %s %d번 — %s" % (sec, i, it["text"]))
            return
    p = backlog_path(cfg)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    lines = backlog_lines(cfg) or BACKLOG_HEAD.split("\n")
    heads = [i for i, l in enumerate(lines) if RE_SEC.match(l)]
    want = [i for i in heads if (sec == SEC_IDEA) == ("아이디어" in lines[i] or "생각" in lines[i])]
    if not want:                                              # 섹션이 없으면 끝에 만든다
        while lines and lines[-1] == "":
            lines.pop()
        lines += ["", "# %s" % sec, ""]
        want = [len(lines) - 2]
    h = want[0]
    nxt = [i for i in heads if i > h]
    end = nxt[0] if nxt else len(lines)
    k = end                                                   # 섹션 마지막 항목 바로 뒤
    while k > h + 1 and lines[k - 1].strip() == "":
        k -= 1
    entry = ("- [ ] %s #%s" if sec == SEC_TODO else "- %s #%s") % (text, today)
    if k == h + 1:                                            # 빈 섹션: 머리글 다음 빈 줄 하나 띄우고
        lines[h + 1:h + 1] = ["", entry]
    else:
        lines[k:k] = [entry]
    open(p, "w", encoding="utf-8").write("\n".join(lines).rstrip("\n") + "\n")
    print("적음: %s — %s" % (sec, text))


def backlog_done(cfg, n, today):
    opened = backlog_open(cfg)
    if not 1 <= n <= len(opened):
        sys.exit("번호 %d 가 없다 — 열린 할 일은 1~%d" % (n, len(opened)))
    lines = backlog_lines(cfg)
    it = opened[n - 1]
    lines[it["line"]] = "- [x] %s — 완료 %s" % (it["text"], today)
    open(backlog_path(cfg), "w", encoding="utf-8").write("\n".join(lines))
    print("완료: %s" % it["text"])


def print_backlog(cfg, limit=None):
    opened, ideas = backlog_open(cfg), backlog_ideas(cfg)
    if not opened and not ideas:
        print("backlog.md 목록: 없음")
        return
    shown = opened if limit is None else opened[:limit]
    print("할 일: %d개" % len(opened))
    for i, it in enumerate(shown, 1):
        print("  %d. %s" % (i, it["text"]))
    if len(shown) < len(opened):
        print("  … %d개 더 — rstart.py backlog" % (len(opened) - len(shown)))
    if limit is None:
        print("생각/아이디어: %d개" % len(ideas))
        for it in ideas:
            print("  - %s" % it["text"])
    elif ideas:
        print("생각/아이디어: %d개 — rstart.py backlog 로 보기" % len(ideas))


# ---------------------------------------------------------------- 지난번 여기까지

def last(cfg, today):
    found = None
    for w in range(LOOKBACK_WEEKS):
        days = read_week(cfg, today - dt.timedelta(days=7 * w))
        past = [d for d in days if (d["질문"] or d["마무리"]) and d["date"] < str(today)]
        if past:
            found = past[-1]
            break
    pf = project_file(cfg)
    if found is None:
        print("지난 기록: 최근 %d주 안에 없음" % LOOKBACK_WEEKS)
        print("프로젝트 설명: %s" % (pf + " → 읽고 추천의 근거로 쓴다" if pf else "없음 — %s" % cfg["project_file"]))
    else:
        print("지난 기록: %s" % day_label(found["date"]))
        for j, q in enumerate(found["질문"], 1):
            kind = " · %s" % q["종류"] if q.get("종류") else ""
            print("  질문%d%s — %s" % (j, kind, q["질문"]))
            if q.get("요약"):
                print("    요약: %s" % q["요약"])
            for i, nx in enumerate(q["다음"], 1):
                print("    시도%d 다음 할 일: %s" % (i, nx))
        if found.get("마무리", {}).get("계획 대비"):
            print("  계획 대비: %s" % found["마무리"]["계획 대비"])
    plan = [d for d in read_week(cfg, today) if d["date"] == str(today) and d["계획"]]
    if plan:
        print("오늘 계획: 이미 있음 — %s" % plan[0]["계획"].get("오늘 질문", ""))
    print_backlog(cfg, limit=5)


# ---------------------------------------------------------------- 오늘 계획 쓰기

def plan_block(a):
    lines = ["### 계획",
             "- 오늘 질문: %s" % a.question.strip(),
             "- 완료 조건: %s" % a.done.strip(),
             "- 첫 행동: %s" % a.first.strip()]
    if a.skip:
        lines.append("- 오늘 안 할 것: %s" % a.skip.strip())
    if a.frm:
        lines.append("- 이어받은 것: %s" % a.frm.strip())
    return lines


def write_plan(cfg, a, today):
    path = ensure_week_md(cfg, today)
    lines = open(path, encoding="utf-8").read().split("\n")
    head = "## %s" % today
    block = plan_block(a)
    if head not in [l.strip() for l in lines]:
        while lines and lines[-1] == "":
            lines.pop()
        lines += ["", head] + block + [""]
    else:
        i = [l.strip() for l in lines].index(head)
        # 이미 계획이 있으면 그 블록을 지운다 — 다음 '### ' 또는 '## ' 머리글까지
        j = i + 1
        if j < len(lines) and RE_PLAN.match(lines[j]):
            k = j + 1
            while k < len(lines) and not lines[k].startswith(("## ", "### ")):
                k += 1
            del lines[j:k]
        lines[i + 1:i + 1] = block + [""]
    open(path, "w", encoding="utf-8").write("\n".join(lines))
    validate(cfg, path)                                                       # wrapup 이 있으면 형식 확인
    print("오늘 계획 저장: %s" % path)


# ---------------------------------------------------------------- main

def main(argv):
    if len(argv) < 2 or argv[1] in ("-h", "--help"):
        sys.exit(__doc__)
    cfg = load_config()
    cmd = argv[1]
    if cmd == "last":
        today = dt.date.fromisoformat(argv[2]) if len(argv) > 2 else dt.date.today()
        last(cfg, today)
    elif cmd == "plan":
        ap = argparse.ArgumentParser(prog="rstart.py plan")
        ap.add_argument("--question", required=True)
        ap.add_argument("--done", required=True)
        ap.add_argument("--first", required=True)
        ap.add_argument("--skip")
        ap.add_argument("--from", dest="frm")
        ap.add_argument("--date")
        a = ap.parse_args(argv[2:])
        write_plan(cfg, a, dt.date.fromisoformat(a.date) if a.date else dt.date.today())
    elif cmd == "backlog":
        today = dt.date.today()
        if len(argv) == 2:
            print_backlog(cfg)
        elif argv[2] == "add" and len(argv) > 3:
            backlog_add(cfg, " ".join(argv[3:]), today, SEC_TODO)
        elif argv[2] == "idea" and len(argv) > 3:
            backlog_add(cfg, " ".join(argv[3:]), today, SEC_IDEA)
        elif argv[2] == "done" and len(argv) > 3:
            backlog_done(cfg, int(argv[3]), today)
        else:
            sys.exit(__doc__)
    else:
        sys.exit("모르는 명령: %s\n%s" % (cmd, __doc__))


if __name__ == "__main__":
    main(sys.argv)
