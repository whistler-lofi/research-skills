#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""literature-search — '어디까지 알려졌나' 확인 기록 관리.

검색은 AI 가 가진 도구로 한다 — PubMed · bioRxiv connector, 웹 검색 등.
이 스크립트는 검색하지 않는다. 확인 기록을 쌓고, 이미 본 논문을 거르고, 형식을 검사한다.
AI 없이도 혼자 돈다.

사용법
  python litsearch.py last                        마지막 확인 · 다음 확인 기간 · 검색식 · 이미 본 논문 수
  python litsearch.py seen ID [ID ...]            이미 기록된 논문인지 — 새것 / 이미 봄 으로 나눠 찍는다
  python litsearch.py init [--question Q] [--date DATE]
                                                  그 달 md 에 확인 블록 뼈대를 쓴다. 같은 날짜가 있으면 안 쓴다
  python litsearch.py check [FILE]                형식 검사. 생략 시 기록 폴더의 md 전부
  python litsearch.py path [DATE]                 그 달 md 경로

ID = PMID:12345678 · DOI:10.1101/2026.12.01.123456 · 숫자만 쓰면 PMID 로 본다
DATE = YYYY-MM-DD, 생략 시 오늘
"""
import sys, os, re, glob, argparse, datetime as dt

CONFIG_NAME = ".research-skills.yml"
DEFAULTS = {
    "literature_dir": "daily/literature",
    "literature_question": "",
    "literature_queries": [],
    "literature_keywords": [],
    "literature_biorxiv_categories": [],
    "literature_lookback_days": 30,
}
LIST_KEYS = ("literature_queries", "literature_keywords", "literature_biorxiv_categories")

GRADES = ("같음 의심", "부분", "인접")          # 논문 블록에 쓰는 등급. 무관은 '무관' 필드에 ID 만
VERDICTS = ("계속", "조정", "전환", "대기")      # 판정 — 사람이 정한다. AI 는 '대기' 만 쓴다
BLOCK_FIELDS = ("질문", "기간", "검색", "확인 못 함", "요약", "차별점", "판정")
PAPER_FIELDS = ("출처", "날짜", "등급", "겹치는 점", "다른 점")
OPTIONAL_EMPTY = ("무관",)                      # 비어도 되는 필드

RE_BLOCK = re.compile(r"^##\s+(\d{4}-\d{2}-\d{2})\s*확인\s*$")
RE_PAPER = re.compile(r"^###\s*논문\s*[:：]\s*(.*?)\s*$")
RE_KV = re.compile(r"^-\s*([^:：]+?)\s*[:：]\s*(.*)$")
RE_PMID = re.compile(r"PMID\s*[:：]?\s*(\d+)", re.I)
RE_DOI = re.compile(r"DOI\s*[:：]?\s*(10\.\d{4,9}/[^\s,;·]+)", re.I)
RE_PERIOD = re.compile(r"(\d{4}-\d{2}-\d{2})\s*~\s*(\d{4}-\d{2}-\d{2})")
RE_COUNT = {g: re.compile(re.escape(g) + r"\s*(\d+)") for g in GRADES + ("무관",)}


class FormatError(Exception):
    pass


# ---------------------------------------------------------------- 설정

def load_config():
    """현재 폴더부터 위로 올라가며 .research-skills.yml 을 모두 읽는다. 가까운 파일이 이긴다."""
    cfg = {k: (list(v) if isinstance(v, list) else v) for k, v in DEFAULTS.items()}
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
        for k in DEFAULTS:
            v = data.get(k)
            if v is None:
                continue
            if k in LIST_KEYS:
                cfg[k] = [str(x) for x in v] if isinstance(v, list) else [str(v)]
            elif k == "literature_lookback_days":
                cfg[k] = int(v)
            else:
                cfg[k] = str(v)
    return cfg


def lit_dir(cfg):
    return os.path.join(cfg["_root"], cfg["literature_dir"])


def month_md_path(cfg, date):
    return os.path.join(lit_dir(cfg), date.strftime("%Y-%m") + ".md")


def all_md(cfg):
    return sorted(glob.glob(os.path.join(lit_dir(cfg), "*.md")))


# ---------------------------------------------------------------- ID

def norm_id(s):
    """'PMID:123' · 'pmid 123' · '123' → 'PMID:123', 'doi:10.1101/X' → 'DOI:10.1101/x'"""
    s = s.strip()
    m = RE_DOI.search(s) or re.match(r"^(10\.\d{4,9}/\S+)$", s)
    if m:
        return "DOI:" + m.group(1).rstrip(".").lower()
    m = RE_PMID.search(s) or re.match(r"^(\d+)$", s)
    if m:
        return "PMID:" + m.group(1)
    return None


def ids_in(text):
    out = ["PMID:" + x for x in RE_PMID.findall(text)]
    out += ["DOI:" + x.rstrip(".").lower() for x in RE_DOI.findall(text)]
    return out


# ---------------------------------------------------------------- 읽기

def parse(path):
    """확인 블록 목록. 블록 = {date, line, 필드: {..}, 논문: [{제목, line, 필드}]}"""
    blocks, blk, cur = [], None, None
    errors = []
    in_comment = False
    for i, ln in enumerate(open(path, encoding="utf-8"), 1):
        ln = ln.rstrip("\n")
        # <!-- … --> 안은 안내문 → 읽지 않는다
        if in_comment:
            if "-->" in ln:
                in_comment = False
            continue
        if ln.lstrip().startswith("<!--"):
            in_comment = "-->" not in ln
            continue
        m = RE_BLOCK.match(ln)
        if m:
            blk = {"date": m.group(1), "line": i, "필드": {}, "논문": []}
            blocks.append(blk); cur = blk["필드"]; continue
        m = RE_PAPER.match(ln)
        if m:
            if blk is None:
                errors.append("%s:%d  '### 논문:' 가 '## YYYY-MM-DD 확인' 보다 먼저 나왔다" % (path, i)); continue
            p = {"제목": m.group(1), "line": i, "필드": {}}
            blk["논문"].append(p); cur = p["필드"]; continue
        m = RE_KV.match(ln)
        if m and cur is not None:
            cur[m.group(1).strip()] = (m.group(2).strip(), i)
    return blocks, errors


def all_blocks(cfg):
    out = []
    for p in all_md(cfg):
        blocks, _ = parse(p)
        for b in blocks:
            b["path"] = p
            out.append(b)
    out.sort(key=lambda b: b["date"])
    return out


def seen_ids(cfg):
    s = set()
    for b in all_blocks(cfg):
        s.update(ids_in(b["필드"].get("무관", ("", 0))[0]))
        for p in b["논문"]:
            s.update(ids_in(p["필드"].get("출처", ("", 0))[0]))
    return s


def val(fields, k):
    return fields.get(k, ("", 0))[0]


# ---------------------------------------------------------------- 검사

def validate(path):
    blocks, errors = parse(path)
    for b in blocks:
        tag = b["date"]
        f = b["필드"]
        for k in BLOCK_FIELDS:
            if not val(f, k):
                errors.append("[%s] 필드 '%s' 가 비었다 (%s:%d)" % (tag, k, path, f.get(k, ("", b["line"]))[1]))
        v = val(f, "판정")
        if v and v not in VERDICTS:
            errors.append("[%s] 판정 '%s' 는 %s 중 하나여야 한다 (%s:%d)" % (tag, v, " · ".join(VERDICTS), path, f["판정"][1]))
        per = val(f, "기간")
        if per and not RE_PERIOD.search(per):
            errors.append("[%s] 기간 '%s' 는 'YYYY-MM-DD ~ YYYY-MM-DD' 여야 한다 (%s:%d)" % (tag, per, path, f["기간"][1]))
        counts = {g: 0 for g in GRADES}
        for n, p in enumerate(b["논문"], 1):
            ptag = "%s/논문 %d" % (tag, n)
            if not p["제목"]:
                errors.append("[%s] 제목이 비었다 (%s:%d)" % (ptag, path, p["line"]))
            for k in PAPER_FIELDS:
                if not val(p["필드"], k):
                    errors.append("[%s] 필드 '%s' 가 비었다 (%s:%d)" % (ptag, k, path, p["필드"].get(k, ("", p["line"]))[1]))
            g = val(p["필드"], "등급")
            if g and g not in GRADES:
                errors.append("[%s] 등급 '%s' 는 %s 중 하나여야 한다 — 무관은 블록의 '무관' 필드에 ID 만 (%s:%d)"
                              % (ptag, g, " · ".join(GRADES), path, p["필드"]["등급"][1]))
            elif g:
                counts[g] += 1
            src = val(p["필드"], "출처")
            if src and not ids_in(src):
                errors.append("[%s] 출처에 PMID · DOI 가 없다 — 이미 본 논문을 거를 수 없다 (%s:%d)" % (ptag, path, p["필드"]["출처"][1]))
        # 요약 숫자와 실제 개수가 맞는지
        summ = val(f, "요약")
        if summ:
            for g in GRADES:
                m = RE_COUNT[g].search(summ)
                if m and int(m.group(1)) != counts[g]:
                    errors.append("[%s] 요약의 '%s %s' 와 논문 블록 %d 개가 다르다 (%s:%d)"
                                  % (tag, g, m.group(1), counts[g], path, f["요약"][1]))
            m = RE_COUNT["무관"].search(summ)
            n_unrel = len(ids_in(val(f, "무관")))
            if m and int(m.group(1)) != n_unrel:
                errors.append("[%s] 요약의 '무관 %s' 와 '무관' 필드 ID %d 개가 다르다 (%s:%d)"
                              % (tag, m.group(1), n_unrel, path, f["요약"][1]))
    return blocks, errors


# ---------------------------------------------------------------- 명령

def cmd_last(cfg, today):
    blocks = all_blocks(cfg)
    q = cfg["literature_question"] or "설정 없음 — 매번 말하거나 literature_question 에 적는다"
    if blocks:
        b = blocks[-1]
        since = b["date"]
        print("마지막 확인: %s — %s" % (b["date"], os.path.relpath(b["path"], cfg["_root"])))
        print("  질문: %s" % (val(b["필드"], "질문") or "-"))
        print("  요약: %s" % (val(b["필드"], "요약") or "-"))
        print("  판정: %s" % (val(b["필드"], "판정") or "-"))
        miss = val(b["필드"], "확인 못 함")
        if miss and miss != "없음":
            print("  지난번 확인 못 함: %s → 이번에 다시 본다" % miss)
            for blk in reversed(blocks):
                if val(blk["필드"], "확인 못 함") in ("", "없음"):
                    since = blk["date"]; break
            else:
                since = (today - dt.timedelta(days=cfg["literature_lookback_days"])).isoformat()
    else:
        since = (today - dt.timedelta(days=cfg["literature_lookback_days"])).isoformat()
        print("마지막 확인: 없음 — 첫 확인. 최근 %d일을 본다" % cfg["literature_lookback_days"])
    print("다음 확인 기간: %s ~ %s" % (since, today.isoformat()))
    print("연구 질문 설정: %s" % q)
    print("PubMed 검색식: %s" % (" | ".join(cfg["literature_queries"]) or "설정 없음"))
    print("bioRxiv 분야: %s" % (", ".join(cfg["literature_biorxiv_categories"]) or "설정 없음"))
    print("bioRxiv 거르는 단어: %s" % (", ".join(cfg["literature_keywords"]) or "설정 없음"))
    print("이미 본 논문: %d건" % len(seen_ids(cfg)))
    return since


def cmd_seen(cfg, raw):
    seen = seen_ids(cfg)
    new, old, bad = [], [], []
    for r in raw:
        n = norm_id(r)
        if n is None:
            bad.append(r)
        elif n in seen:
            old.append(n)
        elif n not in new:
            new.append(n)
    print("새것 %d: %s" % (len(new), " ".join(new) or "-"))
    print("이미 봄 %d: %s" % (len(old), " ".join(old) or "-"))
    if bad:
        print("못 읽음 %d: %s — PMID:숫자 · DOI:10.xxxx/... 로 쓴다" % (len(bad), " ".join(bad)))


def block_skeleton(cfg, date, since, question):
    src = []
    if cfg["literature_queries"]:
        src.append("PubMed " + " | ".join("`%s`" % q for q in cfg["literature_queries"]))
    if cfg["literature_biorxiv_categories"]:
        src.append("bioRxiv " + ", ".join(cfg["literature_biorxiv_categories"]))
    return "\n".join([
        "## %s 확인" % date,
        "",
        "- 질문: %s" % question,
        "- 기간: %s ~ %s" % (since, date),
        "- 검색: %s" % (" · ".join(src)),
        "- 확인 못 함: ",
        "- 요약: 새 논문 0건 → 같음 의심 0 · 부분 0 · 인접 0 · 무관 0",
        "- 차별점: ",
        "- 판정: 대기",
        "- 무관: ",
        "",
        "<!-- 논문마다 아래 형식. 같음 의심 → 부분 → 인접 순서",
        "### 논문: 제목",
        "- 출처: PMID:… / DOI:…",
        "- 날짜: YYYY-MM-DD",
        "- 등급: 같음 의심 · 부분 · 인접 중 하나",
        "- 겹치는 점: ",
        "- 다른 점: ",
        "-->",
        "",
    ])


def cmd_init(cfg, date, question):
    path = month_md_path(cfg, date)
    if os.path.exists(path):
        blocks, _ = parse(path)
        if any(b["date"] == date.isoformat() for b in blocks):
            print("이미 있음: %s 의 %s 확인 블록 — 새로 만들지 않고 그 블록을 고친다" % (path, date))
            return path
    # 기간 시작 = last 와 같은 규칙
    import io, contextlib
    with contextlib.redirect_stdout(io.StringIO()):
        since = cmd_last(cfg, date)
    q = question or cfg["literature_question"]
    os.makedirs(os.path.dirname(path), exist_ok=True)
    new_file = not os.path.exists(path)
    tail = "" if new_file else open(path, encoding="utf-8").read()[-2:]
    with open(path, "a", encoding="utf-8") as fh:
        if new_file:
            fh.write("# 문헌 확인 %s\n\n" % date.strftime("%Y-%m"))
        elif tail != "\n\n":
            fh.write("\n" if tail.endswith("\n") else "\n\n")
        fh.write(block_skeleton(cfg, date.isoformat(), since, q) + "\n")
    print("만듦: %s — %s 확인 블록. 기간 %s ~ %s" % (path, date, since, date))
    return path


def cmd_check(cfg, target):
    paths = [target] if target else all_md(cfg)
    if target and not os.path.exists(target):
        raise FormatError("없음: %s" % target)
    if not paths:
        print("기록 없음: %s — 먼저 litsearch.py init" % lit_dir(cfg))
        return
    errors, nb, npap = [], 0, 0
    for p in paths:
        blocks, errs = validate(p)
        errors += errs; nb += len(blocks); npap += sum(len(b["논문"]) for b in blocks)
    if errors:
        print("\n".join(errors))
        raise SystemExit(1)
    print("통과 — 파일 %d · 확인 %d번 · 논문 블록 %d개" % (len(paths), nb, npap))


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
    if cmd == "last":
        cmd_last(cfg, parse_date(rest[0] if rest else None))
    elif cmd == "seen":
        if not rest:
            raise FormatError("ID 를 하나 이상 준다 — litsearch.py seen PMID:123 DOI:10.1101/...")
        cmd_seen(cfg, rest)
    elif cmd == "init":
        ap = argparse.ArgumentParser(prog="litsearch.py init")
        ap.add_argument("--question", default="")
        ap.add_argument("--date", default=None)
        a = ap.parse_args(rest)
        cmd_init(cfg, parse_date(a.date), a.question)
    elif cmd == "check":
        cmd_check(cfg, rest[0] if rest else None)
    elif cmd == "path":
        print(month_md_path(cfg, parse_date(rest[0] if rest else None)))
    else:
        raise FormatError("모르는 명령: '%s' — last · seen · init · check · path" % cmd)


if __name__ == "__main__":
    try:
        main(sys.argv[1:])
    except FormatError as e:
        print(e); sys.exit(1)
