#!/usr/bin/env python3
"""Shopee For Youth — "sabun nak habis? beli kat Shopee": free shipping with ShopeeVIP, RM49 -> RM26.89,
then the Shopee For Youth pitch (VIP free 6 months, RM1 after, free ZUS with RM200 spend).
Usage: python3 -I build.py <words.json> <project_dir>
"""
import json, sys, html, os, re, math, subprocess

WJ, P = sys.argv[1], sys.argv[2]
FPS = 30
WORDS = json.load(open(WJ))
SRC_END = 57.55


def fr(t):
    return round(round(t * FPS) / FPS, 4)


def wat(t):
    return min(WORDS, key=lambda w: abs(w["start"] - t))


# (id, first_word_start, last_word_start, cam_scale)
EDL = [
    ("h1", 0.00, 3.62, 1.00),    # sabun kat rumah kalau nak habis, hampa jangan risau. tak payah start motor pergi kedai
    ("h2", 4.12, 8.42, 1.06),    # ni, hampa beli kat Shopee je ... harga dia memang berbaloi lah
    ("s1", 9.36, 15.20, 1.00),   # dia ada free shipping tau. kalau join ShopeeVIP free shipping, kalau tak bayar RM5 lebih
    ("s2", 16.82, 22.36, 1.00),  # tengok total dia: harga asal RM49, dengan ShopeeVIP jimat banyak
    ("s3", 22.84, 26.28, 1.06),  # last-last hampa dapat RM26.89. banyak jimat dia   (cut: "ha, mengarut dah")
    ("y1a", 26.40, 33.58, 1.00), # ni khas untuk Shopee For Youth, register, umur 18 hingga 24, Gen Z
    ("y1b", 33.86, 37.00, 1.08), # memang sangat-sangat untung, Shopee pun tengah ada diskaun sekarang
    ("v1", 37.20, 42.22, 1.00),  # kalau hampa join, register Shopee For Youth, free 6 bulan ShopeeVIP
    ("v2", 42.68, 47.20, 1.08),  # selepas habis 6 bulan, bulan berikutnya bayar RM1 je, memang berbaloi
    ("z1", 48.02, 53.24, 1.00),  # belanja RM200 kat Shopee, dapat free ZUS lagi
    ("c1", 53.50, 56.06, 1.06),  # nak dapat? sign up sekarang Shopee For Youth
]

segs, f = [], 0
for sid, a, b, sc in EDL:
    w0, w1 = wat(a), wat(b)
    i0, i1 = WORDS.index(w0), WORDS.index(w1)
    prev_end = WORDS[i0 - 1]["end"] if i0 > 0 else 0
    next_start = WORDS[i1 + 1]["start"] if i1 + 1 < len(WORDS) else 1e9
    a = max(0, min(w0["start"] - 0.02, max(w0["start"] - 0.07, prev_end + 0.02)))
    b = max(w1["start"] + 0.15, min(min(w1["end"], w1["start"] + 1.2) + 0.1, next_start - 0.03))
    if sid == "c1":
        b = 57.4  # hold the last line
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
FIX = {"ampun": "hampa", "zoos": "ZUS", "channel": None, "youth": "Youth", "shopeevip": "ShopeeVIP", "vip": "VIP",
       "shopee": "Shopee", "ha": None}
BY_TIME = {21.42: None, 35.18: "Shopee", 46.04: "bayar", 53.98: "dapat?", 55.34: None, 55.42: "Shopee", 55.82: None,
           55.9: "for", 56.06: "Youth", 23.24: "kali,"}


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
            if s["id"] == "c1":
                continue
            if not txt or re.sub(r"[^\w]", "", txt).lower() in {"haha", "haa", "haaa", "ah", "ha", "ok"}:
                continue
            st = at(s["id"], w["start"])
            en = at(s["id"], min(w["end"], s["src_out"]))
            kept.append(dict(text=txt, start=st, end=max(en, st + 0.12), seg=s["id"]))
glued = []
for w in kept:
    if (w["text"][:1] in "-%." ) and glued and glued[-1]["seg"] == w["seg"]:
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
    word = re.sub(r"[.,!]+$", "", w["text"]).upper()
    cid = f"cw{i:03d}"
    dk = " dk" if w["seg"] in ("s1", "s2", "s3") else ""  # over the white checkout screen: low, on a dark chip
    cap_items.append(f'    <div id="{cid}" class="cw{dk} clip" data-start="{st}" data-duration="{fr(en - st)}" data-track-index="0">'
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


Y = 860  # widget band: on the chest, under the face (face sits ~ y 360-720)
TRUCK = '<svg viewBox="0 0 24 24" width="40" height="40" fill="none" stroke="#2de2c8" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><path d="M2 6h12v10H2zM14 10h4l3 3v3h-7"/><circle cx="6" cy="17.5" r="1.8"/><circle cx="17" cy="17.5" r="1.8"/></svg>'
CUP = '<svg viewBox="0 0 24 24" width="34" height="34" fill="none" stroke="#f5c542" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><path d="M6 8h12l-1.4 12H7.4z"/><path d="M5 8h14M9 4h6l1 4H8z"/></svg>'


def reveal_rows(cid, rows):
    """hide rows at the widget's start, pop each on its word"""
    js = [f'    tl.set([{", ".join(chr(34) + "#" + r + chr(34) for r, _ in rows)}], {{ opacity: 0 }}, 0);']
    for r, t in rows:
        js.append(f'    tl.fromTo("#{r}", {{ opacity: 0, scale: 0.85 }}, {{ opacity: 1, scale: 1, duration: 0.35, ease: "back.out(1.8)" }}, {fr(t)});')
    return "\n".join(js)


# hook: sabun nak habis?
build_scene("hook", [
    (clip("hk-t", 0.0, end("h1"), '<div id="hk-t1">SABUN NAK HABIS?</div><div id="hk-t2" class="bub">JANGAN RISAU</div>', cls="ttl", style="top:240px"), "\n".join([
        f'    tl.fromTo("#hk-t1", {{ opacity: 0, scale: 1.3, filter: "blur(10px)" }}, {{ opacity: 1, scale: 1, filter: "blur(0px)", duration: 0.5, ease: "expo.out" }}, 0.05);',
        f'    tl.fromTo("#hk-t2", {{ opacity: 0, scale: 0.4 }}, {{ opacity: 1, scale: 1, duration: 0.5, ease: "back.out(1.8)" }}, {W("h1", 1.66)});',
        fade_out("#hk-t", end("h1"))])),
    pill("hk-shp", f'{CHECK}<span>Beli kat Shopee je!</span>', W("h2", 4.4), W("h2", 7.02) - W("h2", 4.4), 250),
    pill("hk-val", f'{STAR}<span>Harga memang berbaloi</span>', W("h2", 7.02), end("h2") - W("h2", 7.02), 250),
])

# checkout: free shipping + price
ship_rows = (f'<div class="hd">{TRUCK}<span style="color:#fff;font-weight:800">Penghantaran</span></div>'
             f'<div id="sh-r1" style="display:flex;justify-content:space-between;align-items:center;margin-top:16px;font-size:32px;font-weight:700">'
             f'<span>Dengan Shopee<span style="color:#ee4d2d">VIP</span></span><span style="font-family:var(--font-num);font-size:44px;color:var(--ok)">FREE</span></div>'
             f'<div id="sh-r2" style="display:flex;justify-content:space-between;align-items:center;margin-top:12px;font-size:32px;font-weight:700;color:var(--muted)">'
             f'<span>Tanpa VIP</span><span style="font-family:var(--font-num);font-size:44px;color:#ff6b5a">+RM5</span></div>')
sh0 = W("s1", 10.16) - 0.1
price_rows = (f'<div class="hd"><span style="color:#fff;font-weight:800">Total checkout</span></div>'
              f'<div id="pr-r1" style="display:flex;justify-content:space-between;align-items:center;margin-top:14px;font-size:32px;font-weight:700;color:var(--muted)">'
              f'<span>Harga asal</span><span style="font-family:var(--font-num);font-size:48px;text-decoration:line-through;text-decoration-color:#ff6b5a">RM49.00</span></div>'
              f'<div id="pr-r2" style="display:flex;justify-content:space-between;align-items:center;margin-top:6px;font-size:32px;font-weight:800">'
              f'<span>Hampa bayar</span><span class="big" style="font-size:84px;margin:0">RM26.89</span></div>'
              f'<div id="pr-r3" style="margin-top:10px;text-align:center"><span class="pill" style="background:var(--ok);color:#fff;font-size:32px">JIMAT RM27.01!</span></div>')
pr0 = W("s2", 18.46) - 0.1
build_scene("checkout", [
    (clip("sh", sh0, end("s1") - sh0, ship_rows, cls="widget", style="top:250px"),
     "\n".join([fade_in("#sh", sh0, y=-20), reveal_rows("sh", [("sh-r1", W("s1", 10.16)), ("sh-r2", W("s1", 14.54))]), fade_out("#sh", end("s1"))])),
    (clip("pr", pr0, end("s3") + 0.55 - pr0, price_rows, cls="widget", style="top:230px"),
     "\n".join([fade_in("#pr", pr0, y=-20), reveal_rows("pr", [("pr-r1", W("s2", 18.46)), ("pr-r2", W("s3", 23.86)), ("pr-r3", W("s3", 25.48))]),
                 fade_out("#pr", end("s3") + 0.55)])),
])

# Shopee For Youth pitch
vip0 = W("v1", 40.54)
build_scene("youth", [
    banner("yt-logo", "assets/img/sfy-logo.jpg", st_("y1a") + 0.6, W("y1a", 31.84) - st_("y1a") - 0.6, top=Y, width=700),
    pill("yt-age", f'{STAR}<span>Umur 18–24 · Gen Z</span>', W("y1a", 31.84), end("y1a") - W("y1a", 31.84), Y + 40),
    pill("yt-untung", f'{STAR}<span>Sangat-sangat untung!</span>', st_("y1b") + 0.1, end("y1b") - st_("y1b") - 0.1, Y + 40),
    pill("yt-reg", f'{CHECK}<span>Register Shopee For Youth</span>', st_("v1") + 0.1, vip0 - st_("v1") - 0.1, Y + 40),
    widget("yt-vip", '<div class="hd"><span style="color:#fff;font-weight:800">Shopee<span style="color:#ee4d2d">VIP</span></span></div>'
           '<div class="big" style="font-size:88px">PERCUMA</div>'
           '<div style="text-align:center;font-size:32px;font-weight:700">6 bulan pertama</div>',
           vip0, end("v1") - vip0, top=1440),
    widget("yt-rm1", '<div class="hd"><span>Lepas 6 bulan</span></div><div class="big" style="font-size:100px">RM1 <span style="font-size:44px;color:#fff">/ bulan</span></div>',
           W("v2", 44.56), end("v2") - W("v2", 44.56), top=Y),
    widget("yt-zus", f'<div class="hd">{CUP}<span>Belanja RM200 di Shopee</span></div><div class="big" style="font-size:90px">FREE</div>'
           '<div style="text-align:center;font-size:34px;font-weight:800">ZUS Coffee</div>',
           W("z1", 50.84), end("z1") - W("z1", 50.84), top=Y),
])

build_scene("cta", [
    banner("ct-poster", "assets/img/sfy-poster.jpg", st_("c1") + 0.05, TOTAL - st_("c1") - 0.05, top=820, width=420),
    pill("ct-go", f'{TAP}<span>Sign up Shopee For Youth</span>', st_("c1") + 0.5, TOTAL - st_("c1") - 0.5, 1380),
])

write("captions.html", scene("captions", f"""
    #root {{ position: absolute; inset: 0; pointer-events: none; {TOK} }}
    .cw {{ position: absolute; left: 0; width: 1080px; top: 1250px; text-align: center; }}
    .cw span {{ display: inline-block; font-family: "Archivo Black", var(--font-ui); font-size: 62px; color: #fff; text-transform: uppercase;
      letter-spacing: .01em; -webkit-text-stroke: 2px rgba(0,0,0,.55); paint-order: stroke fill; text-shadow: 0 3px 0 rgba(0,0,0,.4), 0 8px 24px rgba(0,0,0,.6); }}
    .cw.dk {{ top: 1600px; }}
    .cw.dk span {{ padding: 8px 26px 10px; border-radius: 18px; background: rgba(17,17,17,.86); text-shadow: none; -webkit-text-stroke: 0; }}
""", "\n".join(cap_items), "\n".join(cap_js)))

# ---------------------------------------------------------------- index
videos = [f'        <video id="{s["id"]}" class="clip seg" src="assets/raw.mp4" data-start="{s["start"]}" data-duration="{s["dur"]}" '
          f'data-media-start="{s["src_in"]}" data-track-index="1" data-has-audio="true" data-volume="1" playsinline></video>' for s in segs]
cam = [f'      tl.set("#cam", {{ scale: {s["scale"]} }}, {s["start"]});' for s in segs]
cam.append(f'      tl.fromTo("#cam", {{ scale: 1.0 }}, {{ scale: 1.06, duration: {end("h1")}, ease: "none", immediateRender: false }}, 0);')
VIP_IN, VIP_OUT = vip0 - 0.1, end("v1")
cutaway = (f'      <video id="vipcut" class="clip" src="assets/vip.mp4" data-start="{fr(VIP_IN)}" data-duration="{fr(VIP_OUT - VIP_IN)}" '
           f'data-media-start="1.5" data-track-index="8" muted playsinline style="position:absolute;left:0;top:-130px;width:1080px;height:2367px;object-fit:cover;object-position:50% 0%;z-index:8"></video>')
# clear close-up of the checkout screen replaces the blown-out phone shots (his voice stays from the main take)
CK_END = 12.45  # screen recording of the checkout (silent); his voice stays from the main take
B2_MEDIA = 7.0   # skip ahead so the payment summary is up while he reads the total
b1 = (st_("s1"), end("s1") - st_("s1"), 0.0)
b2 = (st_("s2"), CK_END - B2_MEDIA, B2_MEDIA)
hold0 = fr(b2[0] + b2[1])
for i, (t0, d, m) in enumerate((b1, b2)):
    cutaway += (f'\n      <video id="ck{i + 1}" class="clip ck" src="assets/checkout.mp4" data-start="{fr(t0)}" data-duration="{fr(d)}" '
                f'data-media-start="{round(m, 3)}" data-track-index="7" muted playsinline></video>')
# hold the summary screen (last frame) to the end of the checkout part
cutaway += (f'\n      <img id="ck3" class="clip ck" src="assets/img/checkout-summary.jpg" alt="" data-start="{hold0}" '
            f'data-duration="{fr(end("s3") - hold0)}" data-track-index="7"/>')
cam.append(f'      tl.fromTo(".ck", {{ scale: 1.0 }}, {{ scale: 1.05, duration: {fr(end("s3") - st_("s1"))}, ease: "none", immediateRender: false }}, {st_("s1")});')

FLASH = [(f"flash{i + 1}", st_(sid)) for i, sid in enumerate(["s1", "y1a", "v2", "z1", "c1"])]

SFX = [("sx-hook", "pop.mp3", 0.05, 0.35), ("sx-risau", "pop.mp3", W("h1", 1.66), 0.4),
       ("sx-shp", "pop.mp3", W("h2", 4.4), 0.35), ("sx-val", "pop.mp3", W("h2", 7.02), 0.35),
       ("sx-s1", "whoosh.mp3", st_("s1") - 0.25, 0.35), ("sx-free", "pop.mp3", W("s1", 12.24), 0.45), ("sx-rm5", "click-soft.mp3", W("s1", 14.54), 0.45),
       ("sx-pr", "whoosh-short.mp3", st_("s2"), 0.3), ("sx-49", "click-soft.mp3", W("s2", 18.86), 0.45),
       ("sx-2689", "pop.mp3", W("s3", 23.86), 0.45), ("sx-jimat", "sparkle.mp3", W("s3", 25.48), 0.35),
       ("sx-y1", "whoosh.mp3", st_("y1a") - 0.25, 0.35), ("sx-logo", "whoosh-short.mp3", st_("y1a") + 0.6, 0.3),
       ("sx-age", "pop.mp3", W("y1a", 31.84), 0.4), ("sx-untung", "sparkle.mp3", st_("y1b") + 0.1, 0.3),
       ("sx-reg", "pop.mp3", st_("v1") + 0.1, 0.35), ("sx-vip", "whoosh.mp3", vip0 - 0.3, 0.35),
       ("sx-v2", "whoosh.mp3", st_("v2") - 0.25, 0.3), ("sx-rm1", "pop.mp3", W("v2", 44.56), 0.4),
       ("sx-z1", "whoosh.mp3", st_("z1") - 0.25, 0.35), ("sx-zus", "pop.mp3", W("z1", 50.84), 0.4),
       ("sx-c1", "whoosh.mp3", st_("c1") - 0.25, 0.35), ("sx-go", "sparkle.mp3", st_("c1") + 0.5, 0.35)]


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

hosts = [("hook", 2), ("checkout", 3), ("youth", 4), ("cta", 5), ("captions", 6)]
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
      .ck {{ position: absolute; left: 0; top: 0; width: 1080px; height: 1920px; object-fit: cover; object-position: 50% 100%; z-index: 1; transform-origin: 50% 60%; }}
    </style>
  </head>
  <body>
    <div id="root" data-composition-id="main" data-start="0" data-duration="{TOTAL}" data-width="1080" data-height="1920">
      <!-- Footage: one clip per kept take. Trim in Studio by dragging clip edges. -->
      <div id="cam">
{chr(10).join(videos)}
      </div>
{cutaway}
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
print("TOTAL", TOTAL)
