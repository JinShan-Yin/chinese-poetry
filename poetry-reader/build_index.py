# -*- coding: utf-8 -*-
"""build_index.py —— 为 chinese-poetry 数据集构建统一检索索引

用法：
    python build_index.py                 # 使用默认数据集路径
    python build_index.py --data-root "D:\\ProgramData\\chinese-poetry"
    python build_index.py --out "poetry.db"

产物：脚本同目录下的 poetry.db（SQLite），含：
    poems        统一主表（集子/体裁/朝代/标题/作者/正文/来源文件/原始字段 JSON …）
    poems_fts    FTS5 全文索引（逐字切分 + 短语查询，支持任意长度中文子串）
    meta         构建信息（时间、数据路径、各集条数统计）

零第三方依赖，仅使用 Python 标准库。
"""

import argparse
import difflib
import json
import os
import re
import sqlite3
import sys
import time
import traceback

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import zhconv_lite as zh

DEFAULT_DATA_ROOT = r"D:\ProgramData\chinese-poetry"
APP_DIR = os.path.dirname(os.path.abspath(__file__))
DB_NAME = "poetry.db"

# ---- 应用目录自排除 ----
# 应用可以安装在数据集目录内部（例如 D:\ProgramData\chinese-poetry\poetry-reader），
# 构建索引时必须保证不会把应用自身的文件（索引库、网页、日志等）当成语料。
EXCLUDE_DIR_NAMES = {os.path.basename(APP_DIR), "__pycache__"}


def is_excluded(path):
    """路径是否属于应用自身目录或需要忽略的缓存目录。"""
    ap = os.path.abspath(path)
    app = os.path.abspath(APP_DIR)
    if ap == app or ap.startswith(app + os.sep):
        return True
    return os.path.basename(ap) in EXCLUDE_DIR_NAMES and os.path.isdir(ap)


def safe_listdir(base):
    """列目录，并过滤掉应用自身目录、__pycache__ 等非语料路径。"""
    try:
        names = sorted(os.listdir(base))
    except OSError:
        return []
    return [n for n in names if not is_excluded(os.path.join(base, n))]


SCHEMA = """
CREATE TABLE poems (
    id          INTEGER PRIMARY KEY,
    collection  TEXT NOT NULL,
    book        TEXT,
    genre       TEXT,
    dynasty     TEXT,
    title       TEXT,
    author      TEXT,
    content     TEXT NOT NULL,
    note        TEXT,
    strains     TEXT,
    hot         INTEGER DEFAULT 0,
    source_file TEXT,
    raw_json    TEXT,
    title_norm  TEXT,
    author_norm TEXT,
    body_norm   TEXT
);
CREATE TABLE meta (k TEXT PRIMARY KEY, v TEXT);
CREATE VIRTUAL TABLE poems_fts USING fts5(
    title_norm, author_norm, body_norm,
    content='poems', content_rowid='id',
    tokenize='unicode61 remove_diacritics 2'
);
"""

_batch = []
_stats = {}
_cur_collection = None
_conn = None
BATCH_SIZE = 2000


def log(msg):
    print(msg, flush=True)


def join_text(value):
    """把数据集里各种形态的正文统一成字符串。"""
    if value is None:
        return ""
    if isinstance(value, str):
        return value.strip()
    if isinstance(value, list):
        parts = []
        for item in value:
            if item is None:
                continue
            if isinstance(item, str):
                parts.append(item.strip())
            elif isinstance(item, dict):
                for k in ("paragraphs", "content", "text", "chapter"):
                    if isinstance(item.get(k), (str, list)):
                        parts.append(join_text(item.get(k)))
            else:
                parts.append(str(item))
        return "\n".join(p for p in parts if p)
    if isinstance(value, dict):
        for k in ("paragraphs", "content", "text"):
            if k in value:
                return join_text(value[k])
        return ""
    return str(value)


def to_int(v):
    try:
        return int(str(v).strip())
    except Exception:
        return 0


def flush():
    """把缓冲区写入数据库。"""
    global _batch
    if not _batch:
        return
    _conn.executemany(
        "INSERT INTO poems (collection, book, genre, dynasty, title, author, content, note,"
        " strains, hot, source_file, raw_json, title_norm, author_norm, body_norm)"
        " VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
        _batch,
    )
    _batch = []


def add(collection, book, genre, dynasty, title, author, content, note="", strains="",
        hot=0, source_file="", raw=None):
    """新增一条记录（自动做检索归一化）。"""
    title = (title or "").strip()
    author = (author or "").strip()
    content = (content or "").strip()
    if not content and not title:
        return
    row = (
        collection,
        book or "",
        genre or "",
        dynasty or "",
        title,
        author,
        content,
        note or "",
        strains or "",
        int(hot or 0),
        source_file or "",
        (json.dumps(raw, ensure_ascii=False)[:8000] if raw is not None else ""),
        zh.char_split(zh.normalize_for_search(title)),
        zh.char_split(zh.normalize_for_search(author)),
        zh.char_split(zh.normalize_for_search(content + " " + (note or "") + " " + title)),
    )
    _batch.append(row)
    if len(_batch) >= BATCH_SIZE:
        flush()


def load_json(path):
    with open(path, "r", encoding="utf-8") as fh:
        return json.load(fh)


def rel(path, root):
    return os.path.relpath(path, root).replace("\\", "/")


def walk_structured(node, path_titles, out, book, author_default="", depth=0):
    """通用递归展平：把层层嵌套的典籍结构拆成「标题路径 + 正文」的记录列表。"""
    if depth > 8:
        return
    heading_keys = ("title", "chapter", "subchapter", "type", "section")
    body_keys = ("paragraphs", "content", "abstract", "preface")
    if isinstance(node, dict):
        heads = []
        for k in heading_keys:
            v = node.get(k)
            if isinstance(v, str) and v.strip():
                heads.append(v.strip())
        cur_path = path_titles + heads
        bodies = []
        consumed = set()
        for k in body_keys:
            v = node.get(k)
            if isinstance(v, str) and v.strip():
                bodies.append(v.strip())
                consumed.add(k)
            elif isinstance(v, list) and v and all(isinstance(x, str) for x in v):
                text = "\n".join(x.strip() for x in v if x and x.strip())
                if text:
                    bodies.append(text)
                    consumed.add(k)
        if bodies:
            title = "·".join([p for p in cur_path if p])
            if len(title) > 120:
                title = title[-120:]
            out.append({
                "title": title or book,
                "author": (node.get("author") or author_default or ""),
                "content": "\n".join(bodies),
                "note": join_text(node.get("notes") or node.get("note") or ""),
            })
        for k, v in node.items():
            if k in heading_keys or k in consumed:
                continue
            if isinstance(v, (dict, list)):
                walk_structured(v, cur_path, out, book, author_default, depth + 1)
    elif isinstance(node, list):
        for item in node:
            walk_structured(item, path_titles, out, book, author_default, depth)


def add_structured_file(collection, genre, dynasty, path, root, book=None, author_default=""):
    """读取一个结构自由的 JSON 并展平入库。"""
    data = load_json(path)
    book = book or os.path.splitext(os.path.basename(path))[0]
    out = []
    walk_structured(data, [], out, book, author_default)
    src = rel(path, root)
    for rec in out:
        add(collection, book, genre, dynasty, rec["title"], rec["author"], rec["content"],
            rec["note"], "", 0, src, rec)
    return len(out)


# ---------------------------------------------------------------- 各数据集处理

DYN_MAP = {"tang": "唐", "song": "宋", "yuan": "元"}


def build_tangsong(root):
    """全唐诗 + 全宋诗（另挂热度 rank 与平仄 strains）。"""
    total = 0
    base = os.path.join(root, "全唐诗")
    files = [f for f in safe_listdir(base)
             if re.fullmatch(r"poet\.(tang|song)\.\d+\.json", f)]
    files.sort(key=lambda f: (f.split(".")[1], to_int(f.split(".")[2])))
    skipped = {"唐诗三百首.json", "唐诗补录.json"}  # 与「蒙学」重复，避免二次收录
    for fname in files:
        series, shard = fname.split(".")[1], fname.split(".")[2]
        tag = f"全唐诗" if series == "tang" else "全宋诗"
        collection = "全唐诗" if series == "tang" else "全宋诗"
        path = os.path.join(base, fname)
        rank_path = os.path.join(root, "rank", "poet", f"poet.{series}.rank.{shard}.json")
        strain_path = os.path.join(root, "strains", "json", f"poet.{series}.{shard}.json")
        rank = load_json(rank_path) if os.path.exists(rank_path) else []
        strains = load_json(strain_path) if os.path.exists(strain_path) else []
        id2strain = {}
        for item in strains:
            if isinstance(item, dict) and item.get("id"):
                id2strain[item["id"]] = join_text(item.get("strains"))
        records = load_json(path)
        src = rel(path, root)
        for idx, rec in enumerate(records):
            if not isinstance(rec, dict):
                continue
            hot = 0
            if idx < len(rank) and isinstance(rank[idx], dict):
                hot = to_int(rank[idx].get("baidu")) or to_int(rank[idx].get("so360"))
            add(collection, tag, "诗", DYN_MAP.get(series, ""),
                rec.get("title") or "", rec.get("author") or "",
                join_text(rec.get("paragraphs")), "",
                id2strain.get(rec.get("id") or "", ""), hot, src, rec)
        total += len(records)
        log(f"    全唐诗/全宋诗 分片 {shard:<7} {len(records):>6} 条（累计 {total}）")
    for name in skipped:
        p = os.path.join(base, name)
        if os.path.exists(p):
            log(f"    跳过 {name}（与「蒙学」内容重复）")
    return total


def build_songci(root):
    """宋词：以 ci.db 为主（含作者小传表），补入 JSON 分片中 ci.db 未收的条目。

    ci.db 与 JSON 分片为同一语料的两次整理，文本存在个别异文（如「郊禋」/「郊」），
    因此按「作者+词牌」分组后用序列相似度判定重复，避免简单文本比对漏判。
    """
    total = 0
    db_path = os.path.join(root, "宋词", "ci.db")
    groups = {}

    def clean(text):
        return re.sub(r"[^\u3400-\u9fff]", "", zh.to_simplified(text or ""))

    def is_dup(author, rhythmic, body):
        cands = groups.get((author.strip(), rhythmic.strip()))
        if not cands:
            return False
        matcher = difflib.SequenceMatcher(None, body, "")
        for cand in cands:
            matcher.set_seq2(cand)
            if matcher.quick_ratio() > 0.9 and matcher.ratio() > 0.85:
                return True
        return False

    if os.path.exists(db_path):
        con = sqlite3.connect("file:%s?mode=ro" % db_path.replace("\\", "/"), uri=True)
        cur = con.cursor()
        rows = cur.execute("SELECT value, rhythmic, author, content FROM ci").fetchall()
        src = rel(db_path, root)
        for value, rhythmic, author, content in rows:
            body = (content or "").strip()
            groups.setdefault(((author or "").strip(), (rhythmic or "").strip()),
                              []).append(clean(body))
            add("宋词", rhythmic or "宋词", "词", "宋", rhythmic or "", author or "", body,
                "", "", 0, src, {"value": value, "rhythmic": rhythmic,
                                 "author": author, "paragraphs": body})
        total += len(rows)
        log(f"    宋词/ci.db            {len(rows):>6} 条")
        try:
            authors = cur.execute("SELECT name, long_desc, short_desc FROM ciauthor").fetchall()
            asrc = rel(db_path, root) + "#ciauthor"
            for name, long_desc, short_desc in authors:
                text = (long_desc or short_desc or "").strip()
                add("作者小传", "宋词作者", "小传", "宋",
                    name or "", name or "", text, "", "", 0, asrc,
                    {"name": name, "long_desc": long_desc, "short_desc": short_desc})
            log(f"    宋词/ci.db 作者小传   {len(authors):>6} 条")
            total += len(authors)
        except sqlite3.Error:
            pass
        con.close()
    else:
        log("    警告：未找到 宋词/ci.db，改用 JSON 分片")

    extra = 0
    ci_dir = os.path.join(root, "宋词")
    for fname in safe_listdir(ci_dir):
        if not re.fullmatch(r"ci\.song\..*\.json", fname):
            continue
        path = os.path.join(ci_dir, fname)
        records = load_json(path)
        src = rel(path, root)
        for rec in records:
            if not isinstance(rec, dict):
                continue
            author = rec.get("author") or ""
            rhythmic = rec.get("rhythmic") or ""
            body = join_text(rec.get("paragraphs"))
            if is_dup(author, rhythmic, clean(body)):
                continue
            add("宋词", rhythmic or fname, "词", "宋", rhythmic or "", author, body,
                "", "", 0, src, rec)
            extra += 1
    log(f"    宋词/JSON 补充        {extra:>6} 条")
    return total + extra


def build_yuding(root):
    """御定全唐詩（繁体，900 卷）。"""
    base = os.path.join(root, "御定全唐詩", "json")
    if not os.path.isdir(base):
        log("    警告：未找到 御定全唐詩/json")
        return 0
    total = 0
    for fname in safe_listdir(base):
        if not fname.endswith(".json"):
            continue
        path = os.path.join(base, fname)
        records = load_json(path)
        src = rel(path, root)
        for rec in records if isinstance(records, list) else []:
            if not isinstance(rec, dict):
                continue
            note = " ".join(x for x in (join_text(rec.get("notes")), rec.get("biography") or "") if x)
            add("御定全唐詩", rec.get("volume") or fname, "诗", "唐",
                rec.get("title") or "", rec.get("author") or "",
                join_text(rec.get("paragraphs")), note, "", 0, src, rec)
            total += 1
    log(f"    御定全唐詩/json       {total:>6} 条")
    return total


def build_yuanqu(root):
    path = os.path.join(root, "元曲", "yuanqu.json")
    if not os.path.exists(path):
        log("    警告：未找到 元曲/yuanqu.json")
        return 0
    records = load_json(path)
    src = rel(path, root)
    for rec in records:
        add("元曲", "元曲", "曲", DYN_MAP.get(rec.get("dynasty") or "", "") or "元",
            rec.get("title") or "", rec.get("author") or "",
            join_text(rec.get("paragraphs")), "", "", 0, src, rec)
    log(f"    元曲                  {len(records):>6} 条")
    return len(records)


def build_wudai(root):
    """五代诗词：花间集（分卷多文件）+ 南唐二主词。"""
    total = 0
    hj = os.path.join(root, "五代诗词", "huajianji")
    if os.path.isdir(hj):
        for fname in safe_listdir(hj):
            if not fname.endswith(".json"):
                continue
            path = os.path.join(hj, fname)
            records = load_json(path)
            src = rel(path, root)
            book = os.path.splitext(fname)[0]
            for rec in records if isinstance(records, list) else []:
                if not isinstance(rec, dict):
                    continue
                add("五代诗词", book, "词", "五代",
                    rec.get("title") or rec.get("rhythmic") or "", rec.get("author") or "",
                    join_text(rec.get("paragraphs")), join_text(rec.get("notes")),
                    "", 0, src, rec)
                total += 1
    nt = os.path.join(root, "五代诗词", "nantang", "poetrys.json")
    if os.path.exists(nt):
        records = load_json(nt)
        src = rel(nt, root)
        for rec in records:
            add("五代诗词", "南唐二主词", "词", "五代",
                rec.get("title") or rec.get("rhythmic") or "", rec.get("author") or "",
                join_text(rec.get("paragraphs")), join_text(rec.get("notes")),
                "", 0, src, rec)
            total += 1
    # 南唐作者的说明文字（authors.json / intro.json）
    for sub, coll_book in (("authors.json", "南唐作者小传"), ("intro.json", "南唐词派小序")):
        p = os.path.join(root, "五代诗词", "nantang", sub)
        if not os.path.exists(p):
            continue
        data = load_json(p)
        src = rel(p, root)
        items = data if isinstance(data, list) else [data]
        for item in items:
            if not isinstance(item, dict):
                continue
            add("五代诗词", coll_book, "小传", "五代",
                item.get("name") or item.get("title") or "", item.get("name") or "",
                join_text(item.get("desc")), "", "", 0, src, item)
            total += 1
    log(f"    五代诗词              {total:>6} 条")
    return total


def build_shijing(root):
    path = os.path.join(root, "诗经", "shijing.json")
    if not os.path.exists(path):
        log("    警告：未找到 诗经/shijing.json")
        return 0
    records = load_json(path)
    src = rel(path, root)
    for rec in records:
        title = rec.get("title") or ""
        ctx = "·".join([x for x in (rec.get("chapter"), rec.get("section")) if x])
        add("诗经", ctx or "诗经", "诗", "先秦", title, "", join_text(rec.get("content")),
            ctx, "", 0, src, rec)
    log(f"    诗经                  {len(records):>6} 条")
    return len(records)


def build_chuci(root):
    path = os.path.join(root, "楚辞", "chuci.json")
    if not os.path.exists(path):
        log("    警告：未找到 楚辞/chuci.json")
        return 0
    records = load_json(path)
    src = rel(path, root)
    for rec in records:
        add("楚辞", rec.get("section") or "楚辞", "辞赋", "先秦",
            rec.get("title") or "", rec.get("author") or "",
            join_text(rec.get("content")), "", "", 0, src, rec)
    log(f"    楚辞                  {len(records):>6} 条")
    return len(records)


def build_lunyu(root):
    path = os.path.join(root, "论语", "lunyu.json")
    if not os.path.exists(path):
        log("    警告：未找到 论语/lunyu.json")
        return 0
    records = load_json(path)
    src = rel(path, root)
    for rec in records:
        add("论语", rec.get("chapter") or "论语", "典籍", "先秦",
            rec.get("chapter") or "", "孔子及弟子",
            join_text(rec.get("paragraphs")), "", "", 0, src, rec)
    log(f"    论语                  {len(records):>6} 条")
    return len(records)


def build_sishu(root):
    total = 0
    base = os.path.join(root, "四书五经")
    if not os.path.isdir(base):
        log("    警告：未找到 四书五经")
        return 0
    names = {"daxue.json": "大学", "zhongyong.json": "中庸", "mengzi.json": "孟子"}
    for fname, book in names.items():
        path = os.path.join(base, fname)
        if not os.path.exists(path):
            continue
        data = load_json(path)
        src = rel(path, root)
        out = []
        walk_structured(data, [book], out, book)
        for rec in out:
            add("四书五经", book, "典籍", "先秦", rec["title"], rec["author"],
                rec["content"], rec["note"], "", 0, src, rec)
            total += 1
    log(f"    四书五经              {total:>6} 条")
    return total


def build_mengxue(root):
    """蒙学：13 个文件结构差异极大，统一走通用递归展平。"""
    base = os.path.join(root, "蒙学")
    if not os.path.isdir(base):
        log("    警告：未找到 蒙学")
        return 0
    total = 0
    for fname in safe_listdir(base):
        if not fname.endswith(".json"):
            continue
        path = os.path.join(base, fname)
        try:
            n = add_structured_file("蒙学", "蒙学", "", path, root,
                                    book=os.path.splitext(fname)[0])
        except Exception as exc:
            log(f"    警告：{fname} 解析失败（{exc}）")
            continue
        total += n
        log(f"    蒙学/{fname:<28} {n:>5} 条")
    return total


def build_youmengying(root):
    """幽梦影（清·张潮）：原文 + 评语。"""
    path = os.path.join(root, "幽梦影", "youmengying.json")
    if not os.path.exists(path):
        log("    警告：未找到 幽梦影/youmengying.json")
        return 0
    records = load_json(path)
    src = rel(path, root)
    for i, rec in enumerate(records, 1):
        add("幽梦影", "幽梦影", "小品", "清", "幽梦影·第%d则" % i, "张潮",
            join_text(rec.get("content")), join_text(rec.get("comment")), "", 0, src, rec)
    log(f"    幽梦影                {len(records):>6} 条")
    return len(records)


def build_single(root, collection, book, genre, dynasty, relpath, mapping, author_default=""):
    path = os.path.join(root, relpath)
    if not os.path.exists(path):
        log(f"    警告：未找到 {relpath}")
        return 0
    data = load_json(path)
    records = data if isinstance(data, list) else [data]
    src = rel(path, root)
    n = 0
    for rec in records:
        if not isinstance(rec, dict):
            continue
        author = rec.get(mapping.get("author", "author")) or author_default
        note = join_text(rec.get(mapping["note"])) if mapping.get("note") else ""
        add(collection, book, genre, dynasty,
            rec.get(mapping.get("title", "title")) or "",
            author, join_text(rec.get(mapping.get("content", "content"))),
            note, "", 0, src, rec)
        n += 1
    log(f"    {collection:<18}{n:>6} 条")
    return n


def build_authors(root):
    """唐诗/宋诗作者小传。"""
    total = 0
    for relpath, book, dynasty in (
        ("全唐诗/authors.tang.json", "唐诗作者", "唐"),
        ("全唐诗/authors.song.json", "宋诗作者", "宋"),
        ("宋词/author.song.json", "宋词作者", "宋"),
    ):
        path = os.path.join(root, relpath.replace("/", os.sep))
        if not os.path.exists(path):
            continue
        data = load_json(path)
        items = data if isinstance(data, list) else [data]
        src = rel(path, root)
        for item in items:
            if not isinstance(item, dict):
                continue
            name = item.get("name") or ""
            desc = item.get("desc") or item.get("description") or item.get("short_description") or ""
            add("作者小传", book, "小传", dynasty, name, name, desc, "", "", 0, src, item)
            total += 1
    log(f"    作者小传              {total:>6} 条")
    return total


COLLECTION_ORDER = [
    ("全唐诗", build_tangsong),
    ("宋词", build_songci),
    ("御定全唐詩", build_yuding),
    ("元曲", build_yuanqu),
    ("五代诗词", build_wudai),
    ("诗经", build_shijing),
    ("楚辞", build_chuci),
    ("论语", build_lunyu),
    ("四书五经", build_sishu),
    ("蒙学", build_mengxue),
    ("纳兰性德", lambda r: build_single(r, "纳兰性德", "纳兰性德诗集", "诗词", "清",
                                     "纳兰性德/纳兰性德诗集.json",
                                     {"title": "title", "author": "author", "content": "para"})),
    ("曹操诗集", lambda r: build_single(r, "曹操诗集", "曹操诗集", "诗", "三国",
                                     "曹操诗集/caocao.json",
                                     {"title": "title", "content": "paragraphs"})),
    ("水墨唐诗", lambda r: build_single(r, "水墨唐诗", "水墨唐诗", "诗", "唐",
                                     "水墨唐诗/shuimotangshi.json",
                                     {"title": "title", "author": "author",
                                      "content": "paragraphs", "note": "prologue"})),
    ("幽梦影", build_youmengying),
    ("作者小传", build_authors),
]


def main():
    global _conn
    parser = argparse.ArgumentParser(description="构建 chinese-poetry 统一检索索引")
    parser.add_argument("--data-root", default=os.environ.get("POETRY_DATA_ROOT", DEFAULT_DATA_ROOT))
    parser.add_argument("--out", default=os.path.join(APP_DIR, DB_NAME))
    parser.add_argument("--keep-building", action="store_true", help="保留临时构建文件")
    args = parser.parse_args()

    root = args.data_root
    if not os.path.isdir(root):
        log(f"[错误] 数据集目录不存在：{root}")
        log("请用 --data-root 指定 chinese-poetry 的安装路径。")
        sys.exit(2)

    out = args.out
    building = out + ".building"
    for p in (building, building + "-journal", building + "-wal", building + "-shm"):
        if os.path.exists(p):
            os.remove(p)

    log("=" * 62)
    log("  诗词总集 · 索引构建")
    log(f"  数据目录：{root}")
    root_abs, app_abs = os.path.abspath(root), os.path.abspath(APP_DIR)
    if app_abs == root_abs or app_abs.startswith(root_abs + os.sep):
        log(f"  应用目录：{app_abs}（位于数据集内部，构建时会自动排除）")
    else:
        log(f"  应用目录：{app_abs}")
    log(f"  输出文件：{out}")
    log("=" * 62)

    t0 = time.time()
    _conn = sqlite3.connect(building)
    _conn.executescript(SCHEMA)
    _conn.execute("PRAGMA journal_mode=OFF")
    _conn.execute("PRAGMA synchronous=OFF")
    _conn.execute("PRAGMA cache_size=-160000")

    counts = {}
    for idx, (name, fn) in enumerate(COLLECTION_ORDER, 1):
        log(f"[{idx}/{len(COLLECTION_ORDER)}] 正在解析 {name} …")
        try:
            n = fn(root)
        except Exception:
            log(f"    [警告] {name} 解析中断，已跳过：")
            log("    " + traceback.format_exc(limit=2).replace("\n", "\n    "))
            n = 0
        flush()
        counts[name] = n

    log("[汇总] 正在写入主表记录 …")
    flush()
    total_rows = _conn.execute("SELECT COUNT(*) FROM poems").fetchone()[0]

    log("[索引] 正在构建 FTS5 全文索引 …")
    t_fts = time.time()
    _conn.execute("INSERT INTO poems_fts (rowid, title_norm, author_norm, body_norm)"
                  " SELECT id, title_norm, author_norm, body_norm FROM poems")
    _conn.execute("INSERT INTO poems_fts (poems_fts) VALUES('optimize')")
    log(f"[索引] 完成，用时 {time.time() - t_fts:.1f} 秒")

    log("[索引] 正在建立辅助索引 …")
    _conn.execute("CREATE INDEX idx_poems_collection ON poems(collection)")
    _conn.execute("CREATE INDEX idx_poems_author ON poems(author)")
    _conn.execute("CREATE INDEX idx_poems_dynasty ON poems(dynasty)")

    meta = {
        "built_at": time.strftime("%Y-%m-%d %H:%M:%S"),
        "data_root": root,
        "counts": counts,
        "total": total_rows,
        "elapsed": round(time.time() - t0, 1),
        "version": 1,
    }
    _conn.executemany("INSERT INTO meta (k, v) VALUES (?,?)",
                      [(k, json.dumps(v, ensure_ascii=False) if not isinstance(v, str) else v)
                       for k, v in meta.items()])
    _conn.commit()

    # 收集页面需要的筛选维度
    coll_rows = []
    try:
        coll_rows = _conn.execute(
            "SELECT collection, COUNT(*) FROM poems GROUP BY collection"
            " ORDER BY COUNT(*) DESC").fetchall()
        rows = _conn.execute(
            "SELECT collection, genre, dynasty, COUNT(*) FROM poems"
            " GROUP BY collection, genre, dynasty ORDER BY COUNT(*) DESC").fetchall()
        _conn.executemany("INSERT INTO meta (k, v) VALUES (?,?)",
                          [("facets", json.dumps(rows, ensure_ascii=False)),
                           ("collections", json.dumps(coll_rows, ensure_ascii=False))])
        _conn.commit()
    except sqlite3.Error:
        pass

    # 自检：确认没有把应用自身目录内的文件当成语料写入索引
    try:
        leak = _conn.execute("SELECT COUNT(*) FROM poems WHERE source_file LIKE ?",
                            ("%" + os.path.basename(APP_DIR) + "%",)).fetchone()[0]
        log(f"[自检] 来源于应用目录的记录：{leak} 条（应为 0）")
    except sqlite3.Error:
        pass

    _conn.execute("PRAGMA optimize")
    _conn.close()

    if os.path.exists(out):
        os.remove(out)
    os.replace(building, out)
    try:
        size_mb = os.path.getsize(out) / 1024 / 1024
    except OSError:
        size_mb = 0

    log("=" * 62)
    log("  构建完成 · 各集条数统计")
    log("=" * 62)
    log(f"  {'集子':<16}{'条数':>10}")
    log("  " + "-" * 30)
    for name, n in coll_rows:
        log(f"  {name:<16}{n:>10,}")
    log("  " + "-" * 30)
    log(f"  {'合计':<16}{total_rows:>10,}")
    log("=" * 62)
    log(f"  索引文件：{out}（{size_mb:.1f} MB）")
    log(f"  总耗时：{time.time() - t0:.1f} 秒")
    log("  下一步：双击 start.bat，或运行 python server.py")


if __name__ == "__main__":
    main()
