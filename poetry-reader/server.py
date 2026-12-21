# -*- coding: utf-8 -*-
"""server.py —— 诗词总集本地 Web 服务（仅标准库）

启动：
    python server.py                # 默认 http://127.0.0.1:8765
    python server.py --port 9000 --no-browser

接口：
    GET /api/stats                      统计信息（总条数、各集条数、构建时间）
    GET /api/search?q=&collections=&author=&dynasty=&genre=&sort=&page=&size=
    GET /api/poem?id=                   单条详情（含原始字段 JSON）
    GET /api/authors?q=                 作者候选
    GET /                               单页前端 index.html
"""

import argparse
import json
import os
import socket
import sqlite3
import sys
import threading
import time
import urllib.parse
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import zhconv_lite as zh

APP_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(APP_DIR, "poetry.db")
DEFAULT_PORT = 8765
MAX_PAGE_SIZE = 100

_local = threading.local()


# ------------------------------------------------------------------ 数据库

def conn():
    c = getattr(_local, "conn", None)
    if c is None:
        c = connect_db()
        _local.conn = c
    return c


def connect_db():
    if not os.path.exists(DB_PATH):
        raise RuntimeError("未找到索引文件 poetry.db，请先运行 build_index.py 构建索引")
    c = sqlite3.connect("file:%s?mode=ro" % DB_PATH.replace("\\", "/"), uri=True,
                        check_same_thread=False)
    c.row_factory = sqlite3.Row
    c.execute("PRAGMA query_only=1")
    c.execute("PRAGMA cache_size=-80000")
    return c


def read_meta():
    meta = {"total": 0, "collections": [], "facets": [], "built_at": "", "data_root": ""}
    c = connect_db()
    try:
        for k, v in c.execute("SELECT k, v FROM meta"):
            if k in ("collections", "facets"):
                try:
                    meta[k] = json.loads(v)
                except Exception:
                    pass
            elif k == "total":
                meta["total"] = int(v)
            else:
                meta[k] = v
        meta["db_size_mb"] = round(os.path.getsize(DB_PATH) / 1048576, 1)
    finally:
        c.close()
    return meta


# ------------------------------------------------------------------ 检索

def _char_map(text):
    """构造「归一化文字 -> 原文位置」的映射，用于在原文中定位命中的字。"""
    norm_chars, idx_map = [], []
    for i, ch in enumerate(text):
        n = zh.to_simplified(ch)
        if not n or ch.isspace():
            continue
        if ch in "，。、；：？！“”‘’（）《》〈〉【】〔〕…—～·,.;:?!\"'()[]{}<>-_/\\|":
            continue
        for c in n:
            norm_chars.append(c)
            idx_map.append(i)
    return "".join(norm_chars), idx_map


def make_snippet(text, terms, width=96):
    """返回 {before, hit, after}，命中词在原文中高亮（繁简、标点差异均可对齐）。"""
    text = (text or "").replace("\r", "")
    if not text:
        return {"before": "", "hit": "", "after": ""}
    flat = text.replace("\n", " ")
    norm, idx_map = _char_map(text)
    pos = -1
    hit_len = 0
    for term in terms:
        if not term:
            continue
        p = norm.find(term)
        if p >= 0:
            pos, hit_len = p, len(term)
            break
    if pos < 0:
        body = flat[:width]
        return {"before": body, "hit": "", "after": "…" if len(flat) > width else ""}
    start = idx_map[pos]
    end = idx_map[min(pos + hit_len - 1, len(idx_map) - 1)] + 1
    left_start = max(0, start - width // 2)
    right_end = min(len(text), end + width // 2)
    before = text[left_start:start].replace("\n", " ")
    hit = text[start:end].replace("\n", " ")
    after = text[end:right_end].replace("\n", " ")
    if left_start > 0:
        before = "…" + before
    if right_end < len(text):
        after = after + "…"
    return {"before": before, "hit": hit, "after": after}


def build_match(terms):
    """把关键词列表转成 FTS5 查询串：每个关键词按字切分做短语匹配，多词 AND。"""
    parts = []
    for term in terms:
        chars = [c for c in (term or "").strip() if not c.isspace()]
        if not chars:
            continue
        parts.append('"%s"' % " ".join(chars).replace('"', '""'))
    return " AND ".join(parts)


def parse_filters(params):
    where, args = [], []
    for key, column in (("collections", "p.collection"), ("dynasty", "p.dynasty"),
                        ("genre", "p.genre")):
        raw = params.get(key, "")
        values = [v.strip() for v in raw.split(",") if v.strip()]
        if values:
            where.append("%s IN (%s)" % (column, ",".join("?" * len(values))))
            args.extend(values)
    author = (params.get("author", "") or "").strip()
    if author:
        where.append("p.author LIKE ?")
        args.append("%" + author + "%")
    return where, args


SORTS = {
    "rel": None,
    "hot": "p.hot DESC, p.id ASC",
    "dynasty": "p.dynasty ASC, p.author ASC, p.id ASC",
    "author": "p.author ASC, p.id ASC",
    "title": "p.title ASC, p.id ASC",
}


def do_search(params):
    t0 = time.time()
    q = (params.get("q", "") or "").strip()
    def _int(v, d):
        try:
            return int(v)
        except (TypeError, ValueError):
            return d

    page = max(1, _int(params.get("page", "1") or 1, 1))
    size = min(MAX_PAGE_SIZE, max(1, _int(params.get("size", "20") or 20, 20)))
    sort = params.get("sort", "rel") or "rel"
    if sort not in SORTS:
        sort = "rel"
    where, args = parse_filters(params)
    where_sql = (" AND " + " AND ".join(where)) if where else ""
    c = conn()

    terms = zh.split_terms(q) if q else []
    items, total = [], 0
    SELECT_COLS = ("SELECT p.id, p.collection, p.book, p.genre, p.dynasty, p.title,"
                   " p.author, p.content, p.note, p.strains, p.hot, p.source_file")
    if terms:
        match = build_match(terms)
        order = SORTS[sort] or "bm25(poems_fts, 8.0, 4.0, 1.0) ASC, p.id ASC"
        # 用 IN 子查询统计：先由 FTS 取出命中 rowid，再用主表索引过滤，比 JOIN 全量排序快两个数量级
        total = c.execute(
            "SELECT COUNT(*) FROM poems p WHERE p.id IN"
            " (SELECT rowid FROM poems_fts WHERE poems_fts MATCH ?)" + where_sql,
            [match] + args).fetchone()[0]
        rows = []
        used_candidates = False
        if sort == "rel" and total > 4000:
            # 命中量很大时先只取相关度靠前的候选，再回表筛选，避免对全量命中做 join 排序
            cap = min(total, max(3000, page * size * 10))
            while True:
                rows = c.execute(
                    SELECT_COLS +
                    " FROM (SELECT rowid AS rid, bm25(poems_fts, 8.0, 4.0, 1.0) AS score"
                    " FROM poems_fts WHERE poems_fts MATCH ? ORDER BY score LIMIT ?) f"
                    " JOIN poems p ON p.id = f.rid WHERE 1=1" + where_sql +
                    " ORDER BY f.score LIMIT ? OFFSET ?",
                    [match, cap] + args + [size, (page - 1) * size]).fetchall()
                if rows or cap >= total:
                    break
                cap = min(total, cap * 4)
            used_candidates = True
        if not used_candidates:
            rows = c.execute(
                SELECT_COLS +
                " FROM poems_fts JOIN poems p ON p.id = poems_fts.rowid"
                " WHERE poems_fts MATCH ?" + where_sql +
                " ORDER BY %s LIMIT ? OFFSET ?" % order,
                [match] + args + [size, (page - 1) * size]).fetchall()
    else:
        order = SORTS[sort] or "p.id ASC"
        total = c.execute("SELECT COUNT(*) FROM poems p WHERE 1=1" + where_sql,
                          args).fetchone()[0]
        rows = c.execute(
            SELECT_COLS +
            " FROM poems p WHERE 1=1" + where_sql +
            " ORDER BY %s LIMIT ? OFFSET ?" % order,
            args + [size, (page - 1) * size]).fetchall()

    for row in rows:
        d = dict(row)
        d["snippet"] = make_snippet(d.get("content") or "", terms)
        d["length"] = len((d.get("content") or "").replace("\n", ""))
        d["content"] = None
        items.append(d)

    return {
        "query": {"q": q, "terms": terms, "sort": sort, "page": page, "size": size,
                  "collections": params.get("collections", ""),
                  "author": params.get("author", ""),
                  "dynasty": params.get("dynasty", ""),
                  "genre": params.get("genre", "")},
        "total": total,
        "pages": max(1, (total + size - 1) // size),
        "items": items,
        "elapsed_ms": round((time.time() - t0) * 1000, 1),
    }


def do_poem(pid):
    c = conn()
    row = c.execute("SELECT * FROM poems WHERE id = ?", (pid,)).fetchone()
    if row is None:
        return None
    d = dict(row)
    for k in ("title_norm", "author_norm", "body_norm"):
        d.pop(k, None)
    d["length"] = len((d.get("content") or "").replace("\n", ""))
    try:
        d["raw"] = json.loads(d.get("raw_json") or "{}")
    except Exception:
        d["raw"] = d.get("raw_json") or ""
    return d


def do_authors(prefix, limit=20):
    c = conn()
    prefix = (prefix or "").strip()
    if prefix:
        rows = c.execute(
            "SELECT author, COUNT(*) AS n FROM poems WHERE author LIKE ?"
            " GROUP BY author ORDER BY n DESC LIMIT ?", ("%" + prefix + "%", limit)).fetchall()
    else:
        rows = c.execute("SELECT author, COUNT(*) AS n FROM poems WHERE author <> ''"
                         " GROUP BY author ORDER BY n DESC LIMIT ?", (limit,)).fetchall()
    return [{"name": r["author"], "count": r["n"]} for r in rows]


# ------------------------------------------------------------------ HTTP

class Handler(BaseHTTPRequestHandler):
    server_version = "PoetryReader/1.0"
    protocol_version = "HTTP/1.1"

    def log_message(self, fmt, *args):
        sys.stdout.write("  %s %s\n" % (self.command, self.path))
        sys.stdout.flush()

    def _json(self, payload, status=200):
        body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def _file(self, relname, ctype):
        path = os.path.normpath(os.path.join(APP_DIR, relname))
        try:
            inside = os.path.commonpath([APP_DIR, path]) == APP_DIR
        except ValueError:
            inside = False
        if not inside or not os.path.isfile(path):
            self._json({"error": "not found"}, 404)
            return
        with open(path, "rb") as fh:
            body = fh.read()
        self.send_response(200)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-cache")
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        try:
            parsed = urllib.parse.urlparse(self.path)
            route = parsed.path
            params = {k: v[0] for k, v in urllib.parse.parse_qs(parsed.query).items()}
            if route in ("/", "/index.html"):
                self._file("index.html", "text/html; charset=utf-8")
            elif route == "/api/stats":
                self._json(STATS)
            elif route == "/api/search":
                self._json(do_search(params))
            elif route == "/api/poem":
                try:
                    pid = int(params.get("id", "0") or 0)
                except (TypeError, ValueError):
                    self._json({"error": "id 必须为整数"}, 400)
                    return
                data = do_poem(pid)
                if data is None:
                    self._json({"error": "记录不存在"}, 404)
                else:
                    self._json(data)
            elif route == "/api/authors":
                self._json({"items": do_authors(params.get("q", ""))})
            elif route.startswith("/vendor/"):
                ext = os.path.splitext(route)[1].lower()
                ctypes = {
                    ".js": "application/javascript; charset=utf-8",
                    ".mjs": "application/javascript; charset=utf-8",
                    ".css": "text/css; charset=utf-8",
                    ".json": "application/json; charset=utf-8",
                    ".woff2": "font/woff2",
                    ".woff": "font/woff",
                    ".png": "image/png",
                    ".svg": "image/svg+xml",
                }
                if ext in ctypes:
                    self._file(route.lstrip("/"), ctypes[ext])
                else:
                    self._json({"error": "not found"}, 404)
            elif route == "/favicon.ico":
                self.send_response(204)
                self.send_header("Content-Length", "0")
                self.end_headers()
            else:
                self._json({"error": "未知接口"}, 404)
        except BrokenPipeError:
            pass
        except Exception as exc:
            try:
                print("[server-error] %s: %s" % (type(exc).__name__, exc))
                self._json({"error": "服务内部错误"}, 500)
            except Exception:
                pass

    def do_HEAD(self):
        self.do_GET()


STATS = {}


def pick_port(base):
    for port in range(base, base + 20):
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
            s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
            try:
                s.bind(("127.0.0.1", port))
                return port
            except OSError:
                continue
    raise RuntimeError("端口 %d-%d 均被占用" % (base, base + 19))


def main():
    global STATS
    parser = argparse.ArgumentParser(description="诗词总集本地 Web 服务")
    parser.add_argument("--port", type=int, default=DEFAULT_PORT)
    parser.add_argument("--no-browser", action="store_true")
    args = parser.parse_args()

    if not os.path.exists(DB_PATH):
        print("[错误] 未找到索引文件：%s" % DB_PATH)
        print("       请先运行 python build_index.py 构建索引。")
        sys.exit(2)

    STATS = read_meta()
    port = pick_port(args.port)
    url = "http://127.0.0.1:%d/" % port
    httpd = ThreadingHTTPServer(("127.0.0.1", port), Handler)
    httpd.daemon_threads = True

    print("=" * 56)
    print("  诗词总集 · 离线查询服务已启动")
    print("  地址：%s" % url)
    print("  数据：%s 条 / %s MB" % (format(STATS.get("total", 0), ","),
                                    STATS.get("db_size_mb", 0)))
    print("  关闭本窗口即停止服务（Ctrl+C 亦可）")
    print("=" * 56)
    sys.stdout.flush()

    if not args.no_browser:
        threading.Timer(0.8, lambda: webbrowser.open(url)).start()
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        print("\n已停止服务。")
    finally:
        httpd.server_close()


if __name__ == "__main__":
    main()
