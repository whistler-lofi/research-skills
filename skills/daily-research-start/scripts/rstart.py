#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""daily-research-start — 하루 연구 시작 돕기.

지난 기록을 읽어 '어디까지 했나' 를 보여 주고, 오늘 계획을 주간 md 에 쓰고, 미해결 목록을 관리한다.
주간 md 형식 · 설정 · 프로젝트 루트는 daily-research-wrapup 의 rwrap.py 를 그대로 쓴다.

사용법
  python rstart.py last [DATE]                 DATE 이전 마지막 기록 + 오늘 계획 + 미해결 목록 앞부분
  python rstart.py plan --question Q --done D --first F [--skip S] [--from P] [--date DATE]
                                               오늘 '### 계획' 블록을 주간 md 에 쓴다. 있으면 바꾼다
  python rstart.py backlog                     열린 미해결 항목 — 번호와 함께
  python rstart.py backlog add "할 일"          미해결 항목 추가
  python rstart.py backlog done N              N 번 항목을 완료로 표시. 지우지 않는다

DATE = YYYY-MM-DD, 생략 시 오늘
"""
import sys, os, re, argparse, datetime as dt

HERE = os.path.dirname(os.path.realpath(__file__))
WRAP = os.path.normpath(os.path.join(HERE, "..", "..", "daily-research-wrapup", "scripts"))
if not os.path.exists(os.path.join(WRAP, "rwrap.py")):
    sys.exit("daily-research-wrapup 이 필요하다 — %s 에 rwrap.py 가 없다" % WRAP)
sys.path.insert(0, WRAP)
import rwrap  # noqa: E402

WEEKDAY = "월화수목금토일"
LOOKBACK_WEEKS = 8                     # 지난 기록을 찾을 때 거슬러 올라가는 주 수


def day_label(s):
    d = dt.date.fromisoformat(s)
    return "%s %s" % (s, WEEKDAY[d.weekday()])


def read_week(cfg, date):
    """그 주의 md 를 읽는다. 없으면 [], 형식 오류면 경고만 찍고 []."""
    p = rwrap.week_md_path(cfg, date)
    if not os.path.exists(p):
        return []
    try:
        return rwrap.parse(p, rwrap.categories(cfg), cfg.get("subcategories"))
    except SystemExit as e:
        print("경고: %s 를 읽지 못했다 — %s" % (os.path.basename(p), str(e).splitlines()[0]))
        return []


# ---------------------------------------------------------------- 미해결 목록

BACKLOG_HEAD = """# 미해결 목록

daily-research-start · wrapup 이 같이 쓴다. 한 줄 = 할 일 하나. 끝나면 지우지 말고 `[x]` 로 바꾼다.

"""
RE_ITEM = re.compile(r"^- \[( |x|X)\] (.*)$")


def backlog_path(cfg):
    p = cfg["backlog_file"]
    return p if os.path.isabs(p) else os.path.join(cfg["_root"], p)


def backlog_items(cfg):
    p = backlog_path(cfg)
    if not os.path.exists(p):
        return []
    items = []
    for no, ln in enumerate(open(p, encoding="utf-8").read().split("\n")):
        m = RE_ITEM.match(ln)
        if m:
            items.append({"line": no, "done": m.group(1) != " ", "text": m.group(2)})
    return items


def backlog_open(cfg):
    return [it for it in backlog_items(cfg) if not it["done"]]


def backlog_add(cfg, text, today):
    p = backlog_path(cfg)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    if not os.path.exists(p):
        open(p, "w", encoding="utf-8").write(BACKLOG_HEAD)
    s = open(p, encoding="utf-8").read()
    if not s.endswith("\n"):
        s += "\n"
    s += "- [ ] %s · %s\n" % (today, text.strip())
    open(p, "w", encoding="utf-8").write(s)
    print("추가: %s" % text.strip())


def backlog_done(cfg, n, today):
    opened = backlog_open(cfg)
    if not 1 <= n <= len(opened):
        sys.exit("번호 %d 가 없다 — 열린 항목은 1~%d" % (n, len(opened)))
    p = backlog_path(cfg)
    lines = open(p, encoding="utf-8").read().split("\n")
    it = opened[n - 1]
    lines[it["line"]] = "- [x] %s — 완료 %s" % (it["text"], today)
    open(p, "w", encoding="utf-8").write("\n".join(lines))
    print("완료: %s" % it["text"])


def print_backlog(cfg, limit=None):
    opened = backlog_open(cfg)
    if not opened:
        print("미해결 목록: 없음")
        return
    shown = opened if limit is None else opened[:limit]
    print("미해결 목록: %d개" % len(opened))
    for i, it in enumerate(shown, 1):
        print("  %d. %s" % (i, it["text"]))
    if len(shown) < len(opened):
        print("  … %d개 더 — rstart.py backlog" % (len(opened) - len(shown)))


# ---------------------------------------------------------------- 지난번 여기까지

def last(cfg, today):
    found = None
    for w in range(LOOKBACK_WEEKS):
        days = read_week(cfg, today - dt.timedelta(days=7 * w))
        past = [d for d in days if d["질문"] and d["date"] < str(today)]
        if past:
            found = past[-1]
            break
    if found is None:
        print("지난 기록: 최근 %d주 안에 없음" % LOOKBACK_WEEKS)
    else:
        print("지난 기록: %s" % day_label(found["date"]))
        for j, q in enumerate(found["질문"], 1):
            print("  질문%d · %s — %s" % (j, q["종류"], q["질문"]))
            print("    요약: %s" % q["요약"])
            for i, t in enumerate(q["시도"], 1):
                print("    시도%d 다음 할 일: %s" % (i, t["다음 할 일"]))
    plan = [d for d in read_week(cfg, today) if d["date"] == str(today) and d["계획"]]
    if plan:
        pl = plan[0]["계획"]
        print("오늘 계획: 이미 있음 — %s" % pl["오늘 질문"])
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
    path = rwrap.init(cfg, today) if not os.path.exists(rwrap.week_md_path(cfg, today)) \
        else rwrap.week_md_path(cfg, today)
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
        if j < len(lines) and rwrap.RE_PLAN.match(lines[j]):
            k = j + 1
            while k < len(lines) and not lines[k].startswith(("## ", "### ")):
                k += 1
            del lines[j:k]
        lines[i + 1:i + 1] = block + [""]
    open(path, "w", encoding="utf-8").write("\n".join(lines))
    rwrap.parse(path, rwrap.categories(cfg), cfg.get("subcategories"))     # 형식 확인
    print("오늘 계획 저장: %s" % path)


# ---------------------------------------------------------------- main

def main(argv):
    if len(argv) < 2 or argv[1] in ("-h", "--help"):
        sys.exit(__doc__)
    cfg = rwrap.load_config()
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
            backlog_add(cfg, " ".join(argv[3:]), today)
        elif argv[2] == "done" and len(argv) > 3:
            backlog_done(cfg, int(argv[3]), today)
        else:
            sys.exit(__doc__)
    else:
        sys.exit("모르는 명령: %s\n%s" % (cmd, __doc__))


if __name__ == "__main__":
    main(sys.argv)
