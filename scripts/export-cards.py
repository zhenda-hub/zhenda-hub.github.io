#!/usr/bin/env python3
"""把文章里的 quotecard 台词渲染成小红书卡片图（1080×1440，3:4）。

用法：
    python scripts/export-cards.py                      # 默认 lol-cn-lines
    python scripts/export-cards.py --post games/lol-cn-lines
    python scripts/export-cards.py --post life/pc-rebuild --cover-only

做法：
  1. 解析 index.md 里的 {{< quotecard >}} 块（标题 / 中文 / 英文 / 判词）
  2. 生成一份 1080×1440 的卡片 HTML
  3. 用本机 Chrome 逐屏截图，输出 PNG 到 cards/<分类-slug>/（git 跟踪，public/ 被 ignore）

依赖：本机 Chrome、requests、websocket-client、python -m http.server（脚本自己起）
"""

from __future__ import annotations

import argparse
import base64
import json
import re
import shutil
import socket
import subprocess
import sys
import time
import urllib.request
from pathlib import Path

import websocket

REPO = Path(__file__).resolve().parent.parent
CHROME = r"C:\Program Files\Google\Chrome\Application\chrome.exe"
CARD_W, CARD_H = 1080, 1440

# ---------------- 配色（15 套，对应 cards/_palettes 里的候选 A–O）----------------
# 从候选板 PNG 上采样 + 手调；改这里就能改配色。缺的键由 bg/fg 自动混出来。
PALETTES = {
    "A": dict(bg="#faf9f7", fg="#3f3830", fg2="#5b5248", muted="#8f8474", faint="#c0b49f", rule="#e3dbcc", acc="#b07d18"),
    "B": dict(bg="#f6ecd9", fg="#2a2118", acc="#a8763a"),
    "C": dict(bg="#ecebe6", fg="#1d1d1b", acc="#a97c2f"),
    "D": dict(bg="#141414", fg="#f4f1e8", acc="#149ec6"),
    "E": dict(bg="#16211c", fg="#eef2ec", acc="#16a3cb"),
    "F": dict(bg="#f7f2e6", fg="#241f1a", acc="#b3482e"),
    "G": dict(bg="#1b2a3a", fg="#eef1f6", acc="#d8b26a"),
    "H": dict(bg="#b4472f", fg="#f9efe6", acc="#f2dcc0"),
    "I": dict(bg="#e8c86a", fg="#1a1a18", acc="#b4472f"),
    "J": dict(bg="#2f3a42", fg="#e9f1f4", acc="#2facd8"),
    "K": dict(bg="#e7e3d7", fg="#20241c", acc="#b08a4a"),
    "L": dict(bg="#f1e6d9", fg="#2a2018", acc="#a9714b"),
    "M": dict(bg="#101a26", fg="#eaf0f6", acc="#e07a4f"),
    "N": dict(bg="#efe7ee", fg="#2b1f2e", acc="#c98a5e"),
    "O": dict(bg="#0f4d47", fg="#e8f4f0", acc="#e2c98a"),
}


def _mix(a: str, b: str, t: float) -> str:
    ca = [int(a[i:i + 2], 16) for i in (1, 3, 5)]
    cb = [int(b[i:i + 2], 16) for i in (1, 3, 5)]
    return "#%02x%02x%02x" % tuple(round(x + (y - x) * t) for x, y in zip(ca, cb))


def palette_vars(p: dict) -> dict:
    """次级色系一律从 bg/fg 混，保证明暗两套都不会次生色跑偏。"""
    bg, fg = p["bg"], p["fg"]
    return {
        "bg": bg, "fg": fg, "accent": p["acc"],
        "fg2": p.get("fg2") or _mix(bg, fg, 0.62),
        "muted": p.get("muted") or _mix(bg, fg, 0.45),
        "faint": p.get("faint") or _mix(bg, fg, 0.25),
        "rule": p.get("rule") or _mix(bg, fg, 0.14),
    }


def css_for(p: dict) -> str:
    s = CSS
    for k, v in palette_vars(p).items():
        s = s.replace(f"__{k.upper()}__", v)
    return s

# ---------------- 解析 ----------------

QUOTE_RE = re.compile(
    r'\{\{<\s*quotecard\s+"([^"]+)"\s+"([^"]*)"\s+"([^"]*)"\s*>\}\}(.*?)\{\{<\s*/quotecard\s*>\}\}',
    re.S,
)


def clean_en(s: str) -> str:
    """弯撇号在衬线体里按全角排，卡片里一律换回直撇号。"""
    return s.replace("\u2019", "'").replace("\u02bc", "'").replace("\u2018", "'")


def parse_post(md_path: Path) -> tuple[dict, list[dict]]:
    text = md_path.read_text(encoding="utf-8")

    fm = {}
    m = re.match(r"\+\+\+(.*?)\+\+\+", text, re.S)
    if m:
        for line in m.group(1).splitlines():
            kv = re.match(r"\s*(\w+)\s*=\s*(.+)", line)
            if kv:
                fm[kv.group(1)] = kv.group(2).strip().strip("'\"")

    cards = []
    for slug, alt, title, body in QUOTE_RE.findall(text):
        zh_lines, en_lines, note_lines = [], [], []
        for raw in body.splitlines():
            line = raw.strip()
            if not line:
                continue
            if line.startswith(">"):
                content = line.lstrip(">").strip()
                if not content:
                    continue
                if content.startswith("*") and content.endswith("*"):
                    en_lines.append(clean_en(content.strip("*").strip()))
                else:
                    zh_lines.append(content)
            elif not zh_lines and not en_lines:
                continue
            else:
                note_lines.append(line)

        cards.append(
            {
                "slug": slug,
                "alt": alt,
                "title": title,
                "no": title.split("·")[0].strip() if "·" in title else "",
                "name": title.split("·")[1].strip() if title.count("·") >= 1 else alt,
                "role": title.split("·")[2].strip() if title.count("·") >= 2 else "",
                "zh": "\n".join(zh_lines),
                "en": "\n".join(en_lines),
                "note": " ".join(note_lines),
            }
        )
    return fm, cards


# ---------------- HTML ----------------

CSS = """
:root{--bg:__BG__;--fg:__FG__;--fg2:__FG2__;--muted:__MUTED__;--faint:__FAINT__;--rule:__RULE__;--accent:__ACCENT__;}
* { margin:0; padding:0; box-sizing:border-box; }
body { background:#dcdcdc; font-family:"Noto Serif SC","Source Han Serif SC","Songti SC","SimSun",serif; }
.card { width:1080px; height:1440px; background:var(--bg); position:relative; overflow:hidden;
        color:var(--fg); display:flex; flex-direction:column; padding:96px 90px 84px; }
.card + .card { margin-top:40px; }
.top { display:flex; justify-content:space-between; align-items:baseline;
       font-family:Georgia,"Times New Roman",serif; font-size:31px; letter-spacing:.14em;
       color:var(--muted); margin-bottom:58px; }
.cover { justify-content:space-between; }
.cover__mid { margin-top:150px; }
.cover__kicker { font-size:32px; letter-spacing:.18em; color:var(--accent); margin-bottom:54px; }
.cover__title { font-size:96px; line-height:1.3; font-weight:700; }
.cover__title em { font-style:normal; color:var(--accent); }
.cover__rule { width:132px; height:3px; background:var(--accent); margin:58px 0 42px; }
.cover__sub { font-size:37px; line-height:1.8; color:var(--fg2); }
.cover__foot { font-size:28px; letter-spacing:.12em; color:var(--muted);
               font-family:Georgia,serif; display:flex; justify-content:space-between; }
.head { display:flex; align-items:center; gap:40px; }
.head img { width:232px; height:232px; border-radius:128px; object-fit:cover;
            object-position:top center; filter:saturate(.92); }
.head__meta { display:flex; flex-direction:column; gap:16px; }
.head__no { font-family:Georgia,serif; font-size:88px; line-height:1; color:var(--faint); }
.head__name { font-size:46px; font-weight:700; letter-spacing:.04em; }
.head__title { font-size:32px; color:var(--muted); letter-spacing:.08em; }
.quote { flex:1; display:flex; flex-direction:column; justify-content:center; }
.quote__zh { font-size:68px; line-height:1.62; font-weight:600; white-space:pre-line; }
.quote__en { margin-top:48px; font-size:43px; line-height:1.62; color:var(--muted);
             font-style:italic; white-space:pre-line; }
.note { margin-top:auto; margin-bottom:96px; }
.note__rule { width:100%; height:1px; background:var(--rule); margin-bottom:38px; }
.note__text { font-size:38px; line-height:1.72; color:var(--fg2); }
.note__text b { color:var(--accent); font-weight:600; }

/* ---------- 散文模式：小标题 / 要点 / 图卡 ---------- */
.pbody { flex:1; display:flex; flex-direction:column; justify-content:center; }
.sec__title { font-size:62px; line-height:1.42; font-weight:700; letter-spacing:.01em; }
.sec__rule { width:110px; height:3px; background:var(--accent); margin:38px 0 46px; }
.sec__body { font-size:44px; line-height:1.78; color:var(--fg2); }
.sec__body b { color:var(--accent); font-weight:600; }
.items { display:flex; flex-direction:column; gap:34px; }
.items .it { display:flex; gap:26px; align-items:baseline; }
.items .it__no { font-family:Georgia,serif; font-size:38px; color:var(--accent); min-width:46px; }
.items .it__tx { font-size:39px; line-height:1.66; color:var(--fg2); }
.items .it__tx b { color:var(--fg); font-weight:700; }
.fig { flex:1; display:flex; flex-direction:column; justify-content:center; align-items:center; gap:44px; }
.fig img { width:900px; max-height:760px; object-fit:contain; border-radius:14px;
           box-shadow:0 26px 70px -40px rgba(63,56,48,.55); }
.fig__cap { font-size:36px; line-height:1.66; color:var(--fg2); text-align:center; max-width:880px; }

/* ---------- 封面主图 / 三图并排 ---------- */
.cover--hero .cover__hero { width:100%; height:520px; object-fit:cover; object-position:center 30%;
                            border-radius:16px; margin-bottom:56px; display:block; }
.cover--hero .cover__mid { margin-top:0; flex:1; display:flex; flex-direction:column; justify-content:center; }
.cover--hero .cover__title { font-size:84px; }
.cover--hero .cover__title .kw { display:block; font-size:112px; line-height:1.18; letter-spacing:-.01em; }
.cover--hero .cover__sub { font-size:33px; }
.figgrid { display:grid; grid-template-columns:repeat(2,1fr); gap:24px; }
.figgrid img { width:100%; height:820px; object-fit:cover; object-position:top center; border-radius:12px; display:block; }
.figgrid--one { grid-template-columns:1fr; }
.figgrid--one img { height:700px; }
.figgrid--three { grid-template-columns:repeat(3,1fr); }
.figgrid--three img { height:620px; }
.figgrid__cap { margin-top:34px; font-size:30px; line-height:1.6; color:var(--muted); letter-spacing:.04em; }

/* 数字一律等高：Georgia 是老式数字，3/5/7/9 会掉到基线以下。
   任何带数字的元素都要用下面的字体栈 + lnum，不要再写 Georgia 在前。 */
.head__no, .items .it__no, .cover__foot, .figgrid__cap,
.cover__title, .kw, .sec__body, .items .it__tx, .top span + span {
  font-family:"Noto Serif SC Variable","Noto Serif SC","Songti SC","SimSun",serif;
  font-variant-numeric:lining-nums; font-feature-settings:"lnum" 1;
}
/* Noto Serif SC 把汉字画到基线以下 0.12em，数字却在基线上：
   同号时数字底边比汉字高 0.071em、顶边又低 0.09em，看上去就是“陷进去”。
   正文只需底边对齐；大标题还要把高度补上（数字天然只有汉字的 83%）。 */
/* 数字/字母不位移、不缩放：坐在自己的基线上（底边天然比汉字高 ~8px@112px）。
   之前为「底边对齐」往下压 8px，反而看着像掉出去了 —— 不要再压。 */
.lat { }
"""


def esc(s: str) -> str:
    return (
        s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
    )


def bold_gold(s: str) -> str:
    """把 markdown 的 **xxx** 变成金色强调。"""
    return re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", esc(s))


LAT_RE = re.compile(r"([A-Za-z0-9][A-Za-z0-9 .:/@_-]*[A-Za-z0-9]|[A-Za-z0-9])")


def _wrap_lat(seg: str) -> str:
    """包 ASCII 字母数字；实体（&amp; / &#39;）不动。"""
    pat = r"&[A-Za-z#0-9]+;|" + LAT_RE.pattern
    return re.sub(pat, lambda m: m.group(0) if m.group(0).startswith("&")
                  else f'<span class="lat">{m.group(0)}</span>', seg)


def lat_fix(html: str) -> str:
    """把正文里的 ASCII 字母数字串包进 .lat，抬回视觉基线。style/标签不动。"""
    out = []
    for m in re.finditer(r"(<style>.*?</style>)|(<[^>]+>)|([^<]+)", html, re.S):
        seg = m.group(3)
        out.append(m.group(0) if seg is None else _wrap_lat(seg))
    return "".join(out)


def build_html(fm: dict, cards: list[dict], title: str, kicker: str, total: int) -> str:
    out = [
        '<!doctype html><html lang="zh-CN"><head><meta charset="utf-8"><title>cards</title>',
        f"<style>{CSS}</style></head><body>",
    ]
    # 封面
    out.append(
        f"""<section class="card cover">
  <div class="top"><span>Starmap &amp; Dust</span><span>{esc(kicker)}</span></div>
  <div class="cover__mid">
    <div class="cover__kicker">{esc(kicker)}</div>
    <div class="cover__title">{title}</div>
    <div class="cover__rule"></div>
    <div class="cover__sub">{esc(fm.get('description', ''))}</div>
  </div>
  <div class="cover__foot"><span>中英对照</span></div>
</section>"""
    )
    for i, c in enumerate(cards, start=1):
        out.append(
            f"""<section class="card">
  <div class="top"><span>{esc(kicker)}</span><span></span></div>
  <div class="head">
    <img src="/cards-src/{c['slug']}.jpg" alt="{esc(c['alt'])}">
    <div class="head__meta">
      <div class="head__no">{esc(c['no'])}</div>
      <div class="head__name">{esc(c['name'])}</div>
      <div class="head__title">{esc(c['role'])}</div>
    </div>
  </div>
  <div class="quote">
    <div class="quote__zh">{esc(c['zh'])}</div>
    <div class="quote__en">{esc(c['en'])}</div>
  </div>
  <div class="note">
    <div class="note__rule"></div>
    <div class="note__text">{bold_gold(c['note'])}</div>
  </div>
</section>"""
        )
    out.append("</body></html>")
    return "\n".join(out)


# ---------------- 截图 ----------------

def free_port() -> int:
    s = socket.socket()
    s.bind(("127.0.0.1", 0))
    p = s.getsockname()[1]
    s.close()
    return p


def shot(out_dir: Path, cdp_port: int, http_port: int) -> list[Path]:
    proc = subprocess.Popen(
        [
            CHROME, "--headless=new", "--disable-gpu", "--hide-scrollbars",
            f"--remote-debugging-port={cdp_port}", "--remote-allow-origins=*",
            f"--user-data-dir={Path.home() / '.cache' / 'cards-chrome'}",
            "about:blank",
        ],
        stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
    )
    try:
        for _ in range(40):
            try:
                targets = json.load(urllib.request.urlopen(f"http://127.0.0.1:{cdp_port}/json/list"))
                if targets:
                    break
            except Exception:
                time.sleep(0.5)
        ws = websocket.create_connection(
            [t for t in targets if t["type"] == "page"][0]["webSocketDebuggerUrl"],
            timeout=90, suppress_origin=True, max_size=120 * 1024 * 1024,
        )

        seq = [0]

        def cdp(method, params=None):
            seq[0] += 1
            ws.send(json.dumps({"id": seq[0], "method": method, "params": params or {}}))
            while True:
                msg = json.loads(ws.recv())
                if msg.get("id") == seq[0]:
                    return msg

        def ev(expr):
            return cdp("Runtime.evaluate", {"expression": expr, "returnByValue": True})[
                "result"]["result"].get("value")

        cdp("Emulation.setDeviceMetricsOverride",
            {"width": 1200, "height": 1500, "deviceScaleFactor": 1, "mobile": False})
        cdp("Page.enable")
        cdp("Page.navigate", {"url": f"http://127.0.0.1:{http_port}/cards.html"})
        for _ in range(60):
            time.sleep(0.5)
            if ev("document.querySelectorAll('.card').length"):
                break
        time.sleep(3)  # 等字体/图片

        n = ev("document.querySelectorAll('.card').length")
        out_dir.mkdir(parents=True, exist_ok=True)
        files = []
        for i in range(n):
            y = ev(f"Math.round(document.querySelectorAll('.card')[{i}]"
                   f".getBoundingClientRect().top + window.scrollY)")
            r = cdp("Page.captureScreenshot", {
                "format": "png", "captureBeyondViewport": True,
                "clip": {"x": 0, "y": y, "width": CARD_W, "height": CARD_H, "scale": 1},
            })
            f = out_dir / f"{i + 1:02d}.png"
            f.write_bytes(base64.b64decode(r["result"]["data"]))
            files.append(f)
        ws.close()
        return files
    finally:
        proc.terminate()


# ---------------- 散文模式 ----------------

FIG_RE = re.compile(r'\{\{<\s*figure\s+src="([^"]+)"\s+caption="([^"]*)"\s*>\}\}')
H2_RE = re.compile(r"^##\s+(.+)$")
BULLET_RE = re.compile(r"^(?:\d+\.|[-*])\s+(.+)$")
IMG_RE = re.compile(r"<img\b[^>]*>", re.I)
SRC_ATTR_RE = re.compile(r'\bsrc="([^"]+)"', re.I)
ALT_ATTR_RE = re.compile(r'\balt="([^"]*)"', re.I)


def strip_md(s: str) -> str:
    s = re.sub(r"\*\*(.+?)\*\*", r"\1", s)
    s = re.sub(r"`(.+?)`", r"\1", s)
    s = re.sub(r"\[(.+?)\]\(.+?\)", r"\1", s)
    return s.strip()


def trim_sentences(text: str, limit: int = 150) -> str:
    """取完整句子组成不超过 limit 字的段落。"""
    parts = re.split(r"(?<=[。！？；])", text)
    out = ""
    for p in parts:
        if not p.strip():
            continue
        if out and len(out) + len(p) > limit:
            break
        out += p
    return out.strip() or text[:limit]


def parse_prose(md_path: Path) -> tuple[dict, list[dict]]:
    text = md_path.read_text(encoding="utf-8")
    fm = {}
    m = re.match(r"\+\+\+(.*?)\+\+\+", text, re.S)
    if m:
        for line in m.group(1).splitlines():
            kv = re.match(r"\s*(\w+)\s*=\s*(.+)", line)
            if kv:
                fm[kv.group(1)] = kv.group(2).strip().strip("'\"")
        text = text[m.end():]

    # 先剔除短代码区块（gallery 等）之外的噪声
    text = re.sub(r"\{\{<\s*/?\s*(?!figure)[a-z-]+.*?\}\}", "", text)

    cards: list[dict] = []
    section = {"title": "", "bullets": [], "paras": [], "imgs": []}

    def flush():
        nonlocal section
        title = section["title"]
        if title and section["bullets"]:
            items = [strip_md(b) for b in section["bullets"]]
            for start in range(0, len(items), 4):   # 每张卡最多 4 条
                chunk = items[start:start + 4]
                cards.append({
                    "type": "list",
                    "title": title if start == 0 else title + "（续）",
                    "items": chunk,
                    "offset": start,
                })
        elif title and section["paras"]:
            body = " ".join(section["paras"])
            cards.append({
                "type": "text",
                "title": title,
                "body": trim_sentences(strip_md(body), 170),
            })
        # 图卡：gallery 里的裸 <img>，每 2 张一行（手机端看得清）
        if section["imgs"]:
            groups = [section["imgs"][i:i + 2] for i in range(0, len(section["imgs"]), 2)]
            # 尾巴只剩一张 → 并入上一张卡，不出单图孤卡
            if len(groups) > 1 and len(groups[-1]) == 1:
                groups[-2].extend(groups.pop())
            for k, g in enumerate(groups):
                cards.append({
                    "type": "gal",
                    "title": (title or "一路的景") if k == 0 else (title or "一路的景") + "（续）",
                    "imgs": g,
                })
        section = {"title": "", "bullets": [], "paras": [], "imgs": []}

    for raw in text.splitlines():
        line = raw.rstrip()
        if not line.strip():
            continue
        h2 = H2_RE.match(line.strip())
        if h2:
            flush()
            section["title"] = strip_md(h2.group(1))
            continue
        fig = FIG_RE.search(line)
        if fig:
            cards.append({"type": "image", "src": fig.group(1), "cap": strip_md(fig.group(2))})
            continue
        img = IMG_RE.search(line)
        if img:
            tag = img.group(0)
            src = SRC_ATTR_RE.search(tag)
            alt = ALT_ATTR_RE.search(tag)
            if src:
                section["imgs"].append({
                    "src": src.group(1),
                    "alt": strip_md(alt.group(1)) if alt else "",
                })
            continue
        b = BULLET_RE.match(line.strip())
        if b and section["title"]:
            section["bullets"].append(b.group(1))
            continue
        if line.startswith("#"):
            continue
        if section["title"] and not section["bullets"]:
            section["paras"].append(line.strip())
    flush()

    # 图片文件名拍平，供页面引用
    for i, c in enumerate(cards):
        if c["type"] == "image":
            c["flat"] = f"fig{i:02d}" + Path(c["src"]).suffix
        elif c["type"] == "gal":
            c["flat"] = [f"fig{i:02d}_{k}" + Path(it["src"]).suffix
                          for k, it in enumerate(c["imgs"])]
    return fm, cards


def _img_srcs(text: str) -> list[str]:
    """按出现顺序取出 <img src> 与 {{< figure src >}} 的地址。"""
    q = chr(39) + chr(34)
    hits: list[tuple[int, str]] = []
    for pat in ("<img[^>]*src=[" + q + "]([^" + q + "]+)[" + q + "]",
                r"\{\{<\s*figure[^>]*src=[" + q + "]([^" + q + "]+)[" + q + "]"):
        for mm in re.finditer(pat, text):
            hits.append((mm.start(), mm.group(1)))
    return [src for _, src in sorted(hits)]


def parse_speech(md_path: Path, per_card: int = 3,
                 img_map: dict[int, str] | None = None,
                 notes: dict[str, str] | None = None) -> tuple[dict, list[dict]]:
    """台词/演讲类文章：引用块拆成「中文 + 英文」句卡，配剧照与手写主旨。

    - 引用块里用单个 `>` 空行分隔每句：第一行中文，其余行英文
    - 每个引用块独立成卡组，组内每 per_card 句一张卡
    - 主旨只在卡组末卡，key 是「该组最后一句中文」，来自 notes.txt，**不自动抽正文**
    - 剧照按文件出现顺序逐张配给卡片
    """
    raw_text = md_path.read_text(encoding="utf-8")
    fm = {}
    m = re.match(r"\+\+\+(.*?)\+\+\+", raw_text, re.S)
    if m:
        for line in m.group(1).splitlines():
            kv = re.match(r"\s*(\w+)\s*=\s*(.+)", line)
            if kv:
                fm[kv.group(1)] = kv.group(2).strip().strip("'\"")
        raw_text = raw_text[m.end():]

    pool = _img_srcs(raw_text)
    notes = notes or {}
    lines = raw_text.splitlines()
    cards: list[dict] = []
    title = ""
    stanzas: list[tuple[str, str]] = []
    idx = 0

    def flush():
        nonlocal stanzas, idx
        if not stanzas:
            return
        chunks = [stanzas[i:i + per_card] for i in range(0, len(stanzas), per_card)]
        note = notes.get(chunks[-1][-1][0], "")
        for k, chunk in enumerate(chunks):
            cards.append({
                "type": "speech",
                "title": title,
                "stanzas": chunk,
                "img": pool[idx] if idx < len(pool) else "",
                "note": note if k == len(chunks) - 1 else "",
            })
            idx += 1
        stanzas = []

    i, n = 0, len(lines)
    while i < n:
        stripped = lines[i].strip()
        if stripped.startswith(">"):
            if stanzas:
                flush()
            block: list[str] = []
            while i < n and lines[i].strip().startswith(">"):
                block.append(lines[i].strip())
                i += 1
            cur: list[str] = []
            for b in block:
                body = b.lstrip(">").strip()
                if body == "":
                    if cur:
                        stanzas.append((cur[0], " ".join(cur[1:])))
                        cur = []
                else:
                    cur.append(body)
            if cur:
                stanzas.append((cur[0], " ".join(cur[1:])))
            continue
        h = re.match(r"^#{2,3}\s+(.+)$", stripped)
        if h:
            flush()
            title = re.sub(r"^\d+\s*·\s*", "", strip_md(h.group(1)))
        i += 1

    flush()
    used: set[str] = set()
    for no, frag in (img_map or {}).items():
        if not (1 <= no <= len(cards)):
            continue
        card = cards[no - 1]
        card["_fixed"] = True
        if frag == "-":
            card["img"] = ""
            continue
        picked = []
        for part in [x for x in frag.split(",") if x]:
            hit = next((x for x in pool if part in x and x not in used), "")
            if hit:
                picked.append(hit)
                used.add(hit)
        card["img"] = "" if len(picked) > 1 else (picked[0] if picked else "")
        if len(picked) > 1:
            card["imgs"] = picked
    rest = [x for x in pool if x not in used]
    for c in cards:
        if c.get("_fixed"):
            continue
        c["img"] = rest.pop(0) if rest else ""
    return fm, cards


def parse_notes_ini(path: Path) -> dict:
    """读 notes.txt 的 [主旨] / [图卡] / [结语] 三段。"""
    out = {"notes": {}, "imgs": [], "closing": [], "story": [], "drop": []}
    section = ""
    if not path.exists():
        return out
    for raw in path.read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        if line.startswith("[") and line.endswith("]"):
            section = line[1:-1]
            continue
        if section == "主旨":
            k, _, v = line.partition("=")
            if k.strip() and v.strip():
                out["notes"][k.strip()] = v.strip()
        elif section == "图卡":
            k, _, v = line.partition("=")
            if not (k.strip() and v.strip()):
                continue
            title = ""
            if "|" in k:
                title, _, k = k.partition("|")
                title = title.strip()
            out["imgs"].append((title,
                                [x.strip() for x in k.split("+") if x.strip()],
                                v.strip()))
        elif section == "叙事":
            if line.startswith("=="):
                head = line[2:].strip()
                title, _, frags = head.partition("|")
                out["story"].append({
                    "title": title.strip(),
                    "frags": [x.strip() for x in frags.split(",") if x.strip()],
                    "lines": [],
                })
            elif out["story"]:
                out["story"][-1]["lines"].append(line)
        elif section == "删卡":
            if line.isdigit():
                out["drop"].append(int(line))
        elif section == "结语":
            out["closing"].append(line)
    return out


def build_prose_html(fm: dict, cards: list[dict], title: str, kicker: str, total: int,
                     cover_url: str = "") -> str:
    out = [
        '<!doctype html><html lang="zh-CN"><head><meta charset="utf-8"><title>cards</title>',
        f"<style>{CSS}</style></head><body>",
    ]
    lead = trim_sentences(strip_md(fm.get("subtitle") or ""), 60)
    hero = next((c["flat"][0] for c in cards if c["type"] == "gal" and c["flat"]), "")
    hero_img = f'\n  <img class="cover__hero" src="/cards-src/{hero}" alt="">' if hero else ""
    out.append(
        f"""<section class="card cover{' cover--hero' if hero else ''}">
  <div class="top"><span>Starmap &amp; Dust</span><span>{esc(kicker)}</span></div>{hero_img}
  <div class="cover__mid">
    <div class="cover__kicker">{esc(kicker)}</div>
    <div class="cover__title">{title}</div>
    <div class="cover__rule"></div>
    <div class="cover__sub">{esc(lead)}</div>
  </div>
  <div class="cover__foot">{f"<span>{esc(cover_url)}</span>" if cover_url else ''}</div>
</section>"""
    )
    idx = 1
    for c in cards:
        idx += 1
        top = f'<div class="top"><span>{esc(kicker)}</span><span></span></div>'
        if c["type"] == "image":
            body = f"""<div class="fig">
    <img src="/cards-src/{c['flat']}" alt="">
    <div class="fig__cap">{esc(c['cap'])}</div>
  </div>"""
        elif c["type"] == "gal":
            imgs = "".join(
                f'<img src="/cards-src/{flat}" alt="{esc(it["alt"])}">'
                for flat, it in zip(c["flat"], c["imgs"])
            )
            cap = " · ".join(it["alt"] for it in c["imgs"] if it["alt"])
            body = f"""<div class="pbody">
    <div class="sec__title">{esc(c['title'])}</div>
    <div class="sec__rule"></div>
    <div class="figgrid{' figgrid--one' if len(c['imgs']) == 1 else ' figgrid--three' if len(c['imgs']) == 3 else ''}">{imgs}</div>
    <div class="figgrid__cap">{esc(cap)}</div>
  </div>"""
        elif c["type"] == "list":
            off = c.get("offset", 0)
            items = "".join(
                f'<div class="it"><div class="it__no">{off + i:02d}</div>'
                f'<div class="it__tx">{bold_gold(x)}</div></div>'
                for i, x in enumerate(c["items"], 1)
            )
            body = f"""<div class="pbody">
    <div class="sec__title">{esc(c['title'])}</div>
    <div class="sec__rule"></div>
    <div class="items">{items}</div>
  </div>"""
        else:
            body = f"""<div class="pbody">
    <div class="sec__title">{esc(c['title'])}</div>
    <div class="sec__rule"></div>
    <div class="sec__body">{bold_gold(c['body'])}</div>
  </div>"""
        out.append(
            f"""<section class="card">
  {top}
  {body}
</section>"""
        )
    out.append("</body></html>")
    return "\n".join(out)


SPEECH_CSS = """
.sp__fig { height: 500px; margin: 0 0 44px; border-radius: 10px; overflow: hidden; }
.card--note .sp__fig { height: 330px; }
.card--note .sp__row { margin-bottom: 34px; }
.card--nofig .pbody { justify-content: center; }
.sp__fig img { width: 100%; height: 100%; object-fit: cover; display: block; }
.pbody > * { flex: none; }
.sp__fig--pair { height: auto; display: flex; flex-direction: column; gap: 14px; overflow: visible; }
.sp__fig--pair img { height: 280px; border-radius: 12px; object-position: top center; }
.sp__fig.sp__fig--pair { height: auto; }
.card--note .sp__fig--pair img { height: 250px; }
.sp__row { margin: 0 0 40px; }
.sp__row:last-child { margin-bottom: 0; }
.sp__zh { font-size: 54px; line-height: 1.36; font-weight: 700; letter-spacing: .01em; color: var(--fg); }
.sp__en { font-size: 22px; line-height: 1.5; font-style: italic; margin-top: 10px; color: var(--fg2); }
.imcard__wrap { display: flex; flex-direction: column; gap: 14px; }
.imcard__wrap img { width: 100%; object-fit: cover; display: block; border-radius: 12px; }
.story__body { margin-top: 40px; }
.story__ln { font-size: 34px; line-height: 1.68; color: var(--fg2); }
.story__ln + .story__ln { margin-top: 26px; }
.card--story .imcard__wrap img { border-radius: 10px; }
.imcard__cap { margin-top: 36px; font-size: 30px; line-height: 1.6; color: var(--fg2);
               padding-left: 24px; border-left: 4px solid var(--accent); }
.close { justify-content: center; }
.close__rule { width: 120px; height: 3px; background: var(--accent); margin: 0 0 52px; }
.close__ln { font-size: 54px; line-height: 1.5; font-weight: 400; color: var(--fg); }
.close__ln + .close__ln { margin-top: 40px; }
.close__ln b { font-weight: 700; color: var(--accent); }
.sp__note { margin-top: 46px; padding-left: 26px; border-left: 4px solid var(--accent);
            font-size: 27px; line-height: 1.62; color: var(--fg2); }
"""


def build_speech_html(fm: dict, cards: list[dict], title: str, kicker: str,
                      hero: str = "") -> str:
    out = [
        '<!doctype html><html lang="zh-CN"><head><meta charset="utf-8"><title>cards</title>',
        f"<style>{CSS}{SPEECH_CSS}</style></head><body>",
    ]
    lead = trim_sentences(strip_md(fm.get("subtitle") or ""), 60)
    hero_img = f'\n  <img class="cover__hero" src="/cards-src/{hero}" alt="">' if hero else ""
    out.append(
        f"""<section class="card cover{' cover--hero' if hero else ''}">
  <div class="top"><span>Starmap &amp; Dust</span><span>{esc(kicker)}</span></div>{hero_img}
  <div class="cover__mid">
    <div class="cover__kicker">{esc(kicker)}</div>
    <div class="cover__title">{title}</div>
    <div class="cover__rule"></div>
    <div class="cover__sub">{esc(lead)}</div>
  </div>
  <div class="cover__foot"></div>
</section>"""
    )
    for c in cards:
        if c["type"] == "image":
            head = ""
            if c.get("title"):
                head = (f'<div class="sec__title">{esc(c["title"])}</div>'
                        f'<div class="sec__rule"></div>')
            h = 560 // max(1, len(c["imgs"]))
            imgs = "".join(f'<img src="/cards-src/{f}" alt="" style="height:{h}px">'
                           for f in c["imgs"])
            out.append(
                f"""<section class="card">
  <div class="top"><span>{esc(kicker)}</span><span></span></div>
  <div class="pbody">
    {head}
    <div class="imcard__wrap">{imgs}</div>
    <div class="imcard__cap">{esc(c['caption'])}</div>
  </div>
</section>"""
            )
            continue
        if c["type"] == "story":
            h = 560 // max(1, len(c["imgs"]))
            imgs = "".join(f'<img src="/cards-src/{f}" alt="" style="height:{h}px">'
                           for f in c["imgs"])
            body = "".join(f'<div class="story__ln">{esc(ln)}</div>' for ln in c["lines"])
            out.append(
                f"""<section class="card card--story">
  <div class="top"><span>{esc(kicker)}</span><span></span></div>
  <div class="pbody">
    <div class="sec__title">{esc(c['title'])}</div>
    <div class="sec__rule"></div>
    <div class="imcard__wrap">{imgs}</div>
    <div class="story__body">{body}</div>
  </div>
</section>"""
            )
            continue
        if c["type"] == "closing":
            body = "".join(f'<div class="close__ln">{bold_gold(ln)}</div>' for ln in c["lines"])
            out.append(
                f"""<section class="card close">
  <div class="top"><span>{esc(kicker)}</span><span></span></div>
  <div class="pbody">
    <div class="close__rule"></div>
    {body}
  </div>
</section>"""
            )
            continue
        if c.get("imgs"):
            inner = "".join(f'<img src="/cards-src/{f}" alt="">' for f in c["imgs"])
            fig = f'<div class="sp__fig sp__fig--pair">{inner}</div>'
        elif c.get("img"):
            fig = f'<div class="sp__fig"><img src="/cards-src/{c["img"]}" alt=""></div>'
        else:
            fig = ""
        rows = "".join(
            f'<div class="sp__row"><div class="sp__zh">{esc(zh)}</div>'
            f'{f"<div class=\"sp__en\">{esc(en)}</div>" if en else ""}</div>'
            for zh, en in c["stanzas"]
        )
        note = f'<div class="sp__note">{esc(c["note"])}</div>' if c.get("note") else ""
        out.append(
            f"""<section class="card{' card--note' if c.get('note') else ''}{' card--nofig' if not fig else ''}">
  <div class="top"><span>{esc(kicker)}</span><span></span></div>
  <div class="pbody">
    <div class="sec__title">{esc(c['title'])}</div>
    <div class="sec__rule"></div>
    {fig}
    <div class="sp">{rows}</div>
    {note}
  </div>
</section>"""
        )
    out.append("</body></html>")
    return "\n".join(out)


def main() -> None:
    global CSS
    ap = argparse.ArgumentParser()
    ap.add_argument("--post", default="games/lol-cn-lines")
    ap.add_argument("--mode", choices=["quote", "prose", "speech"], default="quote")
    ap.add_argument("--per-card", type=int, default=3, help="speech 模式：每张卡几句")
    ap.add_argument("--notes-file", default="",
                    help="speech 模式：手写主旨/图注/结语文件（默认 <bundle>/notes.txt）")
    ap.add_argument("--img-map", default="",
                    help="speech 模式：指定某张卡用哪张剧照，如 \"3:minas-far 4:denethor-fire\"")
    ap.add_argument("--kicker", default="")
    ap.add_argument("--cover-title", default="")
    ap.add_argument("--palette", default="A", help="配色 A–O（默认 A），--palette list 列出全部")
    ap.add_argument("--cover-url", default="", help="封面左下角附带的网址（如游戏链接）")
    ap.add_argument("--images-first", action="store_true",
                    help="散文模式：把截图卡提到正文卡前面（紧跟封面）")
    ap.add_argument("--images-title", default="",
                    help="覆盖图卡标题（默认用所属章节名）")
    args = ap.parse_args()

    if args.palette.lower() == "list":
        for k, v in PALETTES.items():
            print(f'{k}  bg={v["bg"]}  fg={v["fg"]}  accent={v["acc"]}')
        return
    key = args.palette.upper()
    if key not in PALETTES:
        sys.exit(f"没有配色 {args.palette}，可选：{''.join(PALETTES)}（或 --palette list）")
    CSS = css_for(PALETTES[key])

    bundle = REPO / "content" / "posts" / args.post
    md = bundle / "index.md"
    if not md.exists():
        sys.exit(f"找不到 {md}")

    src_dir = REPO / "public" / "cards-src"
    src_dir.mkdir(parents=True, exist_ok=True)

    if args.mode == "quote":
        kicker = args.kicker or "英雄联盟 · 经典台词"
        title = args.cover_title or "11 句被记住<br><em>十年</em>的话"
        fm, cards = parse_post(md)
        if not cards:
            sys.exit("没解析到 quotecard 块，散文类文章请用 --mode prose")
        for c in cards:
            found = next((bundle / "imgs-chars").glob(f"loading-{c['slug']}.*"), None)                 or next((bundle / "imgs-chars").glob(f"{c['slug']}.*"), None)
            if found:
                shutil.copy(found, src_dir / f"{c['slug']}.jpg")
        total = len(cards) + 1
        html = build_html(fm, cards, title, kicker, total)
    elif args.mode == "speech":
        notes_path = Path(args.notes_file) if args.notes_file else (bundle / "notes.txt")
        ini = parse_notes_ini(notes_path)
        imap = {}
        for part in args.img_map.split():
            no, _, frag = part.partition(":")
            if no.isdigit() and frag:
                imap[int(no)] = frag
        fm, cards = parse_speech(md, per_card=args.per_card, img_map=imap,
                                 notes=ini["notes"])
        if not cards:
            sys.exit("没解析到引用块（> 台词），散文类文章请用 --mode prose")
        hero = ""
        feat = next(iter(sorted(bundle.glob("featured.*"))), None) or next(iter(sorted(bundle.glob("cover.*"))), None)
        if feat:
            hero = "feat" + feat.suffix
            shutil.copy(feat, src_dir / hero)
        kicker = args.kicker or "指环王 · 台词"
        raw_title = args.cover_title or fm.get("title", "")
        title = raw_title if "<br>" in raw_title else esc(raw_title)
        for no in sorted(ini["drop"], reverse=True):
            if 1 <= no <= len(cards):
                cards.pop(no - 1)
        # 叙事卡（手写在 notes.txt [叙事] 段）
        story_cards: list[dict] = []
        for blk in ini["story"]:
            picked = []
            for frag in blk["frags"]:
                hit = next((x for x in _img_srcs(md.read_text(encoding="utf-8")) if frag in x), "")
                if hit:
                    picked.append(hit)
            story_cards.append({"type": "story", "title": blk["title"],
                                "lines": blk["lines"], "imgs": picked})
        cards = story_cards + cards
        # 纯图卡 + 结语卡（全部来自 notes.txt）
        all_imgs = _img_srcs(md.read_text(encoding="utf-8"))
        for ctitle, frags, cap in ini["imgs"]:
            picked = []
            for frag in frags:
                hit = next((x for x in all_imgs if frag in x), "")
                if hit:
                    picked.append(hit)
            if picked:
                cards.append({"type": "image", "imgs": picked,
                              "caption": cap, "title": ctitle})
        if ini["closing"]:
            cards.append({"type": "closing", "lines": ini["closing"]})

        for pos, c in enumerate(cards):
            if c["type"] in ("image", "story"):
                flats = []
                for k, rel in enumerate(c["imgs"]):
                    srcf = bundle / rel
                    if srcf.exists():
                        flat = "ic%02d_%d%s" % (pos, k, srcf.suffix)
                        shutil.copy(srcf, src_dir / flat)
                        flats.append(flat)
                c["imgs"] = flats
                continue
            if c.get("imgs"):
                flats = []
                for k, rel in enumerate(c["imgs"]):
                    srcf = bundle / rel
                    if srcf.exists():
                        flat = "sp%02d_%d%s" % (cards.index(c), k, srcf.suffix)
                        shutil.copy(srcf, src_dir / flat)
                        flats.append(flat)
                c["imgs"] = flats
                continue
            src_rel = c.get("img") or ""
            if not src_rel:
                continue
            srcf = bundle / src_rel
            if not srcf.exists():
                c["img"] = ""
                continue
            flat = "sc%02d%s" % (cards.index(c), srcf.suffix)
            shutil.copy(srcf, src_dir / flat)
            c["img"] = flat
        html = build_speech_html(fm, cards, title, kicker, hero)
    else:
        fm, cards = parse_prose(md)
        if not cards:
            sys.exit("没解析到卡片内容")
        with_title = args.images_title
        if with_title:
            for c in cards:
                if c["type"] == "gal":
                    c["title"] = with_title
        if args.images_first:
            cards = ([c for c in cards if c["type"] == "gal"]
                     + [c for c in cards if c["type"] != "gal"])
        kicker = args.kicker or "星图与尘埃 · 记录"
        raw_title = args.cover_title or fm.get("title", "")
        title = raw_title if "<br>" in raw_title else esc(raw_title)
        for c in cards:
            if c["type"] == "image":
                src = bundle / c["src"]
                if src.exists():
                    shutil.copy(src, src_dir / c["flat"])
            elif c["type"] == "gal":
                for flat, it in zip(c["flat"], c["imgs"]):
                    src = bundle / it["src"]
                    if src.exists():
                        shutil.copy(src, src_dir / flat)
        total = len(cards) + 1
        html = build_prose_html(fm, cards, title, kicker, total, args.cover_url)
    html = lat_fix(html)
    (REPO / "public").mkdir(exist_ok=True)
    (REPO / "public" / "cards.html").write_text(html, encoding="utf-8")

    # 起静态服务（根指向 public/）
    port = free_port()
    srv = subprocess.Popen(
        [sys.executable, "-m", "http.server", str(port), "--bind", "127.0.0.1"],
        cwd=str(REPO / "public"), stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
    )
    try:
        time.sleep(1.5)
        out_dir = REPO / "cards" / args.post.replace("/", "-")
        files = shot(out_dir, free_port(), port)
    finally:
        srv.terminate()

    print(f"解析到 {len(cards)} 条台词，共输出 {len(files)} 张卡片")
    print(f"输出目录：{out_dir}")


if __name__ == "__main__":
    main()
