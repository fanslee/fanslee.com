# -*- coding: utf-8 -*-
"""生成 fanslee 频道页：沿用 fanslee.com 首页视觉体系。"""
from pathlib import Path

BASE = Path(__file__).resolve().parent.parent
(BASE / "assets").mkdir(exist_ok=True)

CSS = r"""
        *, *::before, *::after { margin:0; padding:0; box-sizing:border-box; }
        :root{
            --green:#20c997; --green-d:#159a76; --green-l:#e8f8f3;
            --ink:#243b53; --ink-2:#486581; --muted:#7b8ca3;
            --line:#e3edf5; --bg1:#eef3f8; --bg2:#dce8f2; --card:#ffffff;
            --amber:#f0a020; --red:#e5534b; --blue:#3b82f6; --purple:#8b6ce0;
            --shadow:0 10px 30px rgba(32,90,120,.10); --radius:18px;
        }
        html{ scroll-behavior:smooth; }
        body{
            font-family:-apple-system,BlinkMacSystemFont,"Segoe UI","PingFang SC","Microsoft YaHei",Roboto,sans-serif;
            background:linear-gradient(135deg,var(--bg1) 0%,var(--bg2) 100%);
            color:var(--ink); line-height:1.75; min-height:100vh; padding:20px;
            -webkit-font-smoothing:antialiased;
        }
        .container{ max-width:1080px; width:100%; margin:0 auto; background:var(--card);
            border-radius:24px; box-shadow:var(--shadow); animation:fadeIn .8s ease-out; }
        @keyframes fadeIn{ from{opacity:0;transform:translateY(18px)} to{opacity:1;transform:none} }
        header{ background:linear-gradient(135deg,#20c997 0%,#17a583 100%); color:#fff;
            padding:42px 28px 34px; text-align:center; position:relative; overflow:hidden;
            border-radius:24px 24px 0 0; }
        header::after{ content:"";position:absolute;inset:0;pointer-events:none;
            background:radial-gradient(circle at 85% -10%,rgba(255,255,255,.22),transparent 45%),
                       radial-gradient(circle at 8% 110%,rgba(255,255,255,.15),transparent 40%); }
        .profile-img{ position:relative;z-index:1; }
        .fanslee-logo{ display:block; width:104px;height:104px;margin:0 auto 16px;
            border-radius:50%; object-fit:cover;
            box-shadow:0 8px 20px rgba(0,0,0,.18), 0 0 0 3px rgba(255,255,255,.4); }
        header h1{ position:relative;z-index:1; font-size:2.1rem;font-weight:800;letter-spacing:.5px;margin-bottom:6px; }
        .kicker{ position:relative;z-index:1; display:inline-block; font-size:.82rem;font-weight:600;
            background:rgba(255,255,255,.2);border:1px solid rgba(255,255,255,.35);
            padding:5px 16px;border-radius:50px;margin-bottom:12px; }
        .title{ position:relative;z-index:1; font-size:1.05rem;opacity:.95;margin-bottom:4px; }
        .lead-sub{ position:relative;z-index:1; font-size:.9rem;opacity:.85;max-width:620px;margin:0 auto; }
        .home-link{ position:absolute;z-index:2;right:22px;top:18px;color:#fff;text-decoration:none;
            font-size:.78rem;font-weight:700;background:rgba(255,255,255,.18);
            border:1px solid rgba(255,255,255,.35);padding:5px 12px;border-radius:50px; }
        .home-link:hover{ background:rgba(255,255,255,.32); }
        .nav-wrap{ position:sticky;top:0;z-index:50;background:rgba(255,255,255,.94);backdrop-filter:blur(10px);
            border-bottom:1px solid var(--line);transition:box-shadow .25s ease,background .25s ease; }
        .nav-wrap.is-stuck{ background:rgba(255,255,255,.97);box-shadow:0 8px 24px rgba(30,70,100,.12);
            border-bottom-color:transparent; }
        .category-nav{ display:flex;gap:8px;overflow-x:auto;padding:12px 18px;scrollbar-width:none;scroll-behavior:smooth; }
        .category-nav::-webkit-scrollbar{ display:none; }
        .category-link{ flex:0 0 auto;text-decoration:none;white-space:nowrap;
            font-size:.9rem;font-weight:600;color:var(--green-d);
            border:1.5px solid var(--green);border-radius:50px;padding:8px 18px;transition:all .25s ease; }
        .category-link .n{ opacity:.6;margin-right:4px;font-size:.8rem; }
        .category-link:hover{ background:var(--green-l); }
        .category-link.active{ background:var(--green);color:#fff;box-shadow:0 4px 12px rgba(32,201,151,.35); }
        .category-link.active .n{ opacity:.85;color:#fff; }
        main{ padding:8px 26px 30px; }
        .intro{ text-align:center;padding:30px 10px 8px; }
        .intro h2{ font-size:1.5rem;color:var(--ink);margin-bottom:8px; }
        .intro p{ color:var(--ink-2);max-width:680px;margin:0 auto;font-size:.96rem; }
        .intro .hint{ display:inline-flex;align-items:center;gap:8px;margin-top:14px;background:var(--green-l);
            color:var(--green-d);font-size:.84rem;font-weight:600;padding:8px 16px;border-radius:50px; }
        .section{ scroll-margin-top:70px;padding:34px 0 30px;border-bottom:1px dashed var(--line); }
        .section:last-child{ border-bottom:none; }
        .sec-head{ display:flex;align-items:center;gap:14px;margin-bottom:22px; }
        .sec-badge{ flex:0 0 auto;width:52px;height:52px;border-radius:14px;
            background:linear-gradient(135deg,var(--green),var(--green-d));color:#fff;
            display:flex;align-items:center;justify-content:center;font-size:1.3rem;font-weight:800;
            box-shadow:0 6px 16px rgba(32,201,151,.3); }
        .sec-titles h3{ font-size:1.35rem;line-height:1.35; }
        .sec-titles p{ color:var(--muted);font-size:.88rem;margin-top:2px; }
        .figure{ background:linear-gradient(135deg,#f7fbfd,#f1f7fa);border:1px solid var(--line);
            border-radius:var(--radius);padding:20px;margin-bottom:18px; }
        .figure-title{ font-size:.8rem;color:var(--muted);font-weight:700;letter-spacing:.5px;margin-bottom:12px; }
        .figure-title i{ color:var(--green); }
        .table-scroll{ overflow-x:auto;border-radius:14px;border:1px solid var(--line);background:#fff; }
        table{ width:100%;border-collapse:collapse;font-size:.88rem;min-width:520px; }
        th{ background:var(--green-l);color:var(--green-d);font-weight:700;text-align:left;padding:12px 14px;white-space:nowrap; }
        td{ padding:12px 14px;border-top:1px solid var(--line);color:var(--ink-2);vertical-align:top; }
        tr:hover td{ background:#fbfdfe; }
        td b{ color:var(--ink); }
        .steps{ position:relative;padding-left:8px; }
        .steps::before{ content:"";position:absolute;left:26px;top:18px;bottom:18px;width:2px;
            background:linear-gradient(var(--green),#cceede); }
        .step{ position:relative;display:flex;gap:18px;margin-bottom:20px; }
        .step:last-child{ margin-bottom:0; }
        .step-num{ flex:0 0 auto;width:38px;height:38px;border-radius:50%;background:#fff;
            border:2px solid var(--green);color:var(--green-d);display:flex;align-items:center;justify-content:center;
            font-weight:800;font-size:.9rem;box-shadow:0 3px 10px rgba(32,201,151,.2); }
        .step-content{ padding-top:4px; }
        .step-content h4{ font-size:1rem;margin-bottom:3px; }
        .step-content p{ color:var(--ink-2);font-size:.9rem; }
        .cards{ display:grid;grid-template-columns:repeat(auto-fit,minmax(230px,1fr));gap:14px; }
        .app-card{ background:#fff;border:1px solid var(--line);border-radius:16px;padding:18px;
            transition:transform .25s ease,box-shadow .25s ease,border-color .25s ease; }
        .app-card:hover{ transform:translateY(-5px);box-shadow:0 12px 26px rgba(30,70,100,.12);border-color:#cceede; }
        .app-top{ display:flex;align-items:center;gap:12px;margin-bottom:10px; }
        .app-logo{ flex:0 0 auto;width:44px;height:44px;border-radius:12px;display:flex;align-items:center;justify-content:center;
            color:#fff;font-size:1.15rem;background:linear-gradient(135deg,var(--green),var(--green-d)); }
        .app-logo.blue{ background:linear-gradient(135deg,#3b82f6,#1d5b96); }
        .app-logo.amber{ background:linear-gradient(135deg,#f0a020,#d98214); }
        .app-logo.purple{ background:linear-gradient(135deg,#8b6ce0,#6f52c4); }
        .app-name{ font-weight:700;font-size:1rem;line-height:1.25; }
        .app-name small{ display:block;font-weight:500;color:var(--muted);font-size:.76rem; }
        .app-card p{ font-size:.86rem;color:var(--ink-2); }
        .tags{ display:flex;flex-wrap:wrap;gap:6px;margin-top:10px; }
        .tag{ font-size:.7rem;font-weight:600;color:var(--green-d);background:var(--green-l);padding:3px 9px;border-radius:50px; }
        .callout{ display:flex;gap:12px;background:#fff8ec;border:1px solid #f6dfb6;border-left:4px solid var(--amber);
            border-radius:12px;padding:14px 16px;margin-top:16px;font-size:.9rem;color:#8a5a12; }
        .callout i{ flex:0 0 auto;font-size:1.1rem;margin-top:2px; }
        .callout strong{ display:block;margin-bottom:2px;color:#7a4d0b; }
        .callout.risk{ background:#fff2f1;border-color:#f6c9c6;border-left-color:var(--red);color:#9a342f; }
        .callout.risk strong{ color:#8f2b25; }
        .callout.tip{ background:#eef7ff;border-color:#c9e2f7;border-left-color:var(--blue);color:#1d5b96; }
        .callout.tip strong{ color:#174b7c; }
        .callout.ok{ background:#eefbf6;border-color:#cceede;border-left-color:var(--green);color:var(--green-d); }
        .callout.ok strong{ color:var(--green-d); }
        .def{ background:linear-gradient(135deg,#f0fbf7,#e6f7f1);border:1px solid #cceede;border-radius:16px;
            padding:18px 20px;margin-bottom:16px; }
        .def h4{ color:var(--green-d);font-size:1.05rem;margin-bottom:8px;display:flex;align-items:center;gap:8px; }
        .def p{ font-size:.93rem;color:var(--ink-2); }
        .def .en{ font-size:.78rem;color:var(--muted); }
        .kv{ display:grid;grid-template-columns:repeat(auto-fit,minmax(180px,1fr));gap:12px;margin-top:16px; }
        .kv div{ background:#fff;border:1px solid var(--line);border-radius:12px;padding:12px 14px; }
        .kv b{ display:block;color:var(--green-d);font-size:.9rem;margin-bottom:2px; }
        .kv span{ font-size:.82rem;color:var(--ink-2); }
        .channels{ display:grid;grid-template-columns:repeat(auto-fit,minmax(300px,1fr));gap:16px; }
        .channel-card{ display:block;text-decoration:none;color:inherit;background:#fff;border:1px solid var(--line);
            border-radius:18px;padding:22px;transition:transform .25s ease,box-shadow .25s ease,border-color .25s ease; }
        .channel-card:hover{ transform:translateY(-6px);box-shadow:0 16px 32px rgba(30,70,100,.14);border-color:#cceede; }
        .ch-top{ display:flex;align-items:center;gap:14px;margin-bottom:10px; }
        .ch-icon{ width:54px;height:54px;flex:0 0 auto;border-radius:16px;background:linear-gradient(135deg,var(--green),var(--green-d));
            color:#fff;display:flex;align-items:center;justify-content:center;font-size:1.4rem;
            box-shadow:0 6px 16px rgba(32,201,151,.3); }
        .ch-icon.blue{ background:linear-gradient(135deg,#3b82f6,#1d5b96);box-shadow:0 6px 16px rgba(59,130,246,.25); }
        .ch-icon.amber{ background:linear-gradient(135deg,#f0a020,#d98214);box-shadow:0 6px 16px rgba(240,160,32,.25); }
        .ch-icon.purple{ background:linear-gradient(135deg,#8b6ce0,#6f52c4);box-shadow:0 6px 16px rgba(139,108,224,.25); }
        .ch-title{ font-size:1.2rem;font-weight:800;line-height:1.3; }
        .ch-title small{ display:block;font-size:.74rem;font-weight:600;color:var(--muted);letter-spacing:.5px; }
        .ch-desc{ font-size:.9rem;color:var(--ink-2);min-height:52px; }
        .ch-link{ display:inline-flex;align-items:center;gap:6px;margin-top:14px;font-size:.8rem;font-weight:700;
            color:var(--green-d);background:var(--green-l);padding:6px 14px;border-radius:50px; }
        .channel-card:hover .ch-link{ background:var(--green);color:#fff; }
        .check-list{ list-style:none;display:grid;grid-template-columns:repeat(auto-fit,minmax(260px,1fr));gap:10px;margin-top:8px; }
        .check-list li{ background:#fff;border:1px solid var(--line);border-radius:12px;padding:10px 14px;
            font-size:.88rem;color:var(--ink-2);display:flex;gap:9px;align-items:flex-start; }
        .check-list i{ color:var(--green);margin-top:4px; }
        .source-note{ font-size:.76rem;color:var(--muted);margin-top:12px; }
        .source-note a{ color:var(--green-d); }
        .contact{ background:linear-gradient(135deg,#f4f9fc,#eef5fa);text-align:center;padding:34px 24px 40px;
            border-top:1px solid var(--line);border-radius:0 0 24px 24px; }
        .contact h3{ font-size:1.2rem;margin-bottom:6px; }
        .contact p{ color:var(--muted);font-size:.9rem;margin-bottom:6px; }
        .btn{ display:inline-block;margin-top:14px;background:linear-gradient(135deg,var(--green),var(--green-d));color:#fff;
            text-decoration:none;font-size:.88rem;font-weight:700;padding:10px 22px;border-radius:50px;
            box-shadow:0 8px 18px rgba(32,201,151,.3);transition:transform .25s ease,box-shadow .25s ease; }
        .btn:hover{ transform:translateY(-3px);box-shadow:0 14px 28px rgba(32,201,151,.42); }
        .fineprint{ font-size:.74rem;color:var(--muted);margin-top:20px;max-width:680px;margin-left:auto;margin-right:auto; }
        .back-to-top{ position:fixed;bottom:26px;right:26px;width:52px;height:52px;border-radius:50%;
            background:var(--green);color:#fff;border:none;cursor:pointer;font-size:1.1rem;
            box-shadow:0 8px 20px rgba(32,201,151,.4);opacity:0;visibility:hidden;transition:all .25s ease; }
        .back-to-top.show{ opacity:1;visibility:visible; }
        .back-to-top:hover{ transform:translateY(-4px); }
        @media (max-width:640px){
            body{ padding:8px; }
            .container{ border-radius:16px; }
            header{ padding:34px 18px 28px;border-radius:16px 16px 0 0; }
            header h1{ font-size:1.7rem; }
            .fanslee-logo{ width:84px;height:84px; }
            .home-link{ right:12px;top:12px;font-size:.7rem; }
            main{ padding:6px 16px 24px; }
            .intro h2{ font-size:1.3rem; }
            .sec-head{ align-items:flex-start; }
            .sec-badge{ width:44px;height:44px;font-size:1.05rem; }
            .sec-titles h3{ font-size:1.15rem; }
            .channels{ grid-template-columns:1fr; }
            .contact{ border-radius:0 0 16px 16px;padding:28px 16px 32px; }
        }
        @media (prefers-reduced-motion:reduce){
            *,*::before,*::after{ animation-duration:.01ms !important;transition-duration:.01ms !important;scroll-behavior:auto !important; }
        }
"""

JS = r"""
    (function(){
        var navWrap = document.getElementById('navWrap');
        var links = Array.prototype.slice.call(document.querySelectorAll('.category-link[href^="#"]'));
        var sections = links.map(function(a){ return document.querySelector(a.getAttribute('href')); }).filter(Boolean);
        function onScroll(){
            if(navWrap){ navWrap.classList.toggle('is-stuck', window.scrollY > 10); }
            var btn = document.getElementById('backToTop');
            if(btn){ btn.classList.toggle('show', window.scrollY > 400); }
            var y = window.scrollY + 120, current = sections[0];
            sections.forEach(function(s){ if(s && s.offsetTop <= y){ current = s; } });
            links.forEach(function(a){ a.classList.toggle('active', current && a.getAttribute('href') === '#'+current.id); });
        }
        window.addEventListener('scroll', onScroll, {passive:true});
        onScroll();
        var btn = document.getElementById('backToTop');
        if(btn){ btn.addEventListener('click', function(){ window.scrollTo({top:0,behavior:'smooth'}); }); }
    })();
"""

CHANNELS = [
    ("00", "频道总览", "index.html", "fas fa-th-large", ""),
    ("01", "跨境冲浪", "net.html", "fas fa-globe-asia", "blue"),
    ("02", "跨境电商", "shop.html", "fas fa-shopping-cart", "amber"),
    ("03", "跨境旅游", "travel.html", "fas fa-plane", "purple"),
    ("04", "跨境投资", "invest.html", "fas fa-chart-line", ""),
]

# 目录调整后：频道页位于各自子目录的 index.html，美股入门移至 usstocks/
URLS = {
    "index.html": "index.html",
    "net.html": "net/",
    "shop.html": "shop/",
    "travel.html": "travel/",
    "invest.html": "invest/",
}


def sec(num, title, desc, body):
    return f"""
            <section class="section" id="s{num}">
                <div class="sec-head">
                    <div class="sec-badge">{num}</div>
                    <div class="sec-titles"><h3>{title}</h3><p>{desc}</p></div>
                </div>
                <div class="sec-body">{body}</div>
            </section>"""


def callout(kind, title, text):
    icon = {"risk": "fas fa-triangle-exclamation", "tip": "fas fa-lightbulb", "ok": "fas fa-circle-check"}.get(kind, "fas fa-circle-info")
    return f'<div class="callout {kind}"><i class="{icon}"></i><div><strong>{title}</strong>{text}</div></div>'


def steps(items):
    body = "".join(
        f'<div class="step"><div class="step-num">{i}</div><div class="step-content"><h4>{t}</h4><p>{d}</p></div></div>'
        for i, (t, d) in enumerate(items, 1)
    )
    return f'<div class="steps">{body}</div>'


def cards(items):
    body = ""
    for icon, tone, name, sub, desc, tags in items:
        tag_html = "".join(f'<span class="tag">{t}</span>' for t in tags)
        body += f"""<div class="app-card"><div class="app-top">
            <div class="app-logo {tone}"><i class="{icon}"></i></div>
            <div class="app-name">{name}<small>{sub}</small></div></div>
            <p>{desc}</p><div class="tags">{tag_html}</div></div>"""
    return f'<div class="cards">{body}</div>'


def table(headers, rows):
    th = "".join(f"<th>{h}</th>" for h in headers)
    tr = "".join("<tr>" + "".join(f"<td>{c}</td>" for c in row) + "</tr>" for row in rows)
    return f'<div class="figure"><div class="figure-title"><i class="fas fa-table"></i> 对照表</div><div class="table-scroll"><table><thead><tr>{th}</tr></thead><tbody>{tr}</tbody></table></div></div>'


def kv(items):
    return '<div class="kv">' + "".join(f"<div><b>{t}</b><span>{d}</span></div>" for t, d in items) + "</div>"


def defbox(title, en, text):
    return f'<div class="def"><h4><i class="fas fa-book-open"></i>{title} <span class="en">{en}</span></h4><p>{text}</p></div>'


def checklist(items):
    return '<ul class="check-list">' + "".join(f'<li><i class="fas fa-circle-check"></i><span>{t}</span></li>' for t in items) + "</ul>"


def build(filename, kicker, h1, subtitle, lead, current, sections, extra_note=""):
    is_root = filename == "index.html"
    prefix = "" if is_root else "../"
    url = lambda f: prefix + URLS[f]
    nav = "".join(
        f'<a href="{url(f)}" class="category-link{" active" if f == current else ""}"><span class="n">{n}</span>{t}</a>'
        for n, t, f, _, _ in CHANNELS
    )
    note = f'<p class="fineprint">{extra_note}</p>' if extra_note else ""
    html = f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0, viewport-fit=cover">
<meta name="description" content="{h1}：{subtitle}。fanslee 李范思小白入门频道。">
<title>{h1} · fanslee李范思</title>
<link rel="icon" href="https://fanslee.com/favicon.ico" type="image/x-icon">
<link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.4.0/css/all.min.css">
<link rel="stylesheet" href="{prefix}assets/channel.css">
</head>
<body>
<div class="container">
    <header>
        <a class="home-link" href="https://fanslee.com/" target="_blank" rel="noopener">fanslee.com ↗</a>
        <div class="profile-img"><img class="fanslee-logo" src="{prefix}assets/fanslee-logo.png" alt="fanslee 李范思 Logo"></div>
        <span class="kicker"><i class="fas fa-book-open" style="margin-right:6px"></i>{kicker}</span>
        <h1>{h1}</h1>
        <p class="title">{subtitle}</p>
        <p class="lead-sub">{lead}</p>
    </header>
    <div class="nav-wrap" id="navWrap"><nav class="category-nav" aria-label="频道导航">{nav}</nav></div>
    <main>
        <div class="intro">
            <h2>{subtitle}</h2>
            <p>{lead}</p>
            <div class="hint"><i class="fas fa-mouse-pointer"></i>按顺序看下来，第一次不用求快，先看懂边界</div>
        </div>
        {''.join(sections)}
    </main>
    <div class="contact">
        <h3>看完一个频道，再去下一个</h3>
        <p>四个频道，一条主线：先把规则搞清楚，再谈工具和收益。</p>
        <a class="btn" href="{prefix}usstocks/" target="_blank" rel="noopener">回首页看美股入门 <i class="fas fa-arrow-up-right-from-square"></i></a>
        {note}
    </div>
</div>
<button class="back-to-top" id="backToTop" aria-label="回到顶部"><i class="fas fa-arrow-up"></i></button>
<script src="{prefix}assets/channel.js"></script>
</body>
</html>
"""
    html = html.replace("__USSTOCKS__", prefix + "usstocks/").replace("__HUB__", prefix + "index.html")
    out = BASE / filename if is_root else BASE / filename[:-5] / "index.html"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(html, encoding="utf-8")
    print("written:", out.relative_to(BASE).as_posix())


(BASE / "assets" / "channel.css").write_text(CSS, encoding="utf-8")
(BASE / "assets" / "channel.js").write_text(JS, encoding="utf-8")

# ---------------- index.html ----------------
channel_cards = ""
for num, name, href, icon, tone in CHANNELS[1:]:
    desc = {
        "net.html": "境内、企业、境外三种场景怎么上网才合规；境外 AI 怎么用才不踩数据安全的坑。",
        "shop.html": "买进来和卖出去是两条路：额度、税费、9610 四种监管方式，一次讲清。",
        "travel.html": "护照、签证、通信、支付、回国过关——第一次出境的行前地图。",
        "invest.html": "QDII、港股通、跨境理财通与境外券商，先分清哪条路属于你。",
    }[href]
    channel_cards += f"""<a class="channel-card" href="{URLS[href]}">
        <div class="ch-top"><div class="ch-icon {tone}"><i class="{icon}"></i></div>
        <div class="ch-title">{name}<small>CHANNEL {num}</small></div></div>
        <div class="ch-desc">{desc}</div>
        <span class="ch-link">进入频道 <i class="fas fa-arrow-right"></i></span></a>"""

build(
    "index.html", "小白入门 · 频道导航", "fanslee李范思", "跨境生活 · 从零开始",
    "把上网、买全球、去远方、投海外拆成四张图：先看规则，再看工具，最后看风险。",
    "index.html",
    [
        sec("1", "四个频道，一张地图", "不知道从哪开始？按你眼下最想解决的问题选一个。",
            f'<div class="channels">{channel_cards}</div>'),
        sec("2", "怎么选：按你的问题对号入座", "同一个「跨境」，目标不同，路径完全不同。",
            table(["你现在的问题", "先看哪个频道", "第一步做什么"], [
                ["想查资料、用境外 AI，但不知道网该怎么连", "<b>跨境冲浪</b>", "先分清境内、企业、境外三种场景"],
                ["想海淘，或者想把货卖到海外", "<b>跨境电商</b>", "先分清进口与出口，再选监管方式"],
                ["第一次出境，怕证件、钱、网络出问题", "<b>跨境旅游</b>", "先办护照，再查签证类型"],
                ["想配置海外资产，但不知道渠道是否合规", "<b>跨境投资</b>", "先看三条境内合规通道"],
            ])),
        sec("3", "四个频道共通的三条底线", "规则、资金、信息——任何频道都绕不开。",
            cards([
                ("fas fa-scale-balanced", "", "规则先看", "Compliance first", "国际联网、外汇、海关、证券都有明确边界。先问「能不能」，再问「怎么做」。", ["合规", "官方渠道"]),
                ("fas fa-shield-halved", "blue", "资金留痕", "Follow the money", "走本人账户、正规平台，保留合同与凭证。账户不在本人名下，风险就无法可控。", ["本人账户", "留凭证"]),
                ("fas fa-circle-info", "amber", "信息核实", "Verify, don't trust", "政策与平台规则会变。页面只做入门科普，落到行动前请以监管机构与官方公告为准。", ["以官方为准", "防诈骗"]),
            ]) + callout("tip", "一句话记住", "跨境不是「找捷径」，而是「选对通道」。选对通道，后面才谈得上效率。")),
    ],
    "本页为入门科普，不构成法律、投资、税务或医疗建议；政策与平台规则以官方最新公告为准。"
)

# ---------------- net.html ----------------
build(
    "net.html", "小白入门 · 跨境冲浪", "跨境冲浪", "上网与境外 AI，先讲边界再讲方法",
    "境内、企业、境外三种场景，路径完全不同。先搞懂哪条路合规，再看工具。",
    "net.html",
    [
        sec("1", "先划清边界：什么能做，什么不能做", "这一节决定后面所有操作的方向，别跳过。",
            defbox("什么是跨境联网", "Cross-border network access",
                   "指计算机或手机通过跨越国境的通信信道访问境外网络资源。我国对国际联网实行许可与统一管理，不是「装个工具」就能解决的事。")
            + callout("risk", "一条明确红线",
                      "《计算机信息网络国际联网管理暂行规定》要求：进行国际联网必须使用国家公用电信网提供的国际出入口信道，任何单位和个人不得自行建立或使用其他信道。违规可被责令停止联网、警告，并处 1.5 万元以下罚款、没收违法所得。")
            + callout("tip", "记一句话",
                      "个人在境内不要自行搭建或使用未经批准的跨境通道；企业因办公自用需要跨境联网，应向依法设置国际通信出入口局的基础电信企业租用。")),
        sec("2", "三种场景，三条路径", "「我在哪里、以什么身份、做什么事」决定了可用路径。",
            table(["场景", "你的身份", "合规路径", "关键提醒"], [
                ["人在境内 · 个人", "学生 / 普通用户", "<b>优先使用国内可用资源与正规平台</b>", "不要购买、搭建或分享未经批准的代理服务"],
                ["人在境内 · 企业", "跨境电商 / 外贸 / 远程协同", "<b>向持证运营商租用国际专线或合规 SD-WAN</b>", "仅供内部办公使用，不得转售或对外提供"],
                ["人在境外", "旅行 / 留学 / 外派", "<b>国际漫游、当地 SIM 或 eSIM</b>", "接入当地运营商网络，按当地法律与平台规则使用"],
            ]) + callout("ok", "别把两件事混为一谈",
                         "「网络通道合规」和「数据出境合规」是两件事。通道合法，不等于个人信息、重要数据可以无条件传到境外。")),
        sec("3", "团队要跨境办公，怎么落地", "五步走完，比到处问「哪个工具能用」更靠谱。",
            steps([
                ("写清楚用途和主体", "是内部办公、海外店铺后台，还是访问海外 SaaS？用途写清楚，后面选线路才有依据。"),
                ("找持牌的那一方", "向依法设置国际通信出入口局的基础电信企业，或其授权服务商租用国际专线 / 合规 SD-WAN。"),
                ("签合同、留档案", "明确用途仅限内部办公，保留用户档案、合同与费用凭证，不转售、不共享给无关人员。"),
                ("单独评估数据出境", "涉及个人信息或重要数据时，按《个人信息保护法》《数据安全法》判断安全评估、标准合同、认证或豁免情形。"),
                ("定期复核", "人员、业务、政策都会变。每半年复核一次线路用途、账号权限与数据流向。"),
            ]) + callout("tip", "企业最容易踩的坑",
                         "以为买了「企业 VPN」就万事大吉。若通道未经批准，或用于对外经营、连接境外业务平台，仍然可能违规。")),
        sec("4", "人在境外：三种上网方案对比", "落地前 10 分钟决定，能省掉一路的麻烦。",
            cards([
                ("fas fa-satellite-dish", "", "国际漫游", "运营商套餐", "出发前在运营商 App 开通，落地即用，不用换卡。", ["省事", "资费偏高"]),
                ("fas fa-sim-card", "blue", "当地 SIM 卡", "机场 / 便利店", "落地购买，价格通常更低，还能拿到当地号码用于注册与验证。", ["便宜", "需实名"]),
                ("fas fa-mobile-screen", "purple", "eSIM", "扫码启用", "确认手机支持 eSIM 与运营商覆盖，出发前装好，落地激活。", ["不换卡", "多国套餐"]),
            ]) + callout("tip", "回国前记得",
                         "关闭境外流量包自动续订、关闭不必要的订阅，退出境外平台账号；公共 Wi-Fi 下不要处理敏感操作。")),
        sec("5", "境外 AI：怎么用才稳", "工具只是工具，账号、数据与支付才是新手的真正门槛。",
            defbox("境外 AI 指什么", "Overseas AI tools",
                   "境外厂商提供的大模型与 AI 应用，例如 ChatGPT、Claude、Gemini 等。通常需要境外账号、订阅支付与稳定的网络环境。")
            + kv([
                ("账号", "用本人常用邮箱注册，不买卖、不共享账号；开启两步验证。"),
                ("数据", "不要上传身份证、合同、客户名单、未公开代码等敏感内容。"),
                ("支付", "订阅前确认币种、退款规则与自动续费；保留扣款凭证。"),
                ("企业", "优先走官方 API 或企业版，并落实数据出境与账号权限管理。"),
            ])
            + callout("risk", "别把公司资料丢进公开聊天框",
                      "公开对话窗口不等同于企业数据环境。涉及客户信息、财务数据、源代码时，先问公司合规负责人，再决定是否使用。")
            + table(["新手使用顺序", "怎么做"], [
                ["1 · 明确任务", "先写清楚你要它做什么，而不是先挑工具"],
                ["2 · 脱敏输入", "删掉姓名、电话、合同编号、内部数据"],
                ["3 · 交叉核对", "事实、日期、数字、法条一定回到官方来源核实"],
                ["4 · 不直接发布", "生成内容当作草稿，不原样对外发布"],
            ])),
        sec("6", "常见坑，提前绕开", "这些不是技术问题，大多是使用习惯问题。",
            cards([
                ("fas fa-user-slash", "", "来路不明的「机场」", "共享代理 / 免费节点", "可能盗取账号、劫持流量，还涉及未经批准信道的合规风险。", ["高风险", "别碰"]),
                ("fas fa-credit-card", "amber", "买卖账号与拼车订阅", "账号交易", "封号、资金损失、个人信息泄露都常见，售后几乎为零。", ["不划算", "无保障"]),
                ("fas fa-rotate", "blue", "自动续费", "订阅陷阱", "免费试用后默认扣款，忘记取消就会持续扣费。", ["设提醒", "留凭证"]),
                ("fas fa-wifi", "purple", "公共 Wi-Fi", "中间人攻击", "酒店、机场网络下避免登录网银和企业后台。", ["用流量", "开验证"]),
            ])),
        sec("7", "出发前 60 秒检查清单", "照着勾一遍，比临时抱佛脚有用。",
            checklist([
                "确认自己属于哪种场景，路径是否合规",
                "证件、保单、离线地图已备份到手机和邮箱",
                "境外流量包 / eSIM 已开通，自动续费已检查",
                "敏感资料不做输入，账号开启两步验证",
                "保存官方客服渠道，遇到封号先走官方申诉",
            ])),
    ],
    "本页为入门科普，不构成法律意见；跨境联网与数据出境请以主管部门及持证运营商的最新规定为准。"
)

# ---------------- shop.html ----------------
build(
    "shop.html", "小白入门 · 跨境电商", "跨境电商", "买进来和卖出去，是两条完全不同的路",
    "进口看额度与正面清单，出口看监管方式与收结汇。先分清方向，再看平台。",
    "shop.html",
    [
        sec("1", "先分清：你是买，还是卖", "方向不同，规则、税费、平台都不同。",
            cards([
                ("fas fa-box-open", "blue", "进口 · 海淘", "买进来", "消费者通过备案平台购买境外商品，核心看正面清单、三单比对与个人年度额度。", ["阳光海淘", "三单对碰"]),
                ("fas fa-truck-loading", "amber", "出口 · 卖全球", "卖出去", "卖家把货卖到境外，核心看 9610 / 9710 / 9810 / 1210 监管方式、收结汇与退税。", ["小包裹", "海外仓"]),
            ]) + callout("tip", "从哪开始",
                         "只是想买海外商品 → 看第 4 节；想做一门生意 → 从第 2 节开始看。")),
        sec("2", "出口四种监管方式，一次讲清", "代码看起来枯燥，但它决定了你怎么报关、怎么收钱。",
            table(["代码", "全称 / 定位", "适合谁", "一句话理解"], [
                ["<b>9610</b>", "跨境贸易电子商务 · B2C 零售出口", "平台卖家、独立站小包直邮", "清单核放、汇总申报，小批量多批次最常用"],
                ["<b>9710</b>", "跨境电商 B2B 直接出口", "阿里国际站等 B2B 订单", "企业对企业成交后直接报关出口"],
                ["<b>9810</b>", "跨境电商出口海外仓", "亚马逊 FBA、第三方海外仓", "先把货批量发到海外仓，下单后当地发货"],
                ["<b>1210</b>", "保税跨境贸易电子商务", "依托海关特殊监管区域", "先入保税仓，再按订单出区；进口侧也常用"],
            ]) + callout("ok", "近两年的便利化变化",
                         "9810 海外仓出口已实行「离境即退税」（国家税务总局 2025 年第 3 号公告）；2026 年出台出口退运商品税收优惠（财政部、海关总署、税务总局 2026 年第 16 号公告）；2026 年 4 月 1 日起，9610 商品跨关区退货在全国海关推广（海关总署 2026 年第 24 号公告）。")),
        sec("3", "小团队起步五步", "别一上来就铺十个平台，先把闭环跑通。",
            steps([
                ("定位与选品", "先看目的国标准：电器认证、儿童玩具安全、化妆品成分。知识产权是红线，仿牌与「同款」不要碰。"),
                ("主体与平台", "根据业务选择个体工商户或企业主体，完成平台入驻与海关信息登记 / 注册登记。"),
                ("物流与报关", "订单、支付单、物流单「三单」要一致；9610 可用清单核放、汇总申报。"),
                ("收结汇与税务", "用本人 / 本企业账户收款，如实申报；出口退税、无票免税等按实际业务适用。"),
                ("售后与退运", "提前想好退货路径。跨关区退货与海外仓退运已有便利化政策，但要按规则操作。"),
            ])),
        sec("4", "进口海淘：额度与税费一次讲清", "这些数字来自海关公开口径，买之前先心里有数。",
            kv([
                ("单次限值", "人民币 5000 元；超过但低于年度限值且订单仅一件时，可按货物税率全额征税。"),
                ("年度限值", "每人每年人民币 26000 元，额度可在「掌上海关」App / 小程序或单一窗口查询。"),
                ("关税", "限值以内的跨境电商零售进口商品，关税税率暂设为 0%。"),
                ("进口环节税", "增值税、消费税取消免征税额，暂按法定应纳税额的 70% 征收。"),
                ("正面清单", "商品须在《跨境电子商务零售进口商品清单》内，目前约 1476 个税号。"),
                ("不得转售", "已购买的跨境电商零售进口商品不得进入国内市场再次销售。"),
            ]) + callout("risk", "三个常见误区",
                         "一是以为「免关税＝不用交税」；二是把个人年度额度借给别人刷单；三是忽略身份信息被盗用。发现异常消费记录可拨海关 12360 反映。")
            + '<p class="source-note">来源：<a href="http://www.customs.gov.cn/customs/2026-01/13/article_2026041015241877353.html" target="_blank" rel="noopener">海关总署 · 海关政策直通车</a>、财政部关税司公开答复。</p>'),
        sec("5", "成本清单：别只算货款", "把隐性成本摊开，才知道利润到底在哪。",
            table(["成本项", "怎么算", "新手提醒"], [
                ["平台佣金", "按平台类目与费率规则", "上架前先看清佣金、月租与活动费用"],
                ["头程与尾程物流", "小包直邮 / 专线 / 海外仓", "时效与成本往往成反比，退货成本另算"],
                ["关税与进口环节税", "按目的国与品类规则", "申报价值要真实，低报风险很高"],
                ["退货与损耗", "退货率 × 单件成本", "服装、鞋类尤其要预留退货预算"],
                ["营销与内容", "广告、素材、测评合规", "海外广告对功效宣称、儿童内容监管严格"],
                ["工具与人力", "ERP、翻译、客服", "订单量小的时候，先手工跑通再上系统"],
            ])),
        sec("6", "新手最容易踩的四个坑", "都是可以提前避开的。",
            cards([
                ("fas fa-copyright", "", "仿牌与侵权", "知识产权", "「同款」「平替」在海外非常敏感，可能被封店、冻结资金甚至诉讼。", ["零容忍", "先查证"]),
                ("fas fa-bullhorn", "amber", "夸大宣传", "广告合规", "医疗功效、绝对化用语在部分国家会被重罚。", ["按当地法", "留证据"]),
                ("fas fa-file-circle-question", "blue", "买单报关", "申报不实", "资金与报关金额必须匹配，四流不一致风险很高。", ["如实申报", "对公收汇"]),
                ("fas fa-id-card", "purple", "借用身份额度", "个人额度", "个人年度额度属于自己，出借、盗用都可能出问题。", ["本人使用", "定期查询"]),
            ]) + callout("risk", "一句话", "跨境电商的门槛不在「能不能上架」，而在「能不能长期合规地做下去」。")),
    ],
    "本页为入门科普，不构成税务、法律或经营建议；海关监管、税收与平台规则请以官方最新公告为准。"
)

# ---------------- travel.html ----------------
build(
    "travel.html", "小白入门 · 跨境旅游", "跨境旅游", "第一次出境，把不确定变成清单",
    "护照、签证、通信、支付、回国过关——按顺序准备，第一次也能很稳。",
    "travel.html",
    [
        sec("1", "第一次出境，先办这 6 件事", "按时间顺序准备，别在出发前一天才发现护照快过期。",
            steps([
                ("护照", "本人带身份证到出入境管理部门办理。通常需 7–10 个工作日，费用与办理时长以当地窗口为准。注意有效期：多数目的地要求回程日起至少 6 个月。"),
                ("签证 / 免签", "先查目的地对中国护照的最新要求：免签、落地签还是电子签。免签不等于无限停留，也不等于免入境审查。"),
                ("机票与住宿", "廉价航空注意行李额是否另购；签证阶段可用可免费取消的预订单，出签后再替换。"),
                ("旅行保险", "覆盖医疗与行程变更。部分申根签证对保额有明确要求，按官方清单办。"),
                ("通信方案", "国际漫游、当地 SIM 或 eSIM 三选一；离线地图和翻译包出发前下好。"),
                ("支付方式", "Visa / Mastercard 信用卡作主力，银联卡备用，少量现金应急；国内银行提前换汇通常比机场更划算。"),
            ])),
        sec("2", "免签 / 落地签 / 电子签，区别在哪", "三种都不用跑使馆递件，但体验完全不同。",
            table(["类型", "怎么办", "优点", "注意"], [
                ["<b>免签</b>", "护照直接入境", "最省事，不用提前办、不用现场付费", "仍可能要求往返机票、酒店订单、保险与有效期"],
                ["<b>落地签</b>", "抵达后现场办理", "不用提前预约", "要排队，可能需要照片、现金与空白签证页"],
                ["<b>电子签 / eTA</b>", "出发前网上申请", "出发前就知道结果", "要预留审批时间，别拖到出发前一天"],
            ]) + callout("tip", "查哪里",
                         "以目的地驻华使领馆或官方入境网站为准。第三方攻略只能当线索，政策会调整。")),
        sec("3", "热门方向速览", "只给思路，不给结论：具体政策行前务必复核。",
            cards([
                ("fas fa-landmark", "", "泰国", "东南亚 · 免签", "第一次出境的常见起点，中文服务较多，行程 5–14 天都好安排。", ["短线", "中文友好"]),
                ("fas fa-city", "blue", "新加坡", "东南亚 · 免签", "城市型目的地，转机方便，适合 3–7 天的短假。", ["城市", "转机友好"]),
                ("fas fa-mountain-sun", "amber", "马来西亚", "东南亚 · 免签", "海岛与城市都有，行前确认入境卡等最新要求。", ["海岛", "入境卡"]),
                ("fas fa-snowflake", "purple", "哈萨克斯坦", "中亚 · 免签", "阿拉木图与阿斯塔纳适合想换一种风格的人。", ["中亚", "自然风光"]),
            ]) + '<p class="source-note">签证政策调整频繁，以上仅作方向参考，请以官方最新公告为准。</p>'),
        sec("4", "钱怎么带：少踩换汇的坑", "机场换汇、景区换汇、ATM 三重手续费，是最常见的隐性损失。",
            kv([
                ("主力卡", "Visa / Mastercard 信用卡，覆盖广，按当天汇率结算。"),
                ("备用卡", "银联卡在部分地区可用；不同卡种境外取现政策不同，出发前问清发卡行。"),
                ("现金", "备少量美元或当地货币应急，分开存放在不同包里。"),
                ("换汇", "国内银行手机银行预约、到网点取现，通常比机场更划算。"),
            ]) + callout("risk", "别做这三件事",
                         "在机场或景区临时大额换汇；在街头找不明兑换点；把全部资金只放在一张卡上。")),
        sec("5", "通信与翻译：落地就有网", "没网就没地图、没翻译、没打车，出发前装好。",
            cards([
                ("fas fa-globe", "", "国际漫游", "最省事", "运营商 App 开通，落地自动联网；注意资费封顶与自动续订。", ["省心", "资费高"]),
                ("fas fa-sim-card", "blue", "当地 SIM", "最便宜", "机场或便利店购买，部分国家需护照实名。", ["便宜", "需实名"]),
                ("fas fa-qrcode", "purple", "eSIM", "最灵活", "确认设备支持与覆盖，出发前购买，落地扫码激活。", ["不换卡", "多国通用"]),
            ]) + callout("tip", "离线包很重要",
                         "离线地图、常用语翻译包、酒店地址截图、护照首页照片，都存在手机本地和邮箱里。")),
        sec("6", "回国过关：免税额度与申报", "买得开心，也要带得明白。",
            kv([
                ("居民旅客", "境外获取的个人自用行李物品总值 5000 元人民币以内，海关免税放行。"),
                ("口岸进境免税店", "在设有进境免税店的口岸，连同境外物品总计不超过 8000 元免税放行。"),
                ("港澳进境", "年满 18 周岁的居民旅客，境外获取自用物品总值 12000 元以内免税放行。"),
                ("超限怎么办", "仅对超过部分征税；不可分割的单件物品全额征税。"),
                ("烟酒与特殊物品", "烟草、酒精饮料需符合限量；动植物制品、濒危物种及其制品不要携带。"),
            ]) + callout("risk", "申报不是麻烦",
                         "不确定是否需要申报时，走红色通道问海关。携带超出免税额度的物品、商业数量的货物却不申报，后果比多花几分钟严重得多。")
            + '<p class="source-note">来源：<a href="http://www.customs.gov.cn/customs/2026-01/13/article_2026041015241860378.html" target="_blank" rel="noopener">海关总署 · 海关政策直通车</a>。</p>'),
        sec("7", "行前 60 秒检查清单", "照着勾，别靠记忆。",
            checklist([
                "护照有效期 6 个月以上，照片页已拍照备份",
                "签证 / 入境卡 / 保险 / 返程机票酒店订单已保存",
                "信用卡与备用卡都可用，银行已开通境外交易",
                "通信方案已生效，离线地图与翻译包已下载",
                "了解目的地海关与携带物规定，超限物品准备申报",
            ])),
    ],
    "本页为入门科普，不构成出行或法律建议；签证、海关与携带物规定请以官方最新公告为准。"
)

# ---------------- invest.html ----------------
build(
    "invest.html", "小白入门 · 跨境投资", "跨境投资", "先分清通道，再谈收益",
    "QDII、港股通、跨境理财通、境外券商——不是每条路都适合你，也不是每条路都合规。",
    "invest.html",
    [
        sec("1", "三条境内合规通道，先看这里", "用人民币就能参与，不需要自己跨境开户。",
            cards([
                ("fas fa-chart-pie", "", "QDII 基金 / 跨境 ETF", "门槛最低", "用 A 股账户买纳指、标普 500 等 ETF，约 10 元起投，部分支持 T+0。", ["人民币", "不用换汇"]),
                ("fas fa-bridge", "blue", "港股通", "资产门槛", "境内券商开通，用人民币交易港股，资金闭环受境内监管。", ["50 万资产", "受监管"]),
                ("fas fa-handshake", "amber", "跨境理财通", "大湾区专属", "通过银行购买港澳持牌机构发行的合规理财、基金产品。", ["大湾区 9 市", "需满足条件"]),
            ]) + callout("ok", "这三条路为什么值得先看",
                         "资金不出境或在监管闭环内，账户与产品受境内规则保护，适合绝大多数「先入门」的人。")),
        sec("2", "境外券商：2026 年的现实门槛", "政策收紧后，「能开户」和「能合规入金交易」是两件事。",
            '<div class="callout risk"><i class="fas fa-triangle-exclamation"></i><div><strong>政策背景要看清</strong>'
            '证监会等八部门印发《综合整治非法跨境证券期货基金经营活动实施方案》后，富途、老虎、长桥、微牛等已停止内地身份新开户；'
            '存量账户自 2026 年 6 月起只可卖出、出金，不可买入或入金。市场上传闻「还能开」的多为中介揽客，请勿轻信。</div></div>'
            + table(["类别", "代表情况", "对小白意味着什么"], [
                ["仍可尝试新开", "部分香港 / 新加坡持牌券商", "通常需要身份证或护照、地址证明、境外银行卡，并审核境外 IP"],
                ["已停止内地新开", "富途、老虎、长桥、微牛等", "存量客户也多为只卖不买，不要再按旧攻略操作"],
                ["完全合规替代", "QDII / 跨境 ETF、港股通、跨境理财通", "人民币参与，路径清晰，先看这三类"],
            ]) + callout("risk", "资金这条线尤其要小心",
                         "内地银行卡无法直接给境外券商入金；个人每年等值 5 万美元购汇便利化额度不得用于境外证券投资。切勿使用他人账户或地下钱庄。")),
        sec("3", "小白先看懂三件事", "术语不用背，但这三个概念必须理解。",
            defbox("汇率", "FX risk", "你用人民币换外币再投资，赚了资产也可能被汇率吃掉；反之亦然。汇率不是「附赠收益」。")
            + defbox("税务与信息交换", "CRS", "境外金融账户信息可能通过 CRS 与税务主管机关交换。收益如何申报，请咨询专业人士。")
            + defbox("交易规则", "Market rules", "美股没有涨跌停但有熔断、1 股起买；交易时段对应中国深夜。具体规则见首页美股入门。")
            + callout("tip", "建议", "先花 30 分钟看首页的美股入门，再决定要不要往下走。")),
        sec("4", "起步顺序：从最稳的开始", "顺序反了，后面很容易被情绪带着走。",
            steps([
                ("记账与风险测评", "先弄清自己能承受多大回撤，再决定用什么工具。写下来比「感觉还行」可靠。"),
                ("用人民币从指数 ETF 定投", "门槛低、分散度高，先建立市场感觉，不急着挑个股。"),
                ("再了解个股与新币", "看财报、看商业模式、看估值；看不懂的不碰。"),
                ("最后才碰期权与做空", "这两个是「进阶武器」，买方亏权利金、做空理论亏损无限；首页有专章。"),
                ("定期复盘", "每季度看一次：目标变了吗？仓位合适吗？费用吃掉了多少收益？"),
            ])),
        sec("5", "避坑清单", "跨境投资的信息差很大，骗子也很多。",
            cards([
                ("fas fa-user-secret", "", "代开户 / 借身份", "账户风险", "账户不在本人名下，资金安全没有任何保障，还可能触犯外汇与证券法规。", ["坚决不做", "本人账户"]),
                ("fas fa-money-bill-wave", "amber", "地下钱庄", "资金风险", "看似方便，实则是刑事风险与资金损失的双重陷阱。", ["走正规渠道", "留痕"]),
                ("fas fa-users", "blue", "荐股群 / 带单", "信息风险", "「稳赚」「内幕」几乎都是骗局；收费社群更要小心。", ["独立判断", "核实来源"]),
                ("fas fa-bolt", "purple", "杠杆与期权卖方", "产品风险", "收益有限、风险无限，新手不要因为「权利金看着便宜」就卖期权。", ["小仓位", "看不懂不做"]),
            ]) + callout("risk", "最后一句",
                         "本页面只做科普整理，不构成任何开户推荐或投资建议。政策与平台规则变动频繁，请以监管机构与平台官方公告为准。")),
        sec("6", "继续往下看", "从这一页回到首页，刚好接上美股入门。",
            f'<div class="channels"><a class="channel-card" href="__USSTOCKS__" target="_blank" rel="noopener">'
            '<div class="ch-top"><div class="ch-icon"><i class="fas fa-book-open"></i></div>'
            '<div class="ch-title">美股小白 5 分钟入门<small>首页 · 完整攻略</small></div></div>'
            '<div class="ch-desc">市场差别、开户指南、境外银行卡、开户平台、期权、做空——按顺序看下来就够了。</div>'
            '<span class="ch-link">去首页 <i class="fas fa-arrow-up-right-from-square"></i></span></a>'
            '<a class="channel-card" href="__HUB__"><div class="ch-top"><div class="ch-icon blue"><i class="fas fa-th-large"></i></div>'
            '<div class="ch-title">四个频道总览<small>回到频道地图</small></div></div>'
            '<div class="ch-desc">上网、买全球、去远方、投海外：一张地图，按你眼下的问题选一个。</div>'
            '<span class="ch-link">查看总览 <i class="fas fa-arrow-right"></i></span></a></div>'),
    ],
    "本页为入门科普，不构成投资建议；境外投资、外汇购汇与税务申报请以监管机构及专业人士意见为准。"
)

print("all pages generated in", BASE)
