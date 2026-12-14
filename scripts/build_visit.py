import re,json
src=open('public/index.html').read()
lines=src.split('\n')
root_css=re.search(r':root\{color-scheme:light dark;[^\n]*',src).group(0)
root2=re.search(r':root\[data-theme=light\][^\n]*',src).group(0)
hdr_css='\n'.join(l for l in src[src.index('<style>\n.top{'):src.index('</style>',src.index('<style>\n.top{'))].split('\n') if l.startswith(('.top{','.brand{','.logo{','.word{','.clock{'))).replace('<style>','')
logo=re.search(r'<svg class="logo".*?</svg>',src,re.S).group(0)
F=''
led=src[src.index('const F={'):src.index("document.querySelectorAll('[data-led]')")]
hm=re.search(r'^const hm=.*$',src,re.M).group(0)
faq=[("How long is the train from Lisbon to Sintra?","About 40 minutes from Rossio station, in the centre of Lisbon. Trains from Oriente take a little longer."),
("How much is the train to Sintra?","Around €2.50 one way. Tickets are loaded onto a reusable Navegante card, which costs €0.50 and is sold at the station machines and ticket office."),
("Which stations in Lisbon have trains to Sintra?","Rossio, Campolide, Benfica, Sete Rios, Entrecampos, Roma-Areeiro and Oriente. Rossio is the most central and the trip from there takes about 40 minutes."),
("Where should I buy Pena Palace tickets?","From the official Parques de Sintra ticket office, which also sells the Moorish Castle, the National Palace of Sintra, Monserrate and Queluz. Quinta da Regaleira has its own official ticket office."),
("How do I get from Sintra station to Pena Palace?","Bus 434 leaves from outside Sintra station and loops up to the Moorish Castle and Pena Palace, then back through the village."),
("Should I get off at Sintra or Portela de Sintra?","For the palaces and the historic centre, stay on to Sintra, the last stop. Portela de Sintra, one stop before, is the main bus terminal: buses to the beaches (Praia das Maçãs, Praia Grande, Azenhas do Mar, Magoito) and the 1624 to Cabo da Roca leave from there.")]
ld=[{"@context":"https://schema.org","@type":"FAQPage","mainEntity":[{"@type":"Question","name":q,"acceptedAnswer":{"@type":"Answer","text":a}} for q,a in faq]},
    {"@context":"https://schema.org","@type":"BreadcrumbList","itemListElement":[{"@type":"ListItem","position":1,"name":"Linha de Sintra","item":"https://linhadesintra.pt/"},{"@type":"ListItem","position":2,"name":"Visit Sintra","item":"https://linhadesintra.pt/visit-sintra/"}]}]
T="Lisbon to Sintra by train · Next trains, tickets and tips | Linha de Sintra"
D="Next trains from Lisbon to Sintra, counting down live from the official timetable. 40 minutes from Rossio, around €2.50. Tickets, last train back and how to reach Pena Palace."
html=f'''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{T}</title>
<meta name="description" content="{D}">
<link rel="canonical" href="https://linhadesintra.pt/visit-sintra/">
<link rel="alternate" hreflang="en" href="https://linhadesintra.pt/visit-sintra/">
<meta name="theme-color" content="#0f0f10">
<meta property="og:type" content="website"><meta property="og:site_name" content="Linha de Sintra"><meta property="og:locale" content="en_GB">
<meta property="og:url" content="https://linhadesintra.pt/visit-sintra/"><meta property="og:title" content="Lisbon to Sintra by train · Next trains, tickets and tips">
<meta property="og:description" content="{D}"><meta property="og:image" content="https://linhadesintra.pt/og.png"><meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="/favicon.ico" sizes="48x48"><link rel="icon" href="/favicon.svg" type="image/svg+xml"><link rel="apple-touch-icon" href="/icon-180.png">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Source+Sans+3:wght@400;500;600;700;800&family=Inter:wght@600;700;800&display=swap">
<script type="application/ld+json">{json.dumps(ld,ensure_ascii=False)}</script>
<style>
{root_css}
{root2}
*{{box-sizing:border-box;min-width:0}}
html{{scroll-behavior:smooth;scroll-padding-top:72px}}
body{{margin:0;background:var(--bg);color:var(--ink);font:16px/1.5 "Source Sans 3",system-ui,sans-serif;font-variant-numeric:tabular-nums;padding-bottom:40px}}
a{{color:inherit}}
{hdr_css}
.top a{{display:flex;align-items:center;gap:16px;text-decoration:none;color:inherit}}
.vh{{position:absolute;width:1px;height:1px;overflow:hidden;clip:rect(0 0 0 0)}}
@media(max-width:600px){{.top{{padding:14px 16px}}.logo{{width:44px}}.ledw svg{{height:16px}}.word{{gap:5px}}.clock svg{{height:32px}}}}
@media(min-width:900px){{.top{{padding-left:max(4vw,16px,calc((100vw - 1340px)/2 + max(4vw,16px)));padding-right:max(4vw,16px,calc((100vw - 1340px)/2 + max(4vw,16px)))}}.word{{flex-direction:row;align-items:center;gap:14px}}.ledw svg{{height:18px}}.top{{padding-top:12px;padding-bottom:12px}}.logo{{width:38px}}.top a{{gap:12px}}.clock svg{{height:28px}}}}
@media(max-width:374px){{.clock svg{{height:24px}}.facts b{{font-size:18px}}}}
.wrap{{max-width:1340px;margin:0 auto;padding:0 max(4vw,16px)}}
.htabs,.burger{{display:none}}
.menu{{position:fixed;inset:0;z-index:60}}.menubg{{position:absolute;inset:0;background:rgba(0,0,0,.25)}}
.mc{{position:absolute;top:64px;right:max(4vw,16px,calc((100vw - 1340px)/2 + max(4vw,16px)));width:360px;background:var(--bg);color:var(--ink);border-radius:16px;padding:10px 20px;box-shadow:0 18px 50px rgba(0,0,0,.25)}}
.mc a{{display:flex;justify-content:space-between;align-items:center;gap:12px;text-decoration:none;padding:14px 0;border-bottom:1px solid var(--hair);font:700 18px Inter,sans-serif}}.mc a:last-child{{border-bottom:0}}.mc small{{display:block;font:400 14px "Source Sans 3",sans-serif;color:var(--mute);margin-top:2px}}
@media(min-width:900px){{
 .top{{position:sticky;top:0;z-index:30;gap:28px}}.top .clock{{margin-left:auto}}
 .htabs{{display:flex;gap:4px;margin-left:28px}}.htabs a{{color:#9a958a;text-decoration:none;font-weight:600;font-size:15px;padding:6px 12px;border-radius:999px}}.htabs a:hover{{color:#f4efe2}}.htabs a.on{{background:rgba(255,255,255,.12);color:#f4efe2}}
 .burger{{display:flex;align-items:center;justify-content:center;width:40px;height:40px;border:0;border-radius:10px;background:none;color:#ecebe6;cursor:pointer}}.burger:hover{{background:rgba(255,255,255,.08)}}.burger svg{{width:24px;height:24px}}
 .tabs{{display:none}}
 .endgrid{{display:grid;grid-template-columns:minmax(0,1fr) 400px;gap:0 56px;align-items:start}}.endgrid .support{{margin-top:94px}}
}}
.tabs{{position:sticky;top:0;z-index:20;background:var(--bg);border-bottom:1px solid var(--hair)}}
.tabs .wrap{{display:flex;gap:6px;padding-top:10px;padding-bottom:10px;overflow-x:auto;scrollbar-width:none}}
.tabs a{{flex:none;text-decoration:none;font-weight:700;font-size:14.5px;padding:7px 14px;border-radius:999px;background:var(--soft)}}.tabs a.on{{background:var(--ink);color:var(--bg)}}
.intro{{padding:26px 0 4px}}.intro h1{{margin:0;font:800 clamp(30px,6vw,48px)/1.04 Inter,sans-serif;letter-spacing:-.02em}}
.intro p{{margin:10px 0 0;font-size:17px;color:var(--mute2);max-width:560px}}
.facts{{display:grid;grid-template-columns:repeat(3,1fr);gap:8px;margin:18px 0 0;max-width:560px}}.facts div{{background:var(--soft);border-radius:12px;padding:12px}}.facts b{{display:block;font:800 22px/1.1 Inter,sans-serif}}.facts span{{font-size:13px;color:var(--mute)}}
h2{{font:800 24px/1.2 Inter,sans-serif;margin:40px 0 14px;letter-spacing:-.01em}}
.trains{{display:grid;gap:22px 40px}}@media(min-width:900px){{.trains{{grid-template-columns:minmax(0,1fr) minmax(0,1fr);align-items:start}}}}
.ctl{{display:flex;flex-wrap:wrap;align-items:center;gap:8px 12px;margin:0 0 12px}}
.seg{{display:inline-flex;background:var(--soft);border-radius:999px;padding:3px}}.seg button{{border:0;background:none;color:var(--mute);font:600 14.5px "Source Sans 3",sans-serif;padding:8px 14px;border-radius:999px;cursor:pointer;min-height:36px}}.seg button[aria-pressed=true]{{background:var(--ink);color:var(--bg)}}
.fromw{{font-size:14.5px;color:var(--mute)}}.fromw[hidden]{{display:none}}.fromw select{{font:700 15px "Source Sans 3",sans-serif;color:var(--ink);background:var(--soft);border:0;border-radius:999px;padding:8px 12px;margin-left:4px}}
.hero{{background:#121110;color:#f4efe2;border-radius:18px;padding:16px 18px 18px;display:flex;justify-content:space-between;align-items:flex-end;gap:12px}}
.hero .k{{font-size:12px;font-weight:700;letter-spacing:.08em;opacity:.6}}.hero .h{{font:800 38px/1 Inter,sans-serif;letter-spacing:-.02em;margin-top:8px}}.hero .d{{font-size:15px;margin-top:8px}}.hero .d small{{opacity:.65}}
.hero .m{{text-align:right;color:#ffb21a}}.hero .m svg{{display:block;height:44px;width:auto;margin-left:auto}}.hero .m span{{display:block;font-size:11px;font-weight:700;letter-spacing:.08em;margin-top:6px;opacity:.75}}
.hero .m.t-g{{color:#2bd27a}}.hero .m.t-r{{color:#ff4b5c}}
.dep{{display:grid;grid-template-columns:62px minmax(0,1fr) auto;gap:2px 12px;align-items:center;padding:12px 2px;border-bottom:1px solid var(--hair)}}
.dep .h{{font:700 19px Inter,sans-serif;letter-spacing:-.02em}}.dep .d small{{display:block;color:var(--mute);font-size:13px}}
.dep .s svg{{display:block;height:15px;width:auto}}.t-g{{color:#00a650}}.t-a{{color:#f39700}}.t-r{{color:#e4002b}}
.code{{display:inline-block;width:10px;height:10px;border-radius:50%;margin-right:7px}}
.lastb{{margin:12px 0 0;padding:12px 14px;border-radius:12px;background:var(--soft);font-size:15px}}.lastb b{{font-weight:800}}
.how{{list-style:none;margin:0;padding:0;display:grid;grid-template-columns:repeat(2,1fr);gap:18px 14px}}
.how li{{font-size:14.5px;line-height:1.35}}.how i{{display:flex;width:34px;height:34px;border-radius:50%;background:var(--ink);color:var(--bg);align-items:center;justify-content:center;font:800 15px Inter,sans-serif;font-style:normal;margin-bottom:8px}}.how b{{display:block;font-size:15.5px}}.how span{{color:var(--mute2)}}
.trip .tm{{display:none}}.trip .tw{{max-width:860px;margin:0 auto}}@media(max-width:600px){{.trip .tw{{display:none}}.trip .tm{{display:block;max-width:360px;margin:0 auto}}}}
.trip{{border:1px solid var(--hair);border-radius:18px;padding:14px 10px;margin:0 0 14px}}.trip svg{{display:block;width:100%;height:auto;font-family:"Source Sans 3",sans-serif}}
.rule{{display:grid;gap:8px;margin:0 0 18px}}@media(min-width:700px){{.rule{{grid-template-columns:1fr 1fr}}}}
.rule div{{border-radius:14px;padding:12px 14px;background:var(--soft);font-size:15px;color:var(--mute2)}}.rule b{{display:block;font-size:16px;color:var(--ink)}}
.places{{display:grid;gap:12px}}@media(min-width:760px){{.places{{grid-template-columns:1fr 1fr}}}}
.intro{{padding:34px 0 10px}}.intro h1{{margin:0;font:800 clamp(32px,6vw,56px)/1.02 Inter,sans-serif;letter-spacing:-.025em}}.intro p{{margin:10px 0 0;font-size:18px;color:var(--mute2)}}
.step{{display:grid;grid-template-columns:minmax(0,1fr);padding:34px 0;border-top:1px solid var(--hair)}}
.num{{font:800 44px/1 Inter,sans-serif;color:var(--hair);margin-bottom:6px}}
.step h2{{margin:0 0 4px}}.sub{{margin:0 0 18px;color:var(--mute);font-size:16.5px}}
@media(min-width:900px){{.step{{grid-template-columns:120px minmax(0,1fr);padding:48px 0}}.num{{font-size:68px;margin:0}}.sc{{max-width:1000px}}}}
.board{{background:#121110;border-radius:20px;padding:6px;max-width:760px}}.board .hero{{border-radius:16px}}
.board #deps .dep{{color:#f4efe2;border-color:#2a2825;padding:10px 14px}}.board #deps .dep:last-child{{border-bottom:0}}.board #deps small{{color:#9a958a}}.board .note{{color:#9a958a;padding:10px 14px;margin:0}}
.tips{{display:grid;gap:12px 40px;margin-top:20px;max-width:760px;font-size:15px;color:var(--mute2)}}.tips b{{display:block;color:var(--ink);font-size:16px}}@media(min-width:700px){{.tips{{grid-template-columns:1fr 1fr}}}}
.arrive{{display:grid;gap:12px;margin-bottom:16px}}@media(min-width:700px){{.arrive{{grid-template-columns:1fr 1fr}}}}
.arrive>div{{border:2px solid var(--ink);border-radius:18px;padding:18px 20px}}.arrive h3{{margin:2px 0 4px;font:800 24px Inter,sans-serif}}.arrive p{{margin:0;color:var(--mute2)}}.arrive .lbl{{font-size:12px;font-weight:800;letter-spacing:.12em;text-transform:uppercase;color:var(--mute)}}
.pls{{display:grid;gap:10px}}
.pl{{border:1px solid var(--hair);border-radius:18px;overflow:hidden;background:var(--bg)}}
.plh{{display:flex;align-items:center;gap:16px;width:100%;border:0;background:none;color:inherit;text-align:left;padding:10px 18px 10px 10px;cursor:pointer;font:inherit}}
.plh .sw{{flex:none;width:64px;height:64px;border-radius:14px;display:flex;align-items:center;justify-content:center}}.plh .sw svg{{width:28px;height:28px}}
.plt{{flex:1;min-width:0}}.plt>b{{display:block;font:800 19px/1.2 Inter,sans-serif;margin-bottom:6px}}.plt .go{{display:flex;flex-wrap:wrap;gap:6px;margin:0}}
.mo{{flex:none;font-weight:700;font-size:14.5px;color:var(--mute2);white-space:nowrap}}.mo i{{display:inline-block;font-style:normal;transition:transform .15s}}.plh[aria-expanded=true] .mo i{{transform:rotate(90deg)}}
.pd{{padding:4px 18px 18px 90px;font-size:15px}}.pd p{{margin:0 0 10px;color:var(--mute2)}}@media(max-width:600px){{.pd{{padding:4px 16px 16px}}.plh .sw{{width:48px;height:48px}}.mo{{font-size:0}}.mo i{{font-size:20px}}}}
@media(min-width:900px){{.plh{{padding:12px 22px 12px 12px}}.plh .sw{{width:76px;height:76px}}}}
.card{{border-radius:18px;overflow:hidden;border:1px solid var(--hair);background:var(--bg);display:flex;flex-direction:column}}
.card .hd{{color:#fff;padding:16px 16px 14px;display:flex;justify-content:space-between;gap:12px;align-items:flex-start}}
.card h3{{margin:0;font:800 21px/1.15 Inter,sans-serif;letter-spacing:-.01em}}.card .hd p{{margin:4px 0 0;font-size:14px;opacity:.88}}
.card .pg{{flex:none;width:42px;height:42px;border-radius:12px;background:rgba(255,255,255,.18);display:flex;align-items:center;justify-content:center}}.card .pg svg{{width:24px;height:24px}}
.card .bd{{padding:14px 16px 16px;font-size:15px;flex:1}}.card .bd p{{margin:0 0 10px;color:var(--mute2)}}
.go{{display:flex;flex-wrap:wrap;gap:6px;margin:0 0 10px}}.go span{{display:inline-flex;align-items:center;gap:6px;background:var(--soft);border-radius:8px;padding:5px 9px;font-weight:600;font-size:13.5px}}
.ln{{display:inline-block;background:#ffcc00;color:#111;border-radius:6px;padding:1px 6px;font-weight:800;font-size:12.5px}}.ln.cm{{background:#c61d23;color:#fff}}
.live{{list-style:none;margin:0 0 10px;padding:0;background:var(--soft);border-radius:12px}}.live li{{display:flex;justify-content:space-between;gap:10px;padding:9px 12px;border-top:1px solid var(--hair);font-size:14.5px}}.live li:first-child{{border-top:0}}.live .m{{font-weight:800;white-space:nowrap}}.live .note{{margin:0;color:var(--mute);font-size:13px}}
.tk{{display:inline-block;font-weight:700;text-decoration:none;border-bottom:2px solid currentColor;margin:2px 12px 0 0}}
.card.wide{{grid-column:1/-1}}.beach{{list-style:none;margin:0 0 12px;padding:0;display:grid;gap:0 24px}}@media(min-width:760px){{.beach{{grid-template-columns:1fr 1fr}}}}.beach li{{display:flex;align-items:center;justify-content:space-between;gap:10px;padding:10px 0;border-bottom:1px solid var(--hair)}}.beach span>b{{display:block;font-size:16px}}.beach .ln{{margin-right:2px}}.beach small{{color:var(--mute);font-size:13.5px}}.beach .ub{{flex:none;font:700 13px "Source Sans 3",sans-serif;text-decoration:none;background:var(--ink);color:var(--bg);border-radius:999px;padding:6px 12px}}
.c-cen{{background:#a8681d}}.c-pena{{background:#c8102e}}.c-reg{{background:#2f6b3a}}.c-roca{{background:#0f5b8c}}.c-coast{{background:#0e7f7a}}.c-que{{background:#6b4fa0}}
.tix{{display:grid;gap:12px}}@media(min-width:600px){{.tix{{grid-template-columns:1fr 1fr}}}}@media(min-width:1000px){{.tix{{grid-template-columns:1fr 1fr 1fr}}}}
.tix a{{display:flex;align-items:center;gap:16px;text-decoration:none;border:1px solid var(--hair);border-radius:18px;padding:14px 18px 14px 14px;transition:border-color .15s,transform .15s}}.tix a:hover{{border-color:var(--ink);transform:translateY(-2px)}}
.tix .pic{{flex:none;width:64px;height:64px;border-radius:16px;color:#fff;display:flex;align-items:center;justify-content:center}}.tix .pic svg{{width:38px;height:38px}}
.tix .tt{{flex:1;min-width:0}}.tix b{{display:block;font:800 18px/1.2 Inter,sans-serif}}.tix .tt span{{color:var(--mute);font-size:14px}}.tix .ar{{flex:none;font-weight:800;font-size:18px;color:var(--mute2)}}
.faq{{}}.faq details{{border-bottom:1px solid var(--hair);padding:14px 0}}.faq summary{{font-weight:700;cursor:pointer;list-style:none;display:flex;justify-content:space-between;gap:12px}}.faq summary::-webkit-details-marker{{display:none}}.faq summary::after{{content:"+";color:var(--mute)}}.faq details[open] summary::after{{content:"–"}}.faq p{{margin:8px 0 0;color:var(--mute2)}}
.support{{margin:40px 0 0;padding:18px;border-radius:16px;background:var(--soft)}}.support p{{margin:0 0 12px}}.support button{{border:0;border-radius:999px;background:var(--ink);color:var(--bg);font:700 16px "Source Sans 3",sans-serif;padding:13px 18px;cursor:pointer;width:100%}}
.kofiw{{border-radius:14px;overflow:hidden;background:#fff;margin-top:12px}}.kofiw iframe{{display:block;width:100%;height:640px;border:0}}
.note{{font-size:13px;color:var(--mute);margin-top:22px}}.back{{display:inline-block;margin-top:22px;font-weight:700}}
</style>
</head>
<body>
<header class="top">
  <a class="brand" href="/" aria-label="Linha de Sintra">{logo}<span class="word"><span class="ledw" data-led="LINHA DE" aria-hidden="true"></span><span class="ledw" data-led="SINTRA" aria-hidden="true"></span></span></a>
  <nav class="htabs" aria-label="On this page"><a href="#trains" class="on">1 Train</a><a href="#arrive">2 Arrive</a><a href="#places">3 Where to go</a><a href="#tickets">4 Tickets</a></nav>
  <span class="clock" id="clock"><svg id="led" aria-hidden="true"></svg></span>
  <button class="burger" id="burger" type="button" aria-label="Menu" aria-controls="menu" aria-expanded="false"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M4 7h16M4 12h16M4 17h16" stroke="currentColor" stroke-width="2" stroke-linecap="round"/></svg></button>
</header>
<div class="menu" id="menu" hidden><div class="menubg" id="menuBg"></div><div class="mc" role="dialog" aria-label="Menu">
  <a href="/" hreflang="pt"><span>All trains on the line<small>Every station, live countdown (Portuguese)</small></span><span aria-hidden="true">›</span></a>
  <a href="#tickets" data-close><span>Palace tickets<small>Official ticket offices only</small></span><span aria-hidden="true">›</span></a>
  <a href="#tip" data-close><span>Leave a tip<small>Free, independent and ad-free</small></span><span aria-hidden="true">›</span></a>
</div></div>
<nav class="tabs" aria-label="On this page"><div class="wrap"><a href="#trains" class="on">1 Train</a><a href="#arrive">2 Arrive</a><a href="#places">3 Where to go</a><a href="#tickets">4 Tickets</a></div></nav>
<main class="wrap">
  <section class="intro"><h1>Lisbon → Sintra by train</h1><p>A day in Sintra in four steps. 40 min · ~€2.50 · 2–4 trains an hour.</p></section>

  <section class="step" id="trains"><div class="num" aria-hidden="true">1</div><div class="sc">
    <h2>Catch the train</h2><p class="sub">From any of 7 stations in Lisbon. Rossio is the most central.</p>
    <div class="ctl"><div class="seg" role="group" aria-label="Direction"><button type="button" data-dir="to" aria-pressed="true">To Sintra</button><button type="button" data-dir="back" aria-pressed="false">Back to Lisbon</button></div>
    <label class="fromw" id="fromw">from <select id="from" aria-label="Departure station in Lisbon"></select></label></div>
    <div class="board"><div id="hero"></div><div id="deps"><p class="note">Loading the timetable…</p></div></div>
    <p class="lastb" id="lastb" hidden></p>
    <div class="tips"><div><b>Navegante card</b>€0.50 at the station machines (English menu, cards accepted), plus your ticket.</div><div><b>Tap at the gate</b>No seat reservations. Take any train to Sintra.</div></div>
  </div></section>

  <section class="step" id="arrive"><div class="num" aria-hidden="true">2</div><div class="sc">
    <h2>Get off at the right stop</h2><p class="sub">Every train stops at both.</p>
    <div class="arrive"><div><span class="lbl">Last stop</span><h3>Sintra</h3><p>Palaces, historic centre, Regaleira, Monserrate, Cabo da Roca</p></div><div><span class="lbl">One stop before</span><h3>Portela de Sintra</h3><p>Beaches · the area's main bus terminal</p></div></div>
    <div class="trip" role="img" aria-label="Train from Lisbon to Portela de Sintra and Sintra. From Sintra: walk to the historic centre, bus 434 to Pena and the Moorish Castle, bus 435 to Regaleira and Monserrate, bus 1253 to Cabo da Roca. From Portela de Sintra: buses to the beaches.">
  <svg class="tw" viewBox="0 0 640 236">
   <g font-size="13">
   <line x1="24" y1="112" x2="300" y2="112" stroke="#00a650" stroke-width="7" stroke-linecap="round"/>
   <circle cx="24" cy="112" r="9" fill="var(--bg)" stroke="var(--ink)" stroke-width="3"/><text x="24" y="90" text-anchor="middle" font-weight="700" fill="var(--ink)">Lisbon</text>
   <text x="132" y="134" text-anchor="middle" fill="var(--mute)" font-size="12">train · ~40 min</text>
   <circle cx="240" cy="112" r="8" fill="var(--bg)" stroke="var(--ink)" stroke-width="3"/><text x="232" y="90" text-anchor="middle" font-weight="700" fill="var(--ink)">Portela</text>
   <circle cx="300" cy="112" r="10" fill="var(--ink)"/><text x="304" y="90" text-anchor="middle" font-weight="800" fill="var(--ink)">Sintra</text>
   <path d="M300 112 C350 112 360 30 404 30" stroke="#a8681d" stroke-width="4" fill="none" stroke-dasharray="1 8" stroke-linecap="round"/><circle cx="412" cy="30" r="7" fill="#a8681d"/><text x="426" y="34" fill="var(--ink)"><tspan font-weight="700">Historic centre</tspan> · walk</text>
   <path d="M300 112 C350 112 360 70 404 70" stroke="#c8102e" stroke-width="4" fill="none"/><circle cx="412" cy="70" r="7" fill="#c8102e"/><text x="426" y="74" fill="var(--ink)"><tspan font-weight="700">Pena · Moorish Castle</tspan> · 434</text>
   <path d="M300 112 C350 112 360 110 404 110" stroke="#2f6b3a" stroke-width="4" fill="none"/><circle cx="412" cy="110" r="7" fill="#2f6b3a"/><text x="426" y="114" fill="var(--ink)"><tspan font-weight="700">Regaleira · Monserrate</tspan> · 435</text>
   <path d="M300 112 C346 112 356 150 404 150" stroke="#0f5b8c" stroke-width="4" fill="none"/><circle cx="412" cy="150" r="7" fill="#0f5b8c"/><text x="426" y="154" fill="var(--ink)"><tspan font-weight="700">Cabo da Roca</tspan> · 1253</text>
   <path d="M240 112 C240 180 300 204 404 204" stroke="#0e7f7a" stroke-width="4" fill="none"/><circle cx="412" cy="204" r="7" fill="#0e7f7a"/><text x="426" y="200" fill="var(--ink)"><tspan font-weight="700">Beaches</tspan></text><text x="426" y="216" fill="var(--mute)">from Portela</text>
   </g></svg><svg class="tm" viewBox="0 0 340 326"><g font-size="13">
   <line x1="70" y1="22" x2="70" y2="230" stroke="#00a650" stroke-width="7" stroke-linecap="round"/>
   <circle cx="70" cy="22" r="9" fill="var(--bg)" stroke="var(--ink)" stroke-width="3"/><text x="88" y="27" font-weight="700" fill="var(--ink)">Lisbon</text>
   <text x="88" y="84" fill="var(--mute)" font-size="12">train · ~40 min</text>
   <circle cx="70" cy="140" r="8" fill="var(--bg)" stroke="var(--ink)" stroke-width="3"/><text x="56" y="145" text-anchor="end" font-weight="700" fill="var(--ink)" font-size="12">Portela</text>
   <circle cx="70" cy="230" r="10" fill="var(--ink)"/><text x="54" y="235" text-anchor="end" font-weight="800" fill="var(--ink)" font-size="12">Sintra</text>
   <path d="M70 140 L150 140" stroke="#0e7f7a" stroke-width="4" fill="none"/><circle cx="156" cy="140" r="7" fill="#0e7f7a"/><text x="170" y="136" fill="var(--ink)"><tspan font-weight="700">Beaches</tspan></text><text x="170" y="152" fill="var(--mute)" font-size="12">from Portela</text>
   <path d="M70 230 C115 230 112 196 150 196" stroke="#a8681d" stroke-width="4" fill="none" stroke-dasharray="1 8" stroke-linecap="round"/><circle cx="156" cy="196" r="7" fill="#a8681d"/><text x="170" y="200" fill="var(--ink)"><tspan font-weight="700">Historic centre</tspan> · walk</text>
   <path d="M70 230 C115 230 112 232 150 232" stroke="#c8102e" stroke-width="4" fill="none"/><circle cx="156" cy="232" r="7" fill="#c8102e"/><text x="170" y="236" fill="var(--ink)"><tspan font-weight="700">Pena · Castle</tspan> · 434</text>
   <path d="M70 230 C115 230 112 268 150 268" stroke="#2f6b3a" stroke-width="4" fill="none"/><circle cx="156" cy="268" r="7" fill="#2f6b3a"/><text x="170" y="272" fill="var(--ink)"><tspan font-weight="700">Regaleira</tspan> · 435</text>
   <path d="M70 230 C115 230 112 304 150 304" stroke="#0f5b8c" stroke-width="4" fill="none"/><circle cx="156" cy="304" r="7" fill="#0f5b8c"/><text x="170" y="308" fill="var(--ink)"><tspan font-weight="700">Cabo da Roca</tspan> · 1253</text>
   </g></svg></div>
  </div></section>

  <section class="step" id="places"><div class="num" aria-hidden="true">3</div><div class="sc">
    <h2>Choose where to go</h2><p class="sub">How to get there from the station. Tap a place for live buses and tickets.</p>
    <div class="pls">
   <article class="pl"><button type="button" class="plh" aria-expanded="false" aria-controls="pd0"><span class="sw c-pena"><svg viewBox="0 0 24 24" fill="none" stroke="#fff" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M4 21h16M6 21V11l3-3 3 3v10M12 21V9l2-5 2 5v12M16 21v-8h3v8"/></svg></span><span class="plt"><b>Pena Palace &amp; Moorish Castle</b><span class="go"><span><b class="ln">434</b> from Sintra station</span></span></span><span class="mo">More <i aria-hidden="true">›</i></span></button>
    <div class="pd" id="pd0" hidden><p>Scotturb's one-way loop: up to the Moorish Castle and Pena, then back down through the historic centre. Expect queues in high season.</p>
    <a class="tk" href="https://bilheteira.parquesdesintra.pt/local/parque-e-palacio-nacional-da-pena/1160/en" target="_blank" rel="noopener">Pena tickets ↗</a><a class="tk" href="https://bilheteira.parquesdesintra.pt/local/castelo-dos-mouros/1161/en" target="_blank" rel="noopener">Moorish Castle tickets ↗</a></div></article>
   <article class="pl"><button type="button" class="plh" aria-expanded="false" aria-controls="pd1"><span class="sw c-cen"><svg viewBox="0 0 24 24" fill="none" stroke="#fff" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M3 21h18M5 21V10l7-6 7 6v11M9 21v-5h6v5"/></svg></span><span class="plt"><b>Historic centre</b><span class="go"><span>Walk · about 1.5 km from Sintra station</span></span></span><span class="mo">More <i aria-hidden="true">›</i></span></button>
    <div class="pd" id="pd1" hidden><p>The National Palace, cafés and the start of most walks. Quinta da Regaleira is a little further on.</p>
    <a class="tk" href="https://bilheteira.parquesdesintra.pt/local/palacio-nacional-de-sintra/1166/en" target="_blank" rel="noopener">National Palace tickets ↗</a></div></article>
   <article class="pl"><button type="button" class="plh" aria-expanded="false" aria-controls="pd2"><span class="sw c-reg"><svg viewBox="0 0 24 24" fill="none" stroke="#fff" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M12 21v-6M12 15c-4 0-7-2-7-6a7 7 0 0 1 14 0c0 4-3 6-7 6z"/></svg></span><span class="plt"><b>Quinta da Regaleira &amp; Monserrate</b><span class="go"><span><b class="ln">435</b> Regaleira · Monserrate</span><span><b class="ln cm">1253</b> Monserrate</span></span></span><span class="mo">More <i aria-hidden="true">›</i></span></button>
    <div class="pd" id="pd2" hidden><p>Regaleira is also a short walk on from the historic centre.</p>
    <a class="tk" href="https://regaleira.byblueticket.pt" target="_blank" rel="noopener">Regaleira tickets ↗</a><a class="tk" href="https://bilheteira.parquesdesintra.pt/local/parque-e-palacio-de-monserrate/1165/en" target="_blank" rel="noopener">Monserrate tickets ↗</a></div></article>
   <article class="pl"><button type="button" class="plh" aria-expanded="false" aria-controls="pd3"><span class="sw c-roca"><svg viewBox="0 0 24 24" fill="none" stroke="#fff" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M9 21l1-12h4l1 12M8 21h8M10 9V6h4v3M12 3v1M5 6l2 1M19 6l-2 1"/></svg></span><span class="plt"><b>Cabo da Roca</b><span class="go"><span><b class="ln cm">1253</b> from Sintra station</span><span><b class="ln cm">1624</b> from Portela de Sintra</span></span></span><span class="mo">More <i aria-hidden="true">›</i></span></button>
    <div class="pd" id="pd3" hidden><p>Next 1253 from Sintra station:</p>
    <ul class="live" id="bus"><li class="note">Loading…</li></ul></div></article>
   <article class="pl"><button type="button" class="plh" aria-expanded="false" aria-controls="pd4"><span class="sw c-coast"><svg viewBox="0 0 24 24" fill="none" stroke="#fff" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M2 15c2.5 0 2.5-2 5-2s2.5 2 5 2 2.5-2 5-2 2.5 2 5 2M2 20c2.5 0 2.5-2 5-2s2.5 2 5 2 2.5-2 5-2 2.5 2 5 2M17 8a3 3 0 1 0-6 0"/></svg></span><span class="plt"><b>Sintra beaches</b><span class="go"><span>8 beaches · buses from Portela de Sintra</span></span></span><span class="mo">More <i aria-hidden="true">›</i></span></button>
    <div class="pd" id="pd4" hidden><ul class="beach" id="beach"></ul>
    <p>Next buses to the beaches from Portela de Sintra:</p>
    <ul class="live" id="busp"><li class="note">Loading…</li></ul></div></article>
   <article class="pl"><button type="button" class="plh" aria-expanded="false" aria-controls="pd5"><span class="sw c-que"><svg viewBox="0 0 24 24" fill="none" stroke="#fff" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M4 18h16M5 18l-1-10 5 4 3-6 3 6 5-4-1 10"/></svg></span><span class="plt"><b>On the way: Queluz</b><span class="go"><span>Walk · about 1 km from Queluz-Belas station</span></span></span><span class="mo">More <i aria-hidden="true">›</i></span></button>
    <div class="pd" id="pd5" hidden><p>Same train line, halfway between Lisbon and Sintra.</p>
    <a class="tk" href="https://bilheteira.parquesdesintra.pt/local/palacio-nacional-e-jardins-de-queluz/1164/en" target="_blank" rel="noopener">Queluz tickets ↗</a></div></article>
    </div>
  </div></section>

  <section class="step" id="tickets"><div class="num" aria-hidden="true">4</div><div class="sc">
    <h2>Buy palace tickets (official only)</h2><p class="sub">Pena has timed entry: book ahead.</p>
    <div class="tix">
     <a href="https://bilheteira.parquesdesintra.pt/local/parque-e-palacio-nacional-da-pena/1160/en" target="_blank" rel="noopener"><span class="pic" style="background:#c8102e"><svg viewBox="0 0 48 48" fill="none" stroke="currentColor" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M8 40h32M11 40V24h8v16M19 40V18l5-8 5 8v22M29 40V27h8v13"/><circle cx="24" cy="23" r="2.5"/><path d="M15 24v-4M33 27v-4"/></svg></span><span class="tt"><b>Pena Palace</b><span>Timed entry · book ahead</span></span><span class="ar" aria-hidden="true">↗</span></a>
     <a href="https://bilheteira.parquesdesintra.pt/local/castelo-dos-mouros/1161/en" target="_blank" rel="noopener"><span class="pic" style="background:#6e6a61"><svg viewBox="0 0 48 48" fill="none" stroke="currentColor" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M6 40h36M10 40V20h6v4h4v-4h8v4h4v-4h6v20"/><path d="M21 40v-8a3 3 0 0 1 6 0v8"/></svg></span><span class="tt"><b>Moorish Castle</b><span>Walls with a view</span></span><span class="ar" aria-hidden="true">↗</span></a>
     <a href="https://bilheteira.parquesdesintra.pt/local/palacio-nacional-de-sintra/1166/en" target="_blank" rel="noopener"><span class="pic" style="background:#a8681d"><svg viewBox="0 0 48 48" fill="none" stroke="currentColor" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M6 40h36M9 40V26h30v14"/><path d="M14 26l3-16 3 16M28 26l3-16 3 16"/><path d="M14 33h4M22 33h4M30 33h4"/></svg></span><span class="tt"><b>National Palace</b><span>In the historic centre</span></span><span class="ar" aria-hidden="true">↗</span></a>
     <a href="https://regaleira.byblueticket.pt" target="_blank" rel="noopener"><span class="pic" style="background:#2f6b3a"><svg viewBox="0 0 48 48" fill="none" stroke="currentColor" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="24" cy="24" r="16"/><circle cx="24" cy="24" r="10"/><circle cx="24" cy="24" r="4"/><path d="M24 8v6M24 34v6"/></svg></span><span class="tt"><b>Quinta da Regaleira</b><span>Initiation well · own ticket office</span></span><span class="ar" aria-hidden="true">↗</span></a>
     <a href="https://bilheteira.parquesdesintra.pt/local/parque-e-palacio-de-monserrate/1165/en" target="_blank" rel="noopener"><span class="pic" style="background:#0e7f7a"><svg viewBox="0 0 48 48" fill="none" stroke="currentColor" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M8 40h32M12 40V28h24v12"/><path d="M16 28a8 8 0 0 1 16 0"/><path d="M24 20v-6M22 14h4"/><path d="M20 40v-6h8v6"/></svg></span><span class="tt"><b>Monserrate</b><span>Palace and gardens</span></span><span class="ar" aria-hidden="true">↗</span></a>
     <a href="https://bilheteira.parquesdesintra.pt/local/palacio-nacional-e-jardins-de-queluz/1164/en" target="_blank" rel="noopener"><span class="pic" style="background:#6b4fa0"><svg viewBox="0 0 48 48" fill="none" stroke="currentColor" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M10 34h28M12 34l-3-16 8 6 7-12 7 12 8-6-3 16"/><path d="M10 40h28"/></svg></span><span class="tt"><b>Queluz Palace</b><span>On the way, Queluz-Belas</span></span><span class="ar" aria-hidden="true">↗</span></a>
    </div>
  
  </div></section>

  <div class="endgrid"><section id="faq">
  <h2>Questions</h2>
  <div class="faq">'''+''.join(f'<details><summary>{q}</summary><p>{a}</p></details>' for q,a in faq)+'''</div>
  </section>

  <div class="support" id="tip">
    <p><b>Useful?</b> This site is free, independent and ad-free. A small tip keeps it running.</p>
    <button type="button" id="tip">Leave a tip</button>
    <div class="kofiw" id="kofiw" hidden><iframe id="kofiF" title="Leave a tip on Ko-fi" data-src="https://ko-fi.com/linhadesintra/?hidefeed=true&amp;widget=true&amp;embed=true"></iframe></div>
  </div></div>
  <p class="note">Train times from the official CP timetable, updated daily. Delays and cancellations are not shown yet. Live bus times from Carris Metropolitana; Scotturb (434, 435) doesn't publish live times. Fares and routes change: check at the station.</p>
  <a class="back" href="/">All trains on the Linha de Sintra →</a>
</main>
<script>
const $=id=>document.getElementById(id);
'''+F+'\n'+led+'\n'+hm+r'''
document.querySelectorAll('[data-led]').forEach(e=>e.innerHTML=ledSvg(e.dataset.led));
const now=()=>{const d=new Date();return d.getHours()*60+d.getMinutes()+d.getSeconds()/60};
const isoD=d=>d.getFullYear()+'-'+String(d.getMonth()+1).padStart(2,'0')+'-'+String(d.getDate()).padStart(2,'0');
let last='';setInterval(tick,1000);
let HOR=null,dir='to',from='ros';
const NAME={ros:'Rossio',cmp:'Campolide',ben:'Benfica',str:'Sete Rios',ent:'Entrecampos',roa:'Roma-Areeiro',ori:'Oriente',sin:'Sintra'};const LIS=['ros','cmp','ben','str','ent','roa','ori'];
const COL={LS:'#00a650',LO:'#0079c2',LM:'#f39700',RG:'#9a9a9a'};
$('from').innerHTML=LIS.map(k=>`<option value="${k}">${NAME[k]}</option>`).join('');
function trips(t){if(!HOR)return[];const d0=new Date(),y=new Date(d0),tm=new Date(d0);y.setDate(y.getDate()-1);tm.setDate(tm.getDate()+1);
 const a=dir==='to'?from:'sin',b=dir==='to'?'sin':null,out=[];
 for(const[iso,off]of[[isoD(y),-1440],[isoD(d0),0],[isoD(tm),1440]])for(const i of(HOR.days[iso]||[])){const[n,c,dn,seq]=HOR.trips[i];
  const j=seq.findIndex(x=>x[0]===a);if(j<0||j===seq.length-1)continue;let k;
  if(b){k=seq.findIndex(x=>x[0]===b);if(k<=j)continue}else{k=seq.length-1;if(seq[j+1][0]==='sin')continue;const lk=seq.findIndex(x=>x[0]==='ros'||x[0]==='ori');if(lk<0)continue;k=lk}
  const m=seq[j][1]+off;if(m<t-0.5)continue;out.push({m,arr:seq[k][1]+off,to:NAME[seq[k][0]]||dn,c})}
 return out.sort((x,y)=>x.m-y.m)}
function render(){const t=now(),L=trips(t);
 $('fromw').hidden=dir!=='to';
 const tone=w=>w>20?'t-g':w>8?'t-a':'t-r',mins=w=>Math.max(1,Math.ceil(w-1/60));
 const dest=r=>dir==='to'?'Sintra':r.to;
 if(L.length){const r=L[0],w=r.m-t,mm=mins(w),nw=w<=0;
  $('hero').innerHTML=`<div class="hero"><div><div class="k">NEXT TRAIN · ${(dir==='to'?NAME[from]:'Sintra').toUpperCase()}</div><div class="h">${hm(r.m)}</div><div class="d"><span class="code" style="background:${COL[r.c]||'#999'}"></span><b>${dest(r)}</b> <small>· arrives ${hm(r.arr)}</small></div></div><div class="m ${tone(w)}" role="img" aria-label="${nw?'Leaving now':'Leaves in '+mm+' minutes'}">${mm<100?ledSvg(nw?'0':String(mm)):''}<span>${nw?'NOW':'MIN'}</span></div></div>`}else $('hero').innerHTML='';
 $('deps').innerHTML=L.slice(1,3).map(r=>{const w=r.m-t,mm=mins(w);
  return`<div class="dep"><span class="h">${hm(r.m)}</span><span class="d"><span class="code" style="background:${COL[r.c]||'#999'}"></span>${dest(r)}<small>arrives ${hm(r.arr)} · ${Math.round(r.arr-r.m)} min</small></span><span class="s ${tone(w)}" aria-label="${mm} min">${mm<100?ledSvg(mm+"'"):''}</span></div>`}).join('')||(L.length?'':'<p class="note">No more trains today.</p>');
 if(dir==='back'&&HOR){const today=trips(0).filter(r=>r.m<1620);const z=today[today.length-1];$('lastb').hidden=!z;if(z)$('lastb').innerHTML=`Last train back tonight: <b>${hm(z.m)}</b> from Sintra to ${z.to}.`}else $('lastb').hidden=true}
function tick(){const t=now(),s=hm(Math.floor(t));if(s!==last){last=s;$('led').outerHTML=ledSvg(s).replace('<svg','<svg id="led"');render()}}
document.querySelector('.seg').addEventListener('click',e=>{const b=e.target.closest('[data-dir]');if(!b)return;dir=b.dataset.dir;document.querySelectorAll('.seg button').forEach(x=>x.setAttribute('aria-pressed',x===b));render()});
$('from').addEventListener('change',e=>{from=e.target.value;render()});
$('tip').addEventListener('click',()=>{const w=$('kofiw'),f=$('kofiF');if(!f.src)f.src=f.dataset.src;w.hidden=!w.hidden});
(()=>{const T=[...document.querySelectorAll('.tabs a,.htabs a')],ids=['#trains','#arrive','#places','#tickets'],S=ids.map(h=>document.querySelector(h));
 const io=new IntersectionObserver(es=>{es.forEach(e=>{if(e.isIntersecting){const h='#'+e.target.id;T.forEach(a=>a.classList.toggle('on',a.getAttribute('href')===h))}})},{rootMargin:'-30% 0px -60% 0px'});S.forEach(s=>s&&io.observe(s))})();
document.querySelectorAll('.plh').forEach(b=>b.addEventListener('click',()=>{const d=$(b.getAttribute('aria-controls')),o=d.hidden;d.hidden=!o;b.setAttribute('aria-expanded',String(o))}));
const menuT=o=>{$('menu').hidden=!o;$('burger').setAttribute('aria-expanded',String(o))};
$('burger').addEventListener('click',()=>menuT($('menu').hidden));$('menuBg').addEventListener('click',()=>menuT(false));
document.querySelectorAll('.mc [data-close]').forEach(a=>a.addEventListener('click',()=>menuT(false)));
addEventListener('keydown',e=>{if(e.key==='Escape')menuT(false)});
const esc=s=>String(s).replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'})[c]);
const busRow=x=>{const n=Date.now()/1000,m=Math.max(0,Math.round((x.t-n)/60)),d=new Date(x.t*1000);return`<li><span>${x.l?`<b class="ln cm">${esc(x.l)}</b> `:''}${hm(d.getHours()*60+d.getMinutes())} · ${esc(x.h)}</span><span class="m">${m<1?'now':m+' min'}${x.rt?'':' *'}</span></li>`};
const busFoot=L=>L.some(x=>!x.rt)?'<li class="note">* scheduled time</li>':'';
const arr=id=>fetch('https://api.carrismetropolitana.pt/v2/arrivals/by_stop/'+id).then(r=>r.ok?r.json():[]).catch(()=>[]);
const lid=x=>String(x.line_id||'').replace(/^\[.*?\]/,'');
async function bus(){try{const a=await arr('171923');const n=Date.now()/1000;
 const L=a.filter(x=>lid(x)==='1253').filter(x=>x.stop_sequence==null||x.stop_sequence<=2).map(x=>({t:x.estimated_arrival_unix||x.scheduled_arrival_unix,rt:!!x.estimated_arrival_unix,h:'via Monserrate and Cabo da Roca'})).filter(x=>x.t&&x.t>n-30).sort((p,q)=>p.t-q.t).slice(0,3);
 $('bus').innerHTML=L.length?L.map(busRow).join('')+busFoot(L):'<li class="note">No buses in the next hours.</li>'}catch(e){$('bus').innerHTML='<li class="note">Live times unavailable right now.</li>'}}
const PORTELA=['172482','172483','172533','172534','170821','172481','172485','170307'],PL={'1248':'Azenhas do Mar · Praia das Maçãs','1249':'Magoito','1250':'Praia Grande','1254':'Azenhas do Mar · Magoito','1633':'São Julião · Ericeira','1241':'Almoçageme (Adraga)'};
const BEACH=[['sju','São Julião','<b class="ln cm">1633</b> towards Ericeira'],['mag','Magoito','<b class="ln cm">1249</b> <b class="ln cm">1254</b>'],['aze','Azenhas do Mar','<b class="ln cm">1248</b> <b class="ln cm">1254</b>'],['mac','Praia das Maçãs','<b class="ln cm">1248</b> <b class="ln cm">1254</b> · historic tram in spring and summer'],['peq','Praia Pequena','<b class="ln cm">1250</b> <b class="ln cm">1254</b>'],['gra','Praia Grande','<b class="ln cm">1250</b> <b class="ln cm">1254</b>'],['adr','Adraga','<b class="ln cm">1241</b> to Almoçageme, then about 20 min on foot'],['urs','Ursa','Trail only, from the road to Cabo da Roca. Steep.']];
function beaches(P){$('beach').innerHTML=BEACH.map(([k,n,h])=>{const c=P&&P[k];const u=c&&k!=='urs'?`https://m.uber.com/ul/?action=setPickup&pickup=my_location&dropoff[latitude]=${c.lat}&dropoff[longitude]=${c.lon}&dropoff[nickname]=${encodeURIComponent(n)}`:'';
 return`<li><span><b>${n}</b><small>${h}</small></span>${u?`<a class="ub" href="${u}" target="_blank" rel="noopener">Uber ↗</a>`:''}</li>`}).join('')}
beaches(null);fetch('/estacoes.json').then(r=>r.json()).then(j=>beaches(j.praias)).catch(()=>{});
async function busp(){try{const r=(await Promise.all(PORTELA.map(arr))).flat(),n=Date.now()/1000,seen=new Set();
 const L=r.filter(x=>PL[lid(x)]&&!/portela/i.test(x.headsign||'')).map(x=>({l:lid(x),k:lid(x)+'|'+(x.trip_id||x.scheduled_arrival_unix),t:x.estimated_arrival_unix||x.scheduled_arrival_unix,rt:!!x.estimated_arrival_unix,h:PL[lid(x)]})).filter(x=>x.t&&x.t>n-30&&!seen.has(x.k)&&seen.add(x.k)).sort((p,q)=>p.t-q.t).slice(0,5);
 $('busp').innerHTML=L.length?L.map(busRow).join('')+busFoot(L):'<li class="note">No buses in the next hours.</li>'}catch(e){$('busp').innerHTML='<li class="note">Live times unavailable right now.</li>'}}
bus();busp();setInterval(()=>{bus();busp()},30000);
fetch('/horario.json').then(r=>r.json()).then(j=>{HOR=j;render()}).catch(()=>{$('deps').innerHTML='<p class="note">Could not load the timetable.</p>'});
tick();
</script>
</body>
</html>
'''
import os
os.makedirs('public/visit-sintra',exist_ok=True)
open('public/visit-sintra/index.html','w').write(html)
print(len(html))
