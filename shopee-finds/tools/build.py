#!/usr/bin/env python3
"""Shopee Finds bawah RM200 (Shopee For Youth, video 3) — talking-head review of 5 products,
each with its Shopee price screenshot, a running total, then the Shopee For Youth CTA.
Usage: python3 -I build.py <words.json> <project_dir>
"""
import json, sys, html, os, re, math, subprocess

WJ, P = sys.argv[1], sys.argv[2]
FPS = 30
WORDS = json.load(open(WJ))
SRC_END = 89.68


def fr(t):
    return round(round(t * FPS) / FPS, 4)


def wat(t):
    return min(WORDS, key=lambda w: abs(w["start"] - t))


# (id, first_word_start, last_word_start, cam_scale)
EDL = [
    ("h1", 0.00, 2.92, 1.00),    # top 5 barang kat Shopee tak sampai RM200 pun kalau korang beli
    ("p1a", 3.56, 9.42, 1.00),   # first aku nak tunjuk sabun ni ... memang terbaik untuk abang
    ("p1b", 9.94, 15.74, 1.08),  # sebab apa, dia sejuk, cool, refreshing, wangi bila habis mandi
    ("p2a", 16.44, 21.62, 1.00), # kedua, pisau Dagmara ... tak sampai RM10, memang tajam
    ("p2b", 22.40, 28.54, 1.08), # dia ada lock ... memang terbaik
    ("p3a", 29.14, 34.90, 1.00), # lepas tu ni, yang mana kaki gym, bag ni ... kalis air
    ("p3b", 35.22, 38.64, 1.08), # bag ni memang terbaik, beli sebelum stok habis
    ("p4a", 39.30, 41.80, 1.00), # yang best dia lagi, jacket yang aku pakai ni
    ("p4b", 42.16, 47.42, 1.06), # kalau buat ride, pergi jalan ... lawa
    ("p5a", 48.12, 53.36, 1.00), # betulkan solat, Allah akan betulkan hidup
    ("p5b", 53.88, 61.30, 1.06), # buku ni daripada mantan Mufti ... kelebihan-kelebihan tu
    ("t1", 69.16, 73.98, 1.00),  # tak sampai 200 pun barang-barang yang aku beritahu ... top 5 kat Shopee
    ("c1", 74.66, 79.24, 1.00),  # kalau hampa join Shopee for Youth, sign up je
    ("c2", 79.74, 85.02, 1.08),  # boleh join ShopeeVIP free 6 bulan, bulan berikutnya bayar seringgit
    ("c3", 85.50, 87.66, 1.00),  # nak tunggu apa lagi? sign up sekarang Shopee for Youth
]

segs, f = [], 0
for sid, a, b, sc in EDL:
    w0, w1 = wat(a), wat(b)
    i0, i1 = WORDS.index(w0), WORDS.index(w1)
    prev_end = WORDS[i0 - 1]["end"] if i0 > 0 else 0
    next_start = WORDS[i1 + 1]["start"] if i1 + 1 < len(WORDS) else 1e9
    a = max(0, min(w0["start"] - 0.02, max(w0["start"] - 0.07, prev_end + 0.02)))
    b = max(w1["start"] + 0.15, min(min(w1["end"], w1["start"] + 1.2) + 0.1, next_start - 0.03))
    if sid == "c3":
        b = 89.2  # hold the last line
    fa, fb = round(a * FPS), round(b * FPS)
    segs.append(dict(id=sid, src_in=fa / FPS, src_out=fb / FPS, start=f / FPS, dur=(fb - fa) / FPS, scale=sc))
    f += fb - fa
for sg in segs:
    sg["src_in"] = round(sg["src_in"], 4); sg["src_out"] = round(sg["src_out"], 4)
    sg["start"] = math.ceil(sg["start"] * 10000 - 1e-6) / 10000
    sg["dur"] = math.floor(sg["dur"] * 10000 + 1e-6) / 10000 - 0.0001
TOTAL = round(f / FPS, 4)
SEG = {s["id"]: s for s in segs}


def at(sid, t):
    s = SEG[sid]
    return fr(s["start"] + (t - s["src_in"]))


def st_(sid):
    return fr(SEG[sid]["start"])


def end(sid):
    s = SEG[sid]
    return fr(s["start"] + s["dur"])


def W(sid, t):
    return at(sid, wat(t)["start"])


# ---------------------------------------------------------------- one-word captions
FIX = {"bawah": "abang", "ampun": "hampa", "dark": "Dagmara", "mara": None, "hati": "yang", "ko": "ke",
       "berdapatkan": "habis", "p": None, "-ride": "ride", "sangit": "RM1", "channel": "peluang",
       "shopee": "Shopee", "vip": "VIP", "200": "RM200", "jacket": "jaket", "bag": "beg", "stock": "stok",
       "berbeli": "beli", "shopee4u": "Shopee For Youth", "youth": "Youth"}
BY_TIME = {86.14: "macam mana?", 75.18: "macam mana?", 87.34: None, 36.98: "ramai dah", 37.9: None, 38.24: "habis, dapatkan",
           4.58: None, 9.42: None, 51.3: None, 52.46: None, 71.94: "kat"}


def norm(w):
    if w["start"] in BY_TIME:
        return BY_TIME[w["start"]]
    t = w["text"]
    core = re.sub(r"[^\w%-]", "", t).lower()
    if core in FIX:
        r = FIX[core]
        return None if r is None else r + t[len(t.rstrip(".,!?")):]
    return t


kept = []
for s in segs:
    for w in WORDS:
        if s["src_in"] <= w["start"] < s["src_out"] - 0.05:
            txt = norm(w)
            if s["id"] == "t1":
                continue
            if not txt or re.sub(r"[^\w]", "", txt).lower() in {"haha", "haa", "haaa", "ah", "ha", "ok"}:
                continue
            st = at(s["id"], w["start"])
            en = at(s["id"], min(w["end"], s["src_out"]))
            kept.append(dict(text=txt, start=st, end=max(en, st + 0.12), seg=s["id"]))
glued = []
for w in kept:
    if (w["text"].startswith("-") or w["text"].startswith("%")) and glued and glued[-1]["seg"] == w["seg"]:
        glued[-1]["text"] += w["text"]; glued[-1]["end"] = w["end"]
    else:
        glued.append(w)
kept = glued
cap_items, cap_js = [], []
for i, w in enumerate(kept):
    nxt = kept[i + 1]["start"] if i + 1 < len(kept) else TOTAL
    st = fr(w["start"])
    en = fr(min(max(w["end"] + 0.05, st + 0.25), nxt, TOTAL))
    if en - st < 0.1:
        continue
    word = re.sub(r"[.,!]", "", w["text"]).upper()
    cid = f"cw{i:03d}"
    cap_items.append(f'    <div id="{cid}" class="cw clip" data-start="{st}" data-duration="{fr(en - st)}" data-track-index="0">'
                     f'<span id="{cid}s">{html.escape(word)}</span></div>')
    cap_js.append(f'    tl.fromTo("#{cid}s", {{ opacity: 0, y: 6 }}, {{ opacity: 1, y: 0, duration: 0.08, ease: "power2.out" }}, {st});')

# ---------------------------------------------------------------- design tokens
TOK = """
      --ink: #ffffff;
      --muted: rgba(255,255,255,.62);
      --glass: rgba(18, 19, 22, 0.84);
      --stroke: rgba(255,255,255,.12);
      --gold: #f5c542;
      --ok: #34c759;
      --font-ui: "Montserrat", sans-serif;
      --font-num: "Oswald", "League Gothic", sans-serif;
      --orange: #ee4d2d;
      --blue: #1f5fff;
      --yellow: #ffe500;
"""
BASE = f"""
    #root {{ position: absolute; inset: 0; pointer-events: none; {TOK} }}
    .widget {{ position: absolute; left: 50%; width: 640px; margin-left: -320px; padding: 26px 32px; border-radius: 34px;
      background: var(--glass); border: 1.5px solid var(--stroke); box-shadow: 0 24px 60px rgba(0,0,0,.45);
      color: var(--ink); font-family: var(--font-ui); }}
    .widget .hd {{ display: flex; align-items: center; justify-content: center; gap: 10px; font-size: 28px; font-weight: 600; color: var(--muted); text-align: center; }}
    .widget .big {{ margin-top: 6px; text-align: center; font-family: var(--font-num); font-size: 92px; font-weight: 700; color: var(--gold); line-height: 1.05; letter-spacing: .01em; }}
    .pill {{ display: inline-flex; align-items: center; gap: 12px; padding: 14px 28px; border-radius: 999px;
      background: #fff; color: #111; font-family: var(--font-ui); font-weight: 800; font-size: 34px; box-shadow: 0 12px 30px rgba(0,0,0,.35); white-space: nowrap; }}
    .pill .no {{ display: inline-flex; align-items: center; justify-content: center; width: 52px; height: 52px; border-radius: 50%;
      background: var(--orange); color: #fff; font-family: var(--font-num); font-size: 34px; }}
    .card {{ position: absolute; left: 50%; width: 470px; margin-left: -235px; padding: 10px; border-radius: 30px; background: #fff;
      box-shadow: 0 30px 70px rgba(0,0,0,.55); }}
    .card img {{ display: block; width: 100%; border-radius: 22px; }}
    .tag {{ position: absolute; right: -34px; top: -46px; padding: 12px 24px 14px; border-radius: 22px; background: var(--orange); color: #fff;
      font-family: var(--font-num); font-weight: 700; font-size: 66px; line-height: 1; box-shadow: 0 14px 34px rgba(0,0,0,.45); white-space: nowrap; }}
    .tag small {{ display: block; font-family: var(--font-ui); font-size: 28px; font-weight: 800; letter-spacing: .08em; opacity: .9; margin-bottom: 4px; }}
    .ttl {{ position: absolute; left: 0; width: 1080px; text-align: center; font-family: var(--font-ui); font-weight: 900; color: #fff;
      font-size: 84px; line-height: 1; letter-spacing: .02em; text-transform: uppercase; text-shadow: 0 4px 6px rgba(0,0,0,.5), 0 10px 34px rgba(0,0,0,.7); }}
    .ttl .bub {{ display: inline-block; margin-top: 14px; padding: 12px 40px 16px; border-radius: 999px; background: var(--blue); color: var(--yellow);
      font-size: 96px; text-shadow: none; }}
"""
CHECK = '<svg viewBox="0 0 24 24" width="30" height="30" fill="none" stroke="#111" stroke-width="3.2" stroke-linecap="round" stroke-linejoin="round"><path d="M4.5 12.5l4.8 4.8L19.5 7"/></svg>'
STAR = '<svg viewBox="0 0 24 24" width="30" height="30" fill="#f5c542"><path d="M12 2.5l2.9 6 6.6.9-4.8 4.6 1.2 6.5L12 17.4l-5.9 3.1 1.2-6.5L2.5 9.4l6.6-.9z"/></svg>'
TAP = '<svg viewBox="0 0 24 24" width="30" height="30" fill="none" stroke="#ee4d2d" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"><path d="M9 11V5a2 2 0 0 1 4 0v5l4.5.9a2 2 0 0 1 1.6 2.3l-.9 5.3A2 2 0 0 1 16.2 20H10l-4-5 1.2-1.2a1.6 1.6 0 0 1 2.1-.1L9 14"/></svg>'


def clip(cid, start, dur, inner, cls="", style="", lane=0, extra=""):
    return (f'    <div id="{cid}" class="{cls} clip" data-start="{fr(start)}" data-duration="{fr(dur)}" '
            f'data-track-index="{lane}" style="{style}"{extra}>{inner}</div>')


def fade_in(sel, t, y=24, blur=10, d=0.42):
    return f'    tl.fromTo("{sel}", {{ opacity: 0, y: {y}, filter: "blur({blur}px)" }}, {{ opacity: 1, y: 0, filter: "blur(0px)", duration: {d}, ease: "expo.out" }}, {fr(t)});'


def fade_out(sel, t):
    return f'    tl.to("{sel}", {{ opacity: 0, filter: "blur(8px)", duration: 0.2, ease: "power2.in" }}, {fr(t - 0.22)});'


def scene(cid, css, body, js):
    return f"""<template>
  <style>{css}
  </style>
  <div id="root" data-composition-id="{cid}" data-width="1080" data-height="1920">
{body}
  </div>
  <script>
    const tl = gsap.timeline({{ paused: true }});
{js}
    window.__timelines["{cid}"] = tl;
  </script>
</template>
"""


def write(name, txt):
    open(os.path.join(P, "compositions", name), "w").write(txt)


def build_scene(name, parts, css_extra=""):
    write(f"{name}.html", scene(name, BASE + css_extra, "\n".join(p[0] for p in parts), "\n".join(p[1] for p in parts)))


def pill(cid, inner_html, start, dur, y):
    inner = f'<span id="{cid}i" class="pill" style="position:relative">{inner_html}</span>'
    body = clip(cid, start, dur, inner, style=f"position:absolute; left:0; width:1080px; top:{y}px; text-align:center")
    js = "\n".join([f'    tl.fromTo("#{cid}i", {{ opacity: 0, scale: 0.6 }}, {{ opacity: 1, scale: 1, duration: 0.45, ease: "back.out(1.6)" }}, {fr(start)});',
                    fade_out(f"#{cid}", start + dur)])
    return body, js


def widget(cid, inner, start, dur, top, style=""):
    body = clip(cid, start, dur, inner, cls="widget", style=f"top:{top}px;{style}")
    js = "\n".join([fade_in(f"#{cid}", start, y=-20), fade_out(f"#{cid}", start + dur)])
    return body, js


def banner(cid, src, start, dur, top, width):
    inner = f'<img src="{src}" alt="" style="display:block;width:100%;border-radius:24px"/>'
    body = clip(cid, start, dur, inner, cls="widget",
                style=f"top:{top}px; width:{width}px; margin-left:-{width // 2}px; padding:10px; border-radius:34px")
    js = "\n".join([
        f'    tl.fromTo("#{cid}", {{ opacity: 0, y: -40, scale: 0.92, filter: "blur(12px)" }}, {{ opacity: 1, y: 0, scale: 1, filter: "blur(0px)", duration: 0.6, ease: "expo.out" }}, {fr(start)});',
        fade_out(f"#{cid}", start + dur)])
    return body, js


CARD_TOP = 1150


def product_card(cid, img, price, start, dur, price_at):
    """Shopee screenshot (product shot + price row) rises from the desk; the price tag stamps on when he says it."""
    inner = (f'<img src="assets/img/{img}" alt=""/>'
             f'<div id="{cid}t" class="tag"><small>HARGA</small>{price}</div>')
    body = clip(cid, start, dur, inner, cls="card", style=f"top:{CARD_TOP}px", extra=" data-layout-allow-overflow")
    js = "\n".join([
        f'    tl.fromTo("#{cid}", {{ opacity: 0, y: 160, rotation: -4 }}, {{ opacity: 1, y: 0, rotation: -2, duration: 0.6, ease: "expo.out" }}, {fr(start)});',
        f'    tl.fromTo("#{cid}t", {{ opacity: 0, scale: 2.2, rotation: 18 }}, {{ opacity: 1, scale: 1, rotation: 6, duration: 0.4, ease: "back.out(2)" }}, {fr(price_at)});',
        f'    tl.to("#{cid}", {{ y: 900, opacity: 0, duration: 0.35, ease: "power2.in" }}, {fr(start + dur - 0.37)});'])
    return body, js


PRODUCTS = [  # n, name, img, price, seg a, seg b
    (1, "Washoo Body Wash", "c1.jpg", "RM26.89", "p1a", "p1b"),
    (2, "Pisau Dagmara", "c2.jpg", "RM5.72", "p2a", "p2b"),
    (3, "Beg Sukan B.E.G", "c3.jpg", "RM18.15", "p3a", "p3b"),
    (4, "Jaket Kulit Desince", "c4.jpg", "RM33.28", "p4a", "p4b"),
    (5, "Buku Solat", "c5.jpg", "RM17.90", "p5a", "p5b"),
]
PRICES = [26.89, 5.72, 18.15, 33.28, 17.90]
SUM = round(sum(PRICES), 2)

Y = 980  # mid band for widgets (chest), face sits around y 360-720

# hook
build_scene("hook", [
    (clip("hk-t", 0.0, end("h1"), '<div id="hk-t1">TOP 5 SHOPEE FINDS</div><div id="hk-t2" class="bub">BAWAH RM200</div>', cls="ttl", style="top:260px"), "\n".join([
        f'    tl.fromTo("#hk-t1", {{ opacity: 0, scale: 1.3, filter: "blur(10px)" }}, {{ opacity: 1, scale: 1, filter: "blur(0px)", duration: 0.5, ease: "expo.out" }}, 0.05);',
        f'    tl.fromTo("#hk-t2", {{ opacity: 0, scale: 0.4 }}, {{ opacity: 1, scale: 1, duration: 0.5, ease: "back.out(1.8)" }}, {W("h1", 1.88)});',
        fade_out("#hk-t", end("h1"))])),
])

# products
parts = []
for n, name, img, price, a, b in PRODUCTS:
    t0 = st_(a)
    parts.append(pill(f"pd{n}-lbl", f'<span class="no">{n}</span><span>{name}</span>', t0 + 0.05, min(3.2, end(b) - t0 - 0.1), 250))
    card_in = t0 + 0.9
    parts.append(product_card(f"pd{n}-card", img, price, card_in, end(b) - card_in - 0.05, card_in + 0.55))
build_scene("products", parts)

# running total
rows = "".join(
    f'<div id="tt-r{i}" style="display:flex;justify-content:space-between;align-items:center;margin-top:10px;font-size:30px;font-weight:600">'
    f'<span><b style="color:var(--orange)">{n}.</b> {name}</span><span style="font-family:var(--font-num);font-size:36px">{price}</span></div>'
    for i, (n, name, img, price, a, b) in enumerate(PRODUCTS))
tt_inner = (f'<div class="hd"><span style="color:#fff;font-weight:800">Total 5 barang</span></div>{rows}'
            f'<div style="height:2px;background:rgba(255,255,255,.25);margin:16px 0 8px"></div>'
            f'<div id="tt-sum" style="display:flex;justify-content:space-between;align-items:center"><span style="font-size:34px;font-weight:800">JUMLAH</span>'
            f'<span class="big" style="font-size:80px;margin:0">RM{SUM:.2f}</span></div>'
            f'<div id="tt-ok" style="margin-top:8px;text-align:center"><span class="pill" style="background:var(--ok);color:#fff;font-size:32px">TAK SAMPAI RM200!</span></div>')
t0 = st_("t1")
tjs = [fade_in("#tt", t0 + 0.05, y=-20),
       f'    tl.set([{", ".join(f"{chr(34)}#tt-r{i}{chr(34)}" for i in range(5))}, "#tt-sum", "#tt-ok"], {{ opacity: 0 }}, {t0});']
for i in range(5):
    tjs.append(f'    tl.fromTo("#tt-r{i}", {{ opacity: 0, x: -30 }}, {{ opacity: 1, x: 0, duration: 0.3, ease: "expo.out" }}, {fr(t0 + 0.3 + i * 0.22)});')
tjs.append(f'    tl.fromTo("#tt-sum", {{ opacity: 0, scale: 0.8 }}, {{ opacity: 1, scale: 1, duration: 0.4, ease: "back.out(1.8)" }}, {fr(t0 + 1.55)});')
tjs.append(f'    tl.fromTo("#tt-ok", {{ opacity: 0, scale: 0.5 }}, {{ opacity: 1, scale: 1, duration: 0.45, ease: "back.out(2)" }}, {fr(t0 + 2.1)});')
tjs.append(fade_out("#tt", end("t1")))
build_scene("total", [(clip("tt", t0 + 0.05, end("t1") - t0 - 0.05, tt_inner, cls="widget", style="top:760px; width:700px; margin-left:-350px; padding:24px 34px"), "\n".join(tjs))])

# CTA
vip_at = st_("c2") + 0.05
rm1_at = W("c2", 83.86)
build_scene("cta", [
    banner("ct-logo", "assets/img/sfy-logo.jpg", st_("c1") + 0.05, end("c1") - st_("c1") - 0.05, top=1160, width=700),
    widget("ct-vip", '<div class="hd"><span style="color:#fff;font-weight:800">Shopee<span style="color:#ee4d2d">VIP</span></span></div>'
           '<div class="big" style="font-size:88px">PERCUMA</div>'
           '<div style="text-align:center;font-size:32px;font-weight:700">6 bulan pertama</div>',
           vip_at, rm1_at - vip_at, top=1160),
    widget("ct-rm1", '<div class="hd"><span>Bulan seterusnya</span></div><div class="big" style="font-size:100px">RM1 <span style="font-size:44px;color:#fff">/ bulan</span></div>',
           rm1_at, end("c2") - rm1_at, top=1160),
    banner("ct-poster", "assets/img/sfy-poster.jpg", st_("c3") + 0.05, TOTAL - st_("c3") - 0.05, top=1110, width=380),
    pill("ct-go", f'{TAP}<span>Sign up Shopee For Youth</span>', st_("c3") + 0.5, TOTAL - st_("c3") - 0.5, 1610),
])

write("captions.html", scene("captions", f"""
    #root {{ position: absolute; inset: 0; pointer-events: none; {TOK} }}
    .cw {{ position: absolute; left: 0; width: 1080px; top: 1030px; text-align: center; }}
    .cw span {{ display: inline-block; font-family: "Archivo Black", var(--font-ui); font-size: 62px; color: #fff; text-transform: uppercase;
      letter-spacing: .01em; -webkit-text-stroke: 2px rgba(0,0,0,.55); paint-order: stroke fill; text-shadow: 0 3px 0 rgba(0,0,0,.4), 0 8px 24px rgba(0,0,0,.6); }}
""", "\n".join(cap_items), "\n".join(cap_js)))

# ---------------------------------------------------------------- index
videos = [f'        <video id="{s["id"]}" class="clip seg" src="assets/raw.mp4" data-start="{s["start"]}" data-duration="{s["dur"]}" '
          f'data-media-start="{s["src_in"]}" data-track-index="1" data-has-audio="true" data-volume="1" playsinline></video>' for s in segs]
cam = [f'      tl.set("#cam", {{ scale: {s["scale"]} }}, {s["start"]});' for s in segs]
cam.append(f'      tl.fromTo("#cam", {{ scale: 1.0 }}, {{ scale: 1.06, duration: {end("h1")}, ease: "none", immediateRender: false }}, 0);')

FLASH = [(f"flash{i + 1}", st_(sid)) for i, sid in enumerate(["p1a", "p2a", "p3a", "p4a", "p5a", "t1", "c1", "c3"])]

SFX = [("sx-hook", "pop.mp3", 0.05, 0.35), ("sx-rm200", "pop.mp3", W("h1", 1.88), 0.4)]
for n, name, img, price, a, b in PRODUCTS:
    SFX.append((f"sx-w{n}", "whoosh.mp3", st_(a) - 0.25, 0.35))
    SFX.append((f"sx-card{n}", "whoosh-short.mp3", st_(a) + 0.9, 0.3))
    SFX.append((f"sx-price{n}", "pop.mp3", st_(a) + 1.45, 0.45))
SFX += [("sx-tw", "whoosh.mp3", st_("t1") - 0.25, 0.35)]
SFX += [(f"sx-tr{i}", "click-soft.mp3", st_("t1") + 0.3 + i * 0.22, 0.35) for i in range(5)]
SFX += [("sx-sum", "pop.mp3", st_("t1") + 1.55, 0.45), ("sx-ok", "sparkle.mp3", st_("t1") + 2.1, 0.35),
        ("sx-c1", "whoosh.mp3", st_("c1") - 0.25, 0.35), ("sx-vip", "pop.mp3", vip_at, 0.4),
        ("sx-rm1", "pop.mp3", rm1_at, 0.4), ("sx-c3", "whoosh.mp3", st_("c3") - 0.25, 0.35),
        ("sx-go", "sparkle.mp3", st_("c3") + 0.5, 0.35)]


def adur(fn):
    return float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0",
                                          os.path.join(P, "assets/sfx", fn)]).decode().strip())


lanes, sfx = [], []
for sid, fn, t0, vol in sorted(SFX, key=lambda x: x[2]):
    t0 = max(0, fr(t0)); d = fr(min(adur(fn), TOTAL - t0))
    lane = next((i for i, e in enumerate(lanes) if e <= t0), None)
    if lane is None:
        lanes.append(0); lane = len(lanes) - 1
    lanes[lane] = t0 + d
    sfx.append(f'      <audio id="{sid}" class="clip" src="assets/sfx/{fn}" data-start="{t0}" data-duration="{d}" data-track-index="{20 + lane}" data-volume="{vol}"></audio>')

hosts = [("hook", 2), ("products", 3), ("total", 4), ("cta", 5), ("captions", 6)]
host_html = "\n".join(
    f'      <div id="{n}" data-composition-id="{n}" data-composition-src="compositions/{n}.html" data-start="0" data-duration="{TOTAL}" '
    f'data-track-index="{tr}" data-track-kind="{"captions" if n == "captions" else "graphics"}" data-width="1080" data-height="1920" style="z-index:{5 + tr}"></div>'
    for n, tr in hosts)
host_html += "\n" + "\n".join(
    f'      <div id="{n}" data-composition-id="{n}" data-composition-src="compositions/{n}.html" data-start="{fr(t - 0.8 * 0.58)}" '
    f'data-duration="0.8" data-track-index="{10 + i}" data-track-kind="graphics" data-width="1080" data-height="1920" style="z-index:20"></div>'
    for i, (n, t) in enumerate(FLASH))

open(os.path.join(P, "index.html"), "w").write(f"""<!doctype html>
<html lang="ms">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=1080, height=1920" />
    <script src="https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js"></script>
    <style>
      :root {{{TOK}      --ground: #000;
      }}
      * {{ margin: 0; padding: 0; box-sizing: border-box; }}
      html, body {{ margin: 0; width: 1080px; height: 1920px; overflow: hidden; background: var(--ground); }}
      #root {{ position: relative; width: 100%; height: 100%; overflow: hidden; background: var(--ground); }}
      #cam {{ position: absolute; inset: 0; transform-origin: 50% 45%; }}
      #cam video {{ position: absolute; left: 0; top: 0; width: 1080px; height: 1920px; object-fit: cover; }}
    </style>
  </head>
  <body>
    <div id="root" data-composition-id="main" data-start="0" data-duration="{TOTAL}" data-width="1080" data-height="1920">
      <!-- Footage: one clip per kept take. Trim in Studio by dragging clip edges. -->
      <div id="cam">
{chr(10).join(videos)}
      </div>
{host_html}
{chr(10).join(sfx)}
    </div>
    <script>
      const tl = gsap.timeline({{ paused: true }});
{chr(10).join(cam)}
      tl.to({{}}, {{ duration: {TOTAL} }}, 0);
      window.__timelines["main"] = tl;
    </script>
  </body>
</html>
""")
json.dump(dict(total=TOTAL, segs=segs, words=[w["text"] for w in kept]), open(os.path.join(P, ".edl.json"), "w"), indent=1, ensure_ascii=False)
print("TOTAL", TOTAL, "sum", SUM)
