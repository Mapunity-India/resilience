#!/usr/bin/env python3
"""Build cities.html from data/city/*.json.

One JSON file per city, one page that renders any number of them. With a single
city the page opens straight into it; with several it opens a chooser.
"""
import json, pathlib, sys, datetime
try:
    from zoneinfo import ZoneInfo
except ImportError:
    ZoneInfo = None

ROOT = pathlib.Path(__file__).resolve().parent.parent
DATA = ROOT / 'data' / 'city'
OUT  = ROOT / 'cities.html'

TEMPLATE = r"""<!DOCTYPE html>
<!-- cities | built __BUILT__ -->
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Cities &mdash; Resilience</title>
<link rel="icon" type="image/png" href="logos/resilience-icon.png">
<link href="https://fonts.googleapis.com/css2?family=Instrument+Serif:ital@0;1&family=DM+Sans:opsz,wght@9..40,300;9..40,400;9..40,500;9..40,600;9..40,700&family=JetBrains+Mono:wght@400;500;600;700&display=swap" rel="stylesheet">
<style>
:root{--ink:#0f0d0b;--muted:#2b2721;--accent:#772a0c;--line:rgba(32,88,0,.26);--warm:#f6f2ec;
 --display:'Instrument Serif',Georgia,serif;--body:'DM Sans',system-ui,sans-serif;--mono:'JetBrains Mono',monospace}
*{box-sizing:border-box}
body{margin:0;background:var(--warm);color:var(--ink);font-family:var(--body);line-height:1.55;-webkit-font-smoothing:antialiased}
.wrap{max-width:1190px;margin:0 auto;padding:0 24px}
/* hero standard — the same numbers on every Resilience page.
   Measured from cities.html: header 148px, rule at its foot, mark 109px
   pinned to the corner, text block ending 23px above the rule. */
.header{position:relative !important;display:flex !important;align-items:flex-end !important;
 justify-content:space-between !important;gap:28px !important;height:148px !important;
 box-sizing:border-box !important;padding:0 0 23px !important;margin:0 0 30px !important}
.header::after{content:'';position:absolute;left:-24px;right:-24px;bottom:0;height:2px;
 border-top:4px solid #205800;border-bottom:4px solid #60a000;background:transparent}
.header>div:first-child{max-width:calc(100% - 160px)}
.header__eyebrow{font-family:var(--mono) !important;font-size:11px !important;line-height:1.55 !important;
 letter-spacing:2.5px !important;text-transform:uppercase !important;font-weight:700 !important;margin:0 0 6px !important}
.header__title{font-family:var(--display) !important;font-size:40px !important;line-height:1.15 !important;
 font-weight:400 !important;margin:2px 0 2px -1px !important;color:var(--accent) !important;letter-spacing:0 !important}
.header__sub{font-size:16px !important;line-height:1.55 !important;margin:0 !important;
 padding-left:2px !important}
.header__logo{position:absolute !important;right:-10px !important;bottom:9px !important;
 height:109px !important;width:auto !important;margin:0 !important;top:auto !important;flex:none !important}






.facts{display:flex;gap:30px;flex-wrap:wrap;margin:0 0 4px}
.fact{font-size:13px;color:var(--muted)}
.fact b{display:block;font-family:var(--display);font-size:24px;color:var(--ink);font-weight:400;line-height:1.2}
h2{font-family:var(--mono);font-size:16px;letter-spacing:2px;text-transform:uppercase;color:var(--accent);
 margin:32px 0 12px;display:flex;align-items:center;gap:10px}
h2::before{content:'';width:8px;height:8px;border-radius:50%;background:currentColor;flex-shrink:0}
table{width:100%;border-collapse:collapse;background:#fff;border:1px solid var(--line);border-radius:10px;overflow:hidden}
th,td{text-align:left;padding:11px 14px;border-bottom:1px solid var(--line);vertical-align:top;font-size:15.5px}
th{font-family:var(--mono);font-size:11.5px;letter-spacing:1.3px;text-transform:uppercase;color:var(--muted);background:#f7f5f1;font-weight:600}
tr:last-child td{border-bottom:none}
td.h{font-weight:600;white-space:nowrap}
.src{font-family:var(--mono);font-size:11.5px;letter-spacing:.6px;color:var(--muted);text-transform:uppercase}
.note{font-size:15px;color:var(--muted);margin:10px 0 0}
.top{display:grid;grid-template-columns:minmax(0,1.35fr) minmax(0,1fr);gap:16px;align-items:stretch}
.mapcol{display:flex;flex-direction:column;gap:16px;min-width:0}
.air{background:#fff;border:1px solid var(--line);border-radius:12px;overflow:hidden;
 display:flex;flex-direction:column;flex:1;max-height:var(--airmax,none)}
.air__head{display:flex;align-items:center;justify-content:space-between;gap:14px;
 background:#eee8dc;border-bottom:1px solid var(--line);padding:10px 16px}
.air__head .cardtitle{grid-column:1;grid-row:1}
.air__big{font-family:var(--display);font-size:40px;line-height:1;white-space:nowrap;
 display:inline-flex;align-items:baseline;gap:1px}
.air__big b{font-weight:400}
.air__dash{color:var(--muted);font-size:30px}
.air__t{font-family:var(--mono);font-size:11px;letter-spacing:1.3px;text-transform:uppercase;color:var(--accent);font-weight:700}
.air__when{font-family:var(--mono);font-size:10.5px;letter-spacing:.5px;color:var(--muted)}
.air__body{padding:2px 16px 2px;display:flex;flex-direction:column;justify-content:flex-start;
 flex:1 1 auto;min-height:0;overflow-y:auto;scrollbar-width:thin;
 scrollbar-color:#cfc5b4 transparent}
.air__body::-webkit-scrollbar{width:7px}
.air__body::-webkit-scrollbar-thumb{background:#cfc5b4;border-radius:4px}
.air__body::-webkit-scrollbar-track{background:transparent}
.air__row{display:flex;align-items:baseline;justify-content:space-between;gap:12px;
 padding:5.5px 0;border-top:1px solid #ece5d8}
.air__n{font-size:14.5px;color:var(--ink)}
.air__net{font-family:var(--mono);font-size:9.5px;letter-spacing:.8px;text-transform:uppercase;
 color:var(--muted);margin-left:7px}
.air__v{display:flex;align-items:baseline;gap:8px}
.air__v b{font-family:var(--display);font-size:18px;font-weight:400;min-width:38px;
 text-align:right;display:inline-block}
.air__b{font-family:var(--mono);font-size:9.5px;letter-spacing:.7px;text-transform:uppercase;color:var(--muted)}
.air__src{font-family:var(--mono);font-size:10px;line-height:1.55;color:var(--muted);
 margin:0;padding:10px 16px 11px}
.mapcard{background:#fff;border:1px solid var(--line);border-radius:12px;padding:14px 16px 12px;
 display:flex;flex-direction:column;min-height:0}
.stack{display:grid;gap:12px;align-self:start}
.card{background:#fff;border:1px solid var(--line);border-radius:12px;padding:13px 15px;
 display:flex;flex-direction:column}
.cardtitle{font-family:var(--display);font-size:25px;line-height:1.15;color:var(--ink);margin:0}
.cardtitle__q{font-family:var(--mono);font-size:11.5px;letter-spacing:.6px;color:var(--muted);
 margin-left:6px;vertical-align:2px;font-weight:400;line-height:1.15}
.card__t{font-family:var(--mono);font-size:11.5px;letter-spacing:1.4px;text-transform:uppercase;color:var(--muted);margin:0 0 7px}
.card__big{font-family:var(--display);font-size:26px;line-height:1.15;margin:0 0 3px}
.card p{margin:0;font-size:15.5px;color:var(--muted);line-height:1.45}
.card .row{padding:6px 0;border-bottom:1px solid #e4dccf}
.card .row:last-child{border-bottom:none}
.card .row .k{display:flex;justify-content:space-between;gap:12px;align-items:baseline;font-size:15px}
.card .row .k b{font-family:var(--mono);font-size:11px;letter-spacing:.5px;white-space:nowrap}
.card .row .n{display:block;font-size:13.5px;color:var(--muted);margin-top:1px}
.ev{padding:10px 0;border-bottom:1px solid #e4dccf}
.ev:last-child{border-bottom:none}
.ev--live{background:var(--warm);box-shadow:inset 4px 0 0 #60a000;margin:0 -15px;padding:10px 15px}
.ev__top{display:flex;align-items:baseline;justify-content:space-between;gap:10px;margin-bottom:3px}
.ev__d{font-family:var(--mono);font-size:10.5px;letter-spacing:.4px;color:#14110e;text-transform:uppercase}
.ev__live{font-family:var(--mono);font-size:9.5px;letter-spacing:1px;text-transform:uppercase;
 background:#8f2318;color:#fff;padding:2px 5px;border-radius:3px;font-weight:700}
.ev__t{display:block;font-family:var(--display);font-size:21px;line-height:1.2;color:#0f0d0b;font-weight:400}
.ev__n{display:block;font-size:15px;color:var(--muted);margin-top:3px;line-height:1.45}
.ev__sep{font-family:var(--mono);font-size:9px;letter-spacing:1.4px;text-transform:uppercase;
 color:var(--muted);opacity:.92;padding:10px 0 2px;border-top:1px solid #e4dccf;margin-top:6px}
@media (max-width:900px){.top{grid-template-columns:1fr}}
.mapcard svg{width:100%;max-width:720px;height:100%;min-height:0;display:block;margin:0 auto;flex:1}
.maplabel{display:flex;align-items:center;gap:8px;margin:-14px -16px 12px;padding:10px 16px;
 background:#eee8dc;border-bottom:1px solid var(--line);border-radius:12px 12px 0 0}
.maplabel span{font-size:13.5px;letter-spacing:.7px;text-transform:uppercase;font-weight:600;
 color:var(--ink);padding-bottom:3px}
.maplabel em{font-family:var(--mono);font-style:normal;font-size:12px;letter-spacing:1px;
 text-transform:uppercase;color:var(--muted);margin-left:auto}
.mapcard .cap{font-size:12.5px;color:var(--muted);margin:8px 0 0}
.plan{display:grid;grid-template-columns:repeat(3,1fr);gap:14px;margin:0 0 6px}
.thrust{position:relative;background:#fff;border:1px solid var(--line);border-radius:10px;padding:12px 14px;
 height:400px;display:flex;flex-direction:column;overflow:hidden}
.thrust.scrolls::after{content:'';position:absolute;left:1px;right:1px;bottom:1px;height:30px;
 background:linear-gradient(rgba(255,255,255,0),#fff 78%);border-radius:0 0 9px 9px;pointer-events:none}
.thrust h3{font-family:var(--mono);font-size:12.5px;letter-spacing:1.2px;text-transform:uppercase;
 color:var(--accent);margin:0 0 8px;font-weight:700;line-height:1.35}
.act{display:flex;gap:8px;font-size:15px;line-height:1.42;padding:5px 0;border-top:1px solid #ece5d8}
.act:first-of-type{border-top:none;padding-top:0}
.act b{font-family:var(--mono);font-size:12.5px;letter-spacing:.3px;color:var(--muted);white-space:nowrap;padding-top:2px;flex:none}
.ttabs{display:flex;gap:6px;margin:2px 0 9px;padding-bottom:8px;border-bottom:1px solid #e4dccf}
.ttab{font-family:var(--mono);font-size:11px;letter-spacing:1.1px;text-transform:uppercase;
 background:#dcebc4;border:1px solid #a8c781;border-radius:5px;padding:4px 9px;cursor:pointer;
 color:#1d4d00;opacity:1;font-weight:700}
.ttab:hover{background:#cfe3b2;color:#123300}
.ttab.on{background:var(--accent);border-color:var(--accent);color:#fff;opacity:1;font-weight:700}
.ttabs--trig .ttab{font-size:12px;letter-spacing:1.2px;padding:5px 10px;background:#dcebc4;
 border:1px solid #a8c781;color:#1d4d00;opacity:1;font-weight:700}
.ttabs--trig .ttab:hover{background:#cfe3b2;color:#123300}
.ttab--adv{margin-left:auto;--pc:#8a3f14}
.adv{padding:18px 22px 20px;background:#fff;border:1px solid var(--line);border-top:none;border-radius:0 0 12px 12px}
.adv__head{display:flex;align-items:baseline;justify-content:space-between;gap:14px;
 border-bottom:1px solid #e6e0d4;padding-bottom:9px;margin-bottom:16px}
.adv__t{font-family:var(--mono);font-size:12px;letter-spacing:1.6px;text-transform:uppercase;
 color:var(--accent);font-weight:700}
.adv__when{font-family:var(--mono);font-size:11px;letter-spacing:.6px;color:var(--muted)}
.adv__cols{display:grid;grid-template-columns:1fr 1fr;gap:0}
.adv__col{padding:0 26px 0 0}
.adv__col + .adv__col{padding:0 0 0 26px;border-left:1px solid #e6e0d4}
.adv__h{font-family:var(--mono);font-size:11px;letter-spacing:1.3px;text-transform:uppercase;
 color:var(--accent);margin:0 0 12px}
.adv__acts{margin:0 0 10px;padding-left:20px}
.adv__acts li{font-size:16px;line-height:1.55;margin:0 0 9px;color:var(--ink)}
.adv__acts--pub{padding-left:18px}
.adv__calm{font-size:16px;line-height:1.55;color:var(--ink);margin:0}
@media (max-width:820px){
 .adv__cols{grid-template-columns:1fr}
 .adv__col{padding:0 0 16px}
 .adv__col + .adv__col{padding:16px 0 0;border-left:none;border-top:1px solid #e6e0d4}
}

.ttabs--trig .ttab.on{background:var(--pc,var(--accent));border-color:var(--pc,var(--accent));
 color:#fff;opacity:1;font-weight:700;padding-bottom:5px}
.pane{display:none;flex:1;min-height:0;overflow-y:auto;padding-right:6px}
.rulesband{background:#eed7c3;border:1px solid #dcbfa6;border-radius:14px;padding:4px 20px 6px;margin:0 0 18px}
.rulesband h2{margin:18px 0 12px}
.rulesband .tabgroup{margin-bottom:14px}
.tabgroup{margin-bottom:18px}
/* the plan cards are a fixed 400 pixels tall: the tab group has to be a flex
   column that fills the card, or the pane grows to its content and the card
   clips it with no scrollbar */
.thrust .tabgroup{display:flex;flex-direction:column;flex:1;min-height:0;margin-bottom:0}
.thrust .pane{flex:1 1 auto;min-height:0}
.tabgroup > .pane{padding-top:2px}
.rule{border:1px solid var(--line);border-radius:10px;background:#fff;margin:0 0 12px;overflow:hidden}
.rule__when{display:flex;align-items:center;gap:10px;flex-wrap:wrap;padding:11px 16px;
 background:#eee8dc;border-bottom:1px solid var(--line)}
.rule__th{font-family:var(--display);font-size:20px;line-height:1.25;flex:1;min-width:220px}
.rule__body{display:grid;grid-template-columns:118px 1fr;gap:0 16px;padding:12px 16px}
.rule__k{display:flex;align-items:center;font-family:var(--mono);font-size:10.5px;letter-spacing:1.1px;
 text-transform:uppercase;color:var(--muted);padding:5px 0;border-top:1px solid #ece5d8}
.rule__k--top{align-items:flex-start;padding-top:13px}
.rule__v{display:flex;align-items:center;font-size:15px;padding:5px 0;border-top:1px solid #ece5d8}
.rule__v b{font-weight:600}
.steps{margin:0;padding-left:17px}
.steps li{margin:3px 0 7px;padding-left:1px}
.stepchips{display:flex;flex-wrap:wrap;gap:5px;margin:4px 0 0}
.stepchips span{font-family:var(--mono);font-size:9.5px;letter-spacing:.4px;background:#eef3e6;
 border:1px solid #cddcb8;border-radius:4px;padding:1px 5px;color:#3f5a24}
.rule__on{display:flex;flex-wrap:wrap;gap:6px}
.rule__on span{font-family:var(--mono);font-size:10.5px;letter-spacing:.4px;background:#eee8dc;
 border:1px solid #e6e0d4;border-radius:4px;padding:2px 6px;color:var(--muted)}
@media (max-width:700px){.rule__body{grid-template-columns:1fr}.rule__k{padding-top:9px}}
.pane.on{display:block}
.pane::-webkit-scrollbar{width:8px}
.pane::-webkit-scrollbar-thumb{background:rgba(32,88,0,.22);border-radius:4px}
.pane::-webkit-scrollbar-track{background:transparent}
.pane{scrollbar-width:thin;scrollbar-color:rgba(32,88,0,.22) transparent}
.wkh{font-family:var(--mono);font-size:8.5px;letter-spacing:1.1px;text-transform:uppercase;color:#1f4e79;
 margin:10px 0 4px;padding-top:8px;border-top:1px solid #dfe7ee}
.wk{display:flex;gap:8px;font-size:14px;line-height:1.4;padding:3px 0}
.wk b{font-family:var(--mono);font-size:11px;letter-spacing:.3px;color:#1f4e79;white-space:nowrap;flex:none;padding-top:2px}
.wk em{font-style:normal;font-family:var(--mono);font-size:10.5px;letter-spacing:.5px;color:var(--muted);opacity:.94;margin-left:auto;flex:none;padding-top:2px}
@media (max-width:1000px){.plan{grid-template-columns:repeat(2,1fr)}}
@media (max-width:700px){.plan{grid-template-columns:1fr}}
.statusbar{display:grid;grid-template-columns:minmax(0,1.35fr) minmax(0,1fr);gap:16px;align-items:center;
 background:#fff;border:1px solid var(--line);border-radius:12px;padding:12px 18px;margin:0 0 16px}
.statusbar__group{display:flex;align-items:center;justify-content:flex-start;gap:22px;min-width:0;
 padding-right:16px}
.statusbar__when{font-family:var(--mono);font-size:11px;letter-spacing:.7px;color:var(--muted);
 opacity:.96;justify-self:end;position:relative;top:1px}
.statusbar__t{font-family:var(--mono);font-size:11.5px;letter-spacing:1.4px;text-transform:uppercase;
 color:var(--accent);font-weight:700;flex:none;position:relative;top:1px;
 margin-right:-11px}
.fc{display:flex;align-items:center;gap:7px;font-family:var(--mono);font-size:11.5px;letter-spacing:.5px;
 color:var(--muted);border-left:1px solid #e6e0d4;padding-left:13px;margin-left:auto}
.fc__t{font-size:10px;letter-spacing:1.3px;text-transform:uppercase;opacity:.75}
.fc b{font-weight:700;color:var(--ink)}
.st{display:flex;align-items:center;gap:7px;font-size:15px;color:var(--muted)}
.st__dot{width:11px;height:11px;border-radius:50%;border:1.5px solid #b9b1a6;background:transparent;flex:none}
.st--on{color:var(--ink);font-weight:600}
.st--on .st__dot{border-color:transparent;background:var(--c,#772a0c)}
.st--unknown{opacity:.7}
.st--unknown .st__dot{border-color:#c8a05a;border-style:dashed}
.st__e{font-family:var(--mono);font-size:10.5px;color:var(--muted);opacity:.75}
@media (max-width:900px){.statusbar{gap:10px}.statusbar__n{margin-left:0}}
.firstrow{display:grid;grid-template-columns:minmax(0,1.35fr) minmax(0,1fr);
 grid-template-rows:auto auto;gap:16px;margin:0 0 16px;align-items:stretch}
.firstrow .climate{grid-column:1;grid-row:1}
.firstrow .rightcol{grid-column:2;grid-row:1;display:flex;flex-direction:column;gap:16px;min-width:0}
.firstrow .rightcol .air{flex:1}
.firstrow .seasoncard{grid-column:1;grid-row:2;display:flex;flex-direction:column}
.firstrow .res{grid-column:2;grid-row:2}
.climate{background:#fff;border:1px solid var(--line);border-radius:12px;padding:14px 18px 12px;
 display:flex;flex-direction:column}
.seasoncard{background:#fff;border:1px solid var(--line);border-radius:12px;padding:0 18px 12px}
.fc-card{background:#fff;border:1px solid var(--line);border-radius:12px;overflow:hidden;display:flex;flex-direction:column}
.fc-card__head{background:#eee8dc;border-bottom:1px solid var(--line);padding:10px 16px 9px;
 display:flex;align-items:center;justify-content:space-between;gap:12px}
.fc-card__t{font-family:var(--mono);font-size:14px;letter-spacing:1.3px;text-transform:uppercase;color:#6b655d;margin:0}
.fc-card__b{padding:12px 16px 14px}
.fc-grid{display:grid;grid-template-columns:0.75fr repeat(3,1fr) auto;gap:9px 14px;align-items:center}
.fcd__n{font-family:var(--mono);font-size:12px;letter-spacing:1px;text-transform:uppercase;color:var(--muted);opacity:.96;text-align:center}
.fc-rule{grid-column:1 / -1;height:1px;background:#e6e0d4;margin:-3px 0 1px}
.fc-lab{display:flex;align-items:center;justify-content:center;gap:6px;font-family:var(--mono);font-size:12px;color:var(--muted);opacity:.9}
.fc-unit{font-family:var(--mono);font-size:11.5px;color:var(--muted);opacity:.96;text-align:center}
.fc-lab svg{width:17px;height:17px;flex:none}
.fc-v{font-family:var(--mono);font-size:16px;color:var(--ink);font-weight:700;text-align:center}
.fc-lo{font-weight:400;color:var(--muted);opacity:.9}
.fc-card__src{font-family:var(--mono);font-size:10.5px;letter-spacing:.4px;color:var(--muted);opacity:.94;flex:none}
.res{background:#fff;border:1px solid var(--line);border-radius:12px;display:flex;flex-direction:column;overflow:hidden}
.res__head{background:#eee8dc;border-bottom:1px solid var(--line);padding:11px 16px 11px;
 display:grid;grid-template-columns:1fr auto;grid-template-rows:auto auto;align-items:center;
 align-content:center;row-gap:1px;column-gap:14px}
.res__name{grid-column:1;grid-row:1;align-self:auto}
.res__sub{grid-column:1;grid-row:2;align-self:auto}
.res__big{grid-column:2;grid-row:1 / span 2;align-self:center;font-size:44px;line-height:1}
.res__body{padding:10px 16px 12px;display:flex;flex-direction:column;flex:1}
.res .card__t{margin:0 0 3px;font-size:12.5px;color:#6b655d}
.res__top{display:flex;align-items:baseline;justify-content:space-between;gap:12px;margin:-7px 0 2px}
.res__basis{font-family:var(--mono);font-size:9.5px;letter-spacing:.9px;text-transform:uppercase;
 color:var(--muted);opacity:.94;margin-left:8px;font-weight:400}
.res__p.res__p--state{font-size:13px;letter-spacing:.3px;color:var(--muted);font-weight:400}
.res__arw{width:10px;height:12px;margin-left:4px;color:var(--accent);
 display:inline-block;vertical-align:-1px}
.res__pb{font-family:var(--mono);font-size:9px;letter-spacing:.8px;text-transform:uppercase;
 color:var(--muted);opacity:.92;margin-left:5px;font-weight:400}
.res__name{font-family:var(--display);font-size:25px;line-height:1.15;color:var(--ink)}
.res__unit-in{font-family:var(--mono);font-size:11.5px;letter-spacing:.6px;color:var(--muted);
 opacity:.96;margin-left:6px;vertical-align:2px;font-weight:400}
.res__big{font-family:var(--display);color:var(--accent);flex:none}
.res__unit{font-family:var(--mono);font-size:12px;letter-spacing:1.1px;margin-left:5px;opacity:.75}
.res__sub2{display:flex;align-items:baseline;justify-content:space-between;gap:12px;margin:0}
.res__sub{font-family:var(--mono);font-size:11.5px;letter-spacing:.6px;color:var(--muted);
 margin:0;line-height:1.15}
.res__date{font-family:var(--mono);font-size:11.5px;letter-spacing:.5px;color:var(--muted);opacity:.85}
.res__row{display:grid;grid-template-columns:1fr auto;gap:10px;padding:6px 0;border-top:1px solid #ece5d8;
 flex:1 1 auto;align-content:center}
.res__col{display:flex;flex-direction:column;gap:1px;min-width:0}
.res__col--r{align-items:flex-end;text-align:right}
.res__l2{font-family:var(--mono);line-height:1.42;font-size:11.5px;letter-spacing:.3px;color:var(--muted)}
.res__row:first-of-type{border-top:none}
.res__n{flex:1;font-weight:600;font-size:14.5px;line-height:1.4}
.res__p{font-size:14.5px;font-weight:600;line-height:1.4;color:var(--ink)}
.res__lv{font-family:var(--mono);line-height:1.42;font-size:11.5px;color:var(--muted);white-space:nowrap}
.res__src{font-family:var(--mono);font-size:10.5px;letter-spacing:.4px;color:var(--muted);opacity:.94;
 margin:auto 0 0;padding:8px 0 4px;border-top:1px solid #ece5d8;line-height:1.5}
.res__f{font-family:var(--mono);font-size:10px;color:var(--muted);opacity:.96;white-space:nowrap}
@media (max-width:900px){
  .firstrow{grid-template-columns:1fr;grid-template-rows:none}
  /* the explicit column 2 placements would make an implicit second column and
     squeeze the cards into half the width */
  .firstrow .climate,.firstrow .rightcol,.firstrow .seasoncard,.firstrow .res{grid-column:1;grid-row:auto}
  .air{max-height:none !important}
}
@media (max-width:560px){
  .statusbar{grid-template-columns:1fr;gap:8px}
  .statusbar__when{justify-self:start}
}
.climate svg{width:100%;height:auto;display:block;margin-top:30px}
.climate__head{display:flex;align-items:baseline;
 margin:-14px -18px 8px;padding:9.5px 18px;
 background:#eee8dc;border-bottom:1px solid var(--line)}
.climate__legend{display:flex;flex-direction:column;align-items:flex-end;gap:2px;margin:10px 0 2px}
.climate__legend .climate__key:last-child{margin-top:1px}
.climate__right{display:contents}
.climate__t{font-family:var(--mono);font-size:11px;letter-spacing:1.4px;text-transform:uppercase;
 color:var(--accent);font-weight:700}
.climate__key{font-family:var(--mono);font-size:10.5px;letter-spacing:.6px;color:var(--muted);opacity:.85}
.climate__key{white-space:nowrap}
.fcline{display:flex;align-items:baseline;gap:12px;font-family:var(--mono);font-size:11px;letter-spacing:.5px;
 color:var(--muted);margin:8px 0 0;padding-top:8px;border-top:1px solid #e4dccf}
.fcline__t{font-size:10px;letter-spacing:1.3px;text-transform:uppercase;opacity:.75}
.fcline b{color:var(--ink);font-weight:700;font-size:12px}
.fcline__d{margin-left:auto;opacity:.75}
.season{margin:0;padding-top:0;border-top:none;flex:1;display:flex;flex-direction:column;
 justify-content:space-between}
.season__h{display:flex;flex-direction:column;align-items:flex-start;gap:2px;
 margin:0 -18px 10px;padding:11.7px 18px 10.3px;background:#eee8dc;border-bottom:1px solid var(--line)}
.season__h .cardtitle__q{margin-left:0}
.season__t{font-family:var(--mono);font-size:10.5px;letter-spacing:1.3px;text-transform:uppercase;color:var(--muted);flex:1}
.season__b{font-family:var(--mono);font-size:10px;color:var(--muted);opacity:.7}
.srow{display:grid;grid-template-columns:58px 1fr;gap:2px 14px;align-items:stretch;padding:4px 0}
.srow__ic{display:flex;align-items:center;justify-content:center;min-height:100%}
.srow__icon{width:58px;height:100%;min-height:58px;display:block}
.srow__body{display:flex;flex-direction:column;gap:3px;min-width:0}
.srow__lab{margin-bottom:2px}
.srow__lab{font-family:var(--mono);font-size:15px;letter-spacing:1.1px;text-transform:uppercase;
 color:var(--ink);text-align:right}
.srow__n{font-size:13.5px;color:var(--ink)}
.srow__bar{position:relative;height:14px;background:#ece5d8;border-radius:3px;overflow:hidden;
 margin-left:20%;margin-bottom:5px}
.srow__fill{position:absolute;left:0;top:0;bottom:0;background:#8ab6d8;border-radius:3px}
.srow__mark{position:absolute;top:-2px;bottom:-2px;width:2px;background:#8a3f14}
.srow__v{font-family:var(--mono);font-size:12px;text-align:right;color:var(--muted)}
.srow__v b{color:var(--accent);font-weight:700}
.climate__key i{display:inline-block;width:10px;height:10px;border-radius:2px;margin:0 5px 0 0;vertical-align:-1px}
.footrule{margin:36px -24px 34px;height:2px;box-sizing:content-box;
 border-top:4px solid #205800;border-bottom:4px solid #60a000}
.measured{display:grid;grid-template-columns:repeat(2,1fr);gap:12px}
.measured div{background:#fff;border:1px solid var(--line);border-radius:10px;padding:12px 14px}
.measured b{display:block;font-family:var(--display);font-size:22px;font-weight:400;margin-bottom:2px}
.measured span{font-size:13.5px;color:var(--muted)}
.pick{display:grid;gap:10px;margin:10px 0 0}
.pick a{display:block;background:#fff;border:1px solid var(--line);border-radius:10px;padding:14px 16px;
 text-decoration:none;color:var(--ink)}
.pick a:hover{border-color:#205800}
.pick b{font-family:var(--display);font-size:22px;font-weight:400;display:block}
.pick span{font-size:12.5px;color:var(--muted)}
footer{margin:38px 0 40px;padding-top:16px;border-top:1px solid var(--line);font-size:13.5px;color:var(--muted)}
@media (max-width:820px){.measured{grid-template-columns:1fr}th,td{padding:9px 10px;font-size:12.5px}}
.publine{margin:18px 0 0;padding-top:10px;border-top:1px solid var(--line);
 font-family:var(--mono);font-size:10.5px;letter-spacing:.8px;text-transform:uppercase;
 color:var(--muted);display:flex;justify-content:space-between;gap:12px;flex-wrap:wrap}
/* embed mode: the page fills the frame, with no header and no outer padding.
   The header stays in the file so the archival snapshot keeps its structure */
body.embed{margin:0;background:var(--paper)}
body.embed .wrap{max-width:none;padding:0;margin:0}
body.embed .header{display:none !important}   /* the hero rules carry !important */
body.embed .footrule{margin:0}
body.embed .publine{margin:0;padding:8px 14px 10px;background:var(--paper)}
</style>
</head>
<body>
<div class="wrap">
  <header class="header">
    <div>
      <div class="header__eyebrow">Mapunity</div>
      <h1 class="header__title">City resilience</h1>
      <p class="header__sub">South Bengaluru</p>
    </div>
    <a href="index.html" aria-label="Resilience home"><img class="header__logo" src="logos/resilience-mark.png" alt="Resilience"></a>
  </header>

  <div id="view"></div>
  <div class="publine"><span>Published by Mapunity</span><span>Bengaluru South City Corporation</span></div>
  <div class="footrule" aria-hidden="true"></div>

</div>

<script>
var CITIES = __DATA__;
var current = 0;
function esc(s){ return String(s).replace(/[&<>]/g, function(c){ return {'&':'&amp;','<':'&lt;','>':'&gt;'}[c]; }); }

function cityPage(c){
  var rows = c.hazards.map(function(h){
    return '<tr><td class="h">' + esc(h.hazard) + '</td>' +
      '<td>' + esc(h.trigger) + '<div class="src">' + esc(h.scale) + '</div></td>' +
      '<td>' + esc(h.starts) + '</td>' +
      '<td>' + esc(h.owner) + '<div class="src">' + esc(h.window) + '</div></td>' +
      '<td>' + esc(h.where) + '</td></tr>';
  }).join('');
  var assetById = {};
  (c.assets || []).forEach(function(a){ assetById[a.id] = a; });
  var levelOf = function(h){
    if (!h.levels) return null;
    var hit = h.levels.filter(function(l){ return l.name === h.level; })[0];
    return hit || h.levels[0];
  };
  var advisory = '';
  if (c.status && c.status.triggers){
    var hz = {};
    (c.hazards || []).forEach(function(h){ hz[h.id] = h; });
    var inForce = c.status.triggers.filter(function(t){ return t.state === 'on'; });

    function standardFor(t){
      var adv = (c.advisories || {})[t.id];
      if (!adv) return null;
      var h = hz[t.id] || {};
      var key = h.level || Object.keys(adv.levels)[0];
      return adv.levels[key] || null;
    }

    var left = inForce.map(function(t){
      var std = standardFor(t);
      var lines = std ? std.officials : [];
      var steps = lines.map(function(x){ return '<li>' + esc(x) + '</li>'; }).join('');
      return steps ? '<ul class="adv__acts">' + steps + '</ul>' : '';
    }).join('');

    var right = inForce.map(function(t){
      var std = standardFor(t);
      var lines = std ? std.public : [];
      var steps = lines.map(function(x){ return '<li>' + esc(x) + '</li>'; }).join('');
      return steps ? '<ul class="adv__acts adv__acts--pub">' + steps + '</ul>' : '';
    }).join('');

    var noneInForce = !inForce.length;
    advisory = '<div class="adv">' +
      '<div class="adv__head"><span class="adv__t">Recommendations</span>' +
        '<span class="adv__when">' + esc(c.status.as_of) + '</span></div>' +
      '<div class="adv__cols">' +
        '<div class="adv__col"><h3 class="adv__h">For officials</h3>' +
          (noneInForce
            ? '<p class="adv__calm">No trigger is in force. Keep the routine checks and the standing watch on the season.</p>'
            : left) +
        '</div>' +
        '<div class="adv__col"><h3 class="adv__h">For the public</h3>' +
          (noneInForce
            ? '<p class="adv__calm">Nothing is being asked of you today.</p>'
            : right) +
        '</div>' +
      '</div></div>';
  }
  var ruleTabs = (c.hazards || []).map(function(h, i){
    var lv = levelOf(h);
    var colour = (h.level && lv) ? lv.colour : h.pillColour;
    var first = (i === 0 && !advisory);
    return '<button class="ttab' + (first ? ' on' : '') + '" role="tab" aria-selected="' + (first ? 'true' : 'false') +
      '" data-pane="rt-' + i + '"' + (colour ? ' style="--pc:' + esc(colour) + '"' : '') + '>' +
      esc(h.tab || h.pill || h.hazard) + '</button>';
  }).join('');
  var ruleCards = (c.hazards || []).map(function(h){
    var src = levelOf(h) || h;
    return '<div class="rule">' +
      '<div class="rule__when"><span class="rule__th">' +
        esc(h.levels ? (h.level_note || '') : (src.threshold || src.trigger || '')) + '</span></div>' +
      '<div class="rule__body">' +
        '<div class="rule__k">Who acts</div><div class="rule__v"><b>' + esc(src.owner) + '</b></div>' +
        '<div class="rule__k' + (Array.isArray(src.starts) ? ' rule__k--top' : '') + '">What starts</div><div class="rule__v">' +
          (Array.isArray(src.starts)
            ? '<ul class="steps">' + src.starts.map(function(x){
                var t = (typeof x === 'string') ? x : x.t;
                var ids = (x && x.a) ? x.a : [];
                var chips = ids.map(function(id){
                  var a = assetById[id];
                  return '<span>' + esc(a ? a.item : id) + '</span>';
                }).join('');
                return '<li>' + esc(t) + (chips ? '<span class="stepchips">' + chips + '</span>' : '') + '</li>';
              }).join('') + '</ul>'
            : esc(src.starts)) + '</div>' +
        '<div class="rule__k">Within</div><div class="rule__v">' + esc(src.window) + '</div>' +
        '<div class="rule__k">Armed</div><div class="rule__v">' + esc(src.armed || '') + '</div>' +
        '<div class="rule__k">Where</div><div class="rule__v">' + esc(src.where) + '</div>' +
      '</div></div>';
  });
  var advTab = advisory
    ? '<button class="ttab ttab--adv on" role="tab" aria-selected="true" data-pane="rt-adv">Recommendations</button>'
    : '';
  var advPane = advisory ? '<div class="pane on" id="rt-adv" role="tabpanel">' + advisory + '</div>' : '';

  var rules = '<div class="tabgroup"><div class="ttabs ttabs--trig" role="tablist">' + ruleTabs + advTab + '</div>' +
    (c.hazards || []).map(function(h, i){
      return '<div class="pane' + (i === 0 && !advisory ? ' on' : '') + '" id="rt-' + i + '" role="tabpanel">' + ruleCards[i] + '</div>';
    }).join('') + advPane + '</div>';

  var airCard = '';
  if (c.air && c.air.stations){
    var bandColour = {
      'good': '#1c7c45', 'satisfactory': '#8a9410', 'moderate': '#c07d05',
      'poor': '#c9481a', 'very poor': '#a81f16', 'severe': '#6d0f0c'
    };
    var worstName = (c.air.worst || {}).name;
    var airRows = c.air.stations.filter(function(st){ return st.aqi != null; })
      .sort(function(a, b){ return b.aqi - a.aqi; }).map(function(st){
      var col = bandColour[st.band] || '#8a8378';
      var aqi = (st.aqi != null) ? st.aqi : '&mdash;';
      return '<div class="air__row">' +
        '<span class="air__n">' + esc(st.name) +
          '<span class="air__net">' + esc(st.net || '') + '</span></span>' +
        '<span class="air__v"><span class="air__b">' + esc(st.band || '') + '</span>' +
          '<b style="color:' + col + '">' + aqi + '</b></span></div>';
    }).join('');
    var worst = c.air.worst || {};
    var rg = c.air.range || [];
    var byValue = function(v){
      var hit = c.air.stations.filter(function(st){ return st.aqi === v; })[0] || {};
      return bandColour[hit.band] || '#8a8378';
    };
    airCard = '<div class="air"><div class="air__head">' +
      '<span class="cardtitle">Air quality</span>' +
      '<span class="air__big">' +
        (rg.length ? '<b style="color:' + byValue(rg[0]) + '">' + rg[0] + '</b>' +
          '<span class="air__dash">&ndash;</span>' +
          '<b style="color:' + byValue(rg[1]) + '">' + rg[1] + '</b>' : '') + '</span></div>' +
      '<div class="air__body">' + airRows + '</div>' +
      '<p class="air__src">' + esc(c.air.source || '') + ' &middot; ' + c.air.stations.filter(function(x){ return x.aqi != null; }).length +
        ' readings at ' + esc(c.air.as_of || '') + '</p></div>';
  }

  var planBlock = '';
  if (c.plan && c.plan.thrusts && c.plan.thrusts.length){
    planBlock = '<h2>' + esc(c.plan.title || 'Climate action plan') + '</h2>' +
      '<div class="plan">' + c.plan.thrusts.map(function(t){
        var items = (c.plan.items || []).filter(function(i){ return i.thrust === t.name; });
        var wid = 'th' + Math.random().toString(36).slice(2, 8);
        var worksPane = items.length
          ? items.map(function(i){
              return '<div class="wk"><b>' + esc(i.asset || i.kind) + '</b><span>' + esc(i.item) + '</span>' +
                     '<em>' + esc(i.role) + '</em></div>';
            }).join('')
          : '<p class="note" style="margin:2px 0 0">None budgeted under this thrust.</p>';
        return '<div class="thrust"><h3>' + esc(t.name) + '</h3>' +
          '<div class="tabgroup"><div class="ttabs" role="tablist">' +
            '<button class="ttab on" role="tab" aria-selected="true" data-pane="' + wid + '-a">Actions (' + t.actions.length + ')</button>' +
            '<button class="ttab" role="tab" aria-selected="false" data-pane="' + wid + '-w">Budgeted works' +
              (items.length ? ' (' + items.length + ')' : '') + '</button>' +
          '</div>' +
          '<div class="pane on" id="' + wid + '-a" role="tabpanel">' +
            t.actions.map(function(a){
              return '<div class="act"><b>' + esc(a.id) + '</b><span>' + esc(a.text) + '</span></div>';
            }).join('') +
          '</div>' +
          '<div class="pane" id="' + wid + '-w" role="tabpanel">' + worksPane + '</div>' +
          '</div></div>';
      }).join('') + '</div>';
  }

  var st = c.status || {lines: []};
  var statusRows = (st.lines || []).map(function(l){
    return '<div class="row"><div class="k"><span>' + esc(l.k) + '</span><b>' + esc(l.v) + '</b></div>' +
           '<span class="n">' + esc(l.n) + '</span></div>';
  }).join('');

  var climate = '';
  if (c.climate && c.climate.rain && c.climate.rain.length === 12){
    var cl = c.climate, W = 660, H = 364, top = 6, base = 324, bw = 26;
    var rainMax = Math.max.apply(null, cl.rain) * 1.03;
    var tHi = 40, tLo = 10;
    var months = ['Jan','Feb','Mar','Apr','May','Jun','Jul','Aug','Sep','Oct','Nov','Dec'];
    function yRain(v){ return base - (v / rainMax) * (base - top); }
    function yTemp(v){ return base - ((v - tLo) / (tHi - tLo)) * (base - top); }
    var LM = 42, RM = 34, PW = W - LM - RM;
    // December to the January thirteen months later: the seasonal cycle closes on
    // itself instead of being cut at 31 December, where the year boundary falls in
    // the middle of the cool, dry stretch
    var order = [11, 0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 0];
    // fourteen points from mid-December to mid-January: the first and last sit
    // on the plot edges, so there is no flat run at either end
    var slot = PW / (order.length - 1);
    var bars = '', labels = '', tmaxPts = [], tminPts = [];
    order.forEach(function(m, i){
      var cx = LM + slot * i;
      // the band runs fourteen slots to close the year, but the rain is one
      // value per month: no bar for the December at the start or the January at
      // the end, which would be the same months drawn twice
      if (i >= 1 && i <= 12){
        bars += '<rect x="' + (cx - bw/2).toFixed(1) + '" y="' + yRain(cl.rain[m]).toFixed(1) + '" width="' + bw +
                '" height="' + (base - yRain(cl.rain[m])).toFixed(1) + '" rx="2" fill="#8ab6d8"/>';
      }
      // the December and January points sit outside the clipped year, so their
      // labels would name a slot the axis no longer shows
      if (i > 0 && i < order.length - 1){
        labels += '<text x="' + cx.toFixed(1) + '" y="' + (base + 16) + '" text-anchor="middle" ' +
                  'font-family="JetBrains Mono, monospace" font-size="11.5" fill="#2b2721">' + months[m] + '</text>';
      }
      tmaxPts.push([cx, yTemp(cl.tmax[m])]);
      tminPts.push([cx, yTemp(cl.tmin[m])]);
    });
    // today's range, drawn inside December: a thin red line, no label, no padding
    var today = (c.forecast && c.forecast.days && c.forecast.days[0]) || null;
    var todayMark = '';
    if (today && today.tmax != null && today.tmin != null){
      var parts = (today.d || '').split(' ');
      var dayNow = parseInt(parts[0], 10), mNow = parts[1];
      var mIdx = months.indexOf(mNow);
      if (mIdx < 0) mIdx = 11;
      var slotOf = function(m){ return m === 11 ? 12 : (m === 0 ? 1 : m + 1); };
      // place it at the day, not the middle of the month: a slot runs from the 1st
      // to the last day, and its point sits at the centre
      var mLen = [31,28,31,30,31,30,31,31,30,31,30,31][mIdx];
      var frac = (dayNow >= 1 && dayNow <= mLen) ? (dayNow - 0.5) / mLen : 0.5;
      var tx = LM + slot * (slotOf(mIdx) - 0.5 + frac);
      var yTop = yTemp(today.tmax), yBot = yTemp(today.tmin);
      var cap = 4;   // half the width of the end strokes
      var red = ' stroke="#14110e" stroke-width="2" stroke-linecap="butt"';
      todayMark =
        '<line x1="' + tx.toFixed(1) + '" y1="' + yTop.toFixed(1) +
          '" x2="' + tx.toFixed(1) + '" y2="' + yBot.toFixed(1) + '"' + red + '/>' +
        '<line x1="' + (tx - cap).toFixed(1) + '" y1="' + yTop.toFixed(1) +
          '" x2="' + (tx + cap).toFixed(1) + '" y2="' + yTop.toFixed(1) + '"' + red + '/>' +
        '<line x1="' + (tx - cap).toFixed(1) + '" y1="' + yBot.toFixed(1) +
          '" x2="' + (tx + cap).toFixed(1) + '" y2="' + yBot.toFixed(1) + '"' + red + '/>';
    }
    // the band covers the whole year, not the twelve month centres: carry January's
    // value back to the left edge and December's out to the right edge, or the
    // shape reads as 15 Jan to 15 Dec and looks cut off at both ends
    var hiPts = tmaxPts;
    var loPts = tminPts;
    var band = 'M' + hiPts.map(function(p){ return p[0].toFixed(1) + ' ' + p[1].toFixed(1); }).join(' L') +
               ' L' + loPts.slice().reverse().map(function(p){ return p[0].toFixed(1) + ' ' + p[1].toFixed(1); }).join(' L') + ' Z';
    var line = 'M' + hiPts.map(function(p){ return p[0].toFixed(1) + ' ' + p[1].toFixed(1); }).join(' L');
    var lineLo = 'M' + loPts.map(function(p){ return p[0].toFixed(1) + ' ' + p[1].toFixed(1); }).join(' L');
    var tAxis = '';
    [10, 20, 30, 40].forEach(function(v){
      tAxis += '<text x="' + (W - 2) + '" y="' + (yTemp(v) + 3).toFixed(1) + '" text-anchor="end" ' +
               'font-family="JetBrains Mono, monospace" font-size="12" fill="#8a3f14">' + v + '&#176;</text>';
    });
    var grid = '';
    [0, 50, 100, 150, 200].forEach(function(v){
      if (v <= rainMax){
        grid += '<line x1="' + LM + '" y1="' + yRain(v).toFixed(1) + '" x2="' + (LM + PW) + '" y2="' + yRain(v).toFixed(1) +
                '" stroke="#e4dccf" stroke-width="1"/>' +
                '<text x="' + (LM - 7) + '" y="' + (yRain(v) + 4).toFixed(1) + '" text-anchor="end" font-family="JetBrains Mono, monospace" ' +
                'font-size="12" fill="#57514a">' + v + '</text>';
      }
    });
    var seasonBlock = '';
    if (cl.seasons && cl.seasons.length){
      seasonBlock = '<div class="season"><div class="season__h">' +
          '<span class="cardtitle">This season, against normal</span>' +
          '<span class="cardtitle__q">' + esc(cl.seasons[0].basis.split(',')[0]) + '</span></div>' +
        cl.seasons.map(function(sn){
          var ratio = sn.actual / sn.normal;
          var dep = (sn.actual - sn.normal) / sn.normal * 100;
          var w = Math.min(ratio, 1.25) / 1.25 * 100;
          var mark = 1 / 1.25 * 100;
          var fromSW = /SW/i.test(sn.name);
          var arrow = fromSW
            ? '<path d="M7 27 L27 7" /><path d="M19 7 H27 V15" />'
            : '<path d="M27 7 L7 27" /><path d="M15 27 H7 V19" />';
          var icon = '<svg class="srow__icon" viewBox="0 0 34 34" aria-hidden="true">' +
            '<g fill="none" stroke="#1f4e79" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round">' +
            arrow + '</g>' +
            '<g fill="none" stroke="#8ab6d8" stroke-width="1.8" stroke-linecap="round">' +
            (fromSW ? '<path d="M4 26 L10 20" /><path d="M12 31 L17 26" />'
                    : '<path d="M28 16 L21 23" /><path d="M20 9 L15 14" />') + '</g></svg>';
          return '<div class="srow"><span class="srow__ic">' + icon + '</span>' +
            '<div class="srow__body">' +
              '<span class="srow__lab">' + esc(sn.name) + '</span>' +
              '<span class="srow__bar"><span class="srow__fill" style="width:' + w.toFixed(1) + '%"></span>' +
              '<span class="srow__mark" style="left:' + mark.toFixed(1) + '%"></span></span>' +
              '<span class="srow__v">' + sn.actual.toFixed(0) + ' of ' + sn.normal.toFixed(0) + ' mm &nbsp;' +
              '<b>' + Math.abs(dep).toFixed(0) + '% ' + (dep < 0 ? 'deficit' : 'surplus') + '</b></span>' +
            '</div></div>';
        }).join('') +
        '<div class="srow" style="grid-template-columns:1fr;margin-top:4px">' +
          '<span class="srow__v" style="display:flex;justify-content:space-between;gap:14px">' +
          cl.seasons.map(function(sn){ return '<span>' + esc(sn.name + ', ' + sn.period) + '</span>'; }).join('') +
          '</span></div>' +
        '</div>';
    }
    climate = '<div class="climate"><div class="climate__head">' +
        '<span class="cardtitle" style="grid-column:1;grid-row:1">Historical data</span>' +
      '</div>' +
      '<div class="climate__legend">' +
        '<span class="climate__key"><i style="background:#8ab6d8"></i>Rain, mm</span>' +
        '<span class="climate__key"><i style="background:#c25a12;opacity:.35"></i>Temperature, ' + '&#176;C' + '</span>' +
        '<span class="climate__key">' + esc(c.climate.source) + '</span>' +
      '</div>' +
      '<svg viewBox="0 0 ' + W + ' ' + H + '" role="img" aria-label="Monthly rainfall and temperature normals">' +
        grid + tAxis +
        // the axis runs 1 January to 31 December: the December and January points
        // that close the cycle sit just outside it, so their joining segments show
        // cut at the frame, which is how the turn between them should read
        '<defs><clipPath id="yr"><rect x="' + (LM + slot * 0.5).toFixed(1) +
          '" y="0" width="' + (slot * 12).toFixed(1) + '" height="' + H + '"/></clipPath></defs>' +
        '<g clip-path="url(#yr)">' +
          '<path d="' + band + '" fill="#c25a12" fill-opacity=".15" stroke="none"/>' +
          '<path d="' + line + '" fill="none" stroke="#c25a12" stroke-width="2" stroke-linejoin="round"/>' +
          '<path d="' + lineLo + '" fill="none" stroke="#e0a06b" stroke-width="2" stroke-linejoin="round"/>' +
          todayMark +
          bars +
        '</g>' +
        labels +
      '</svg></div>';
  }

  var seasonCard = seasonBlock ? '<div class="seasoncard">' + seasonBlock + '</div>' : '';

  var res = '';
  if (c.reservoirs){
    var rv = c.reservoirs;
    var damRows = rv.dams.map(function(x){
      var state = (x.inflow != null && x.outflow != null)
        ? (x.outflow > x.inflow * 1.1 ? 'drawing down' : (x.inflow > x.outflow * 1.1 ? 'filling' : 'steady'))
        : '';
      var arrowPath = '<path d="M5 1.2v8.6M1.7 6.6L5 9.9l3.3-3.3" fill="none" stroke="currentColor" ' +
        'stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round"/>';
      var arrow = state === 'drawing down'
        ? '<svg class="res__arw" viewBox="0 0 10 12" aria-hidden="true">' + arrowPath + '</svg>'
        : (state === 'filling'
            ? '<svg class="res__arw" viewBox="0 0 10 12" aria-hidden="true" style="transform:rotate(180deg)">' + arrowPath + '</svg>'
            : '');
      var lvl = (x.level_ft != null) ? x.level_ft.toFixed(2) + ' of ' + x.full_ft.toFixed(2) + ' ft' : '';
      var flow = (x.inflow != null)
        ? x.inflow.toLocaleString() + ' cusecs in, ' + x.outflow.toLocaleString() + ' out'
        : '';
      return '<div class="res__row">' +
               '<div class="res__col"><span class="res__n">' + esc(x.name) + '</span>' +
                 '<span class="res__l2">' + flow + '</span></div>' +
               '<div class="res__col res__col--r"><span class="res__p res__p--state">' + state +
                 (arrow ? '<span class="res__arw">' + arrow + '</span>' : '') + '</span>' +
                 '<span class="res__lv">' + lvl + '</span></div></div>';
    }).join('');
    res = '<div class="res"><div class="res__head">' +
      '<span class="res__name">' + esc(rv.basin) + ' Reservoirs' +
        '<span class="res__unit-in">(TMC)</span></span>' +
      '<span class="res__big">' + (+rv.live_tmc).toFixed(2) + '</span>' +
      '<span class="res__sub">of ' + (+rv.capacity_tmc).toFixed(2) + ' TMC that can be drawn</span></div>' +
      '<div class="res__body">' + damRows +
      '<p class="res__src">Basin total: ' + esc(rv.source_basin) + ', ' + esc(rv.as_of) +
        '. Levels and flows: ' + esc(rv.source_dams) +
        (rv.dams_as_of && rv.dams_as_of !== rv.as_of ? ', ' + esc(rv.dams_as_of) : ', same date') + '. ' +
        esc(rv.note || '') + '</p></div></div>';
  }


  var forecastCard = '';
  if (c.forecast && c.forecast.days){
    var drop = '<svg viewBox="0 0 16 16" aria-hidden="true"><path d="M8 1.4c0 0-4.6 5.4-4.6 8.3a4.6 4.6 0 0 0 9.2 0C12.6 6.8 8 1.4 8 1.4z" fill="#7fa8c9"/></svg>';
    var therm = '<svg viewBox="0 0 16 16" aria-hidden="true"><path d="M8 1.6a2.1 2.1 0 0 1 2.1 2.1v5.6a3.4 3.4 0 1 1-4.2 0V3.7A2.1 2.1 0 0 1 8 1.6z" fill="none" stroke="#c25a12" stroke-width="1.3"/><circle cx="8" cy="11.6" r="1.5" fill="#c25a12"/></svg>';
    forecastCard = '<div class="fc-card"><div class="fc-card__head"><p class="cardtitle">Forecast</p>' +
        '<span class="cardtitle__q">(' + esc(c.forecast.source) + ')</span></div>' +
      '<div class="fc-card__b"><div class="fc-grid">' +
        '<span></span>' + c.forecast.days.map(function(x){ return '<span class="fcd__n">' + esc(x.d) + '</span>'; }).join('') +
        '<span class="fcd__n">Units</span>' +
        '<span class="fc-rule"></span>' +
        '<span class="fc-lab">' + therm + '</span>' +
          c.forecast.days.map(function(x){ return '<span class="fc-v">' + x.tmax.toFixed(0) + '<span class="fc-lo">/' + x.tmin.toFixed(0) + '</span></span>'; }).join('') +
          '<span class="fc-unit">&deg;C</span>' +
        '<span class="fc-lab">' + drop + '</span>' +
          c.forecast.days.map(function(x){ return '<span class="fc-v">' + x.rain.toFixed(1) + '</span>'; }).join('') +
          '<span class="fc-unit">mm</span>' +
      '</div></div></div>';
  }

  var statusBar = '';
  if (c.status && c.status.triggers){
    var onList = c.status.triggers.filter(function(t){ return t.state === 'on'; });
    var lead = '<span class="statusbar__t">' +
      (onList.length ? 'Action needed:' : 'No action needed:') + '</span>';
    statusBar = '<div class="statusbar"><span class="statusbar__group">' + lead +
      onList.map(function(t){
        var h = (c.hazards || []).filter(function(x){ return x.id === t.id; })[0] || {};
        return '<span class="st st--on" title="' + esc(t.evidence || '') + '"' +
               (h.pillColour ? ' style="--c:' + esc(h.pillColour) + '"' : '') + '>' +
               '<span class="st__dot"></span>' + esc(h.pill || h.hazard || t.id) + '</span>';
      }).join('') + '</span>' +
      '<span class="statusbar__when">Checked ' + esc(c.status.as_of) + '</span>' +
      '</div>';
  }

  return statusBar + '<div class="firstrow">' + climate +
    '<div class="rightcol">' + forecastCard + airCard + '</div>' +
    seasonCard + res + '</div>' +
    '<div class="rulesband">' +
      '<h2>Triggers and responses</h2>' +
      rules +
    '</div>' +
    planBlock;
}

function chooser(){
  return '<h2>Cities with a register</h2><div class="pick">' + CITIES.map(function(c, i){
    return '<a href="#' + c.slug + '" onclick="current=' + i + ';render();return false;"><b>' + esc(c.city) +
      '</b><span>' + esc(c.authority) + ' &middot; ' + c.area_km2 + ' km&sup2; &middot; ' + c.hazards.length + ' triggers</span></a>';
  }).join('') + '</div>';
}

function render(){
  document.getElementById('view').innerHTML = (CITIES.length === 1) ? cityPage(CITIES[0]) : chooser();
}
function markScroll(){
  document.querySelectorAll('.thrust').forEach(function(c){
    var pane = c.querySelector('.pane.on');
    c.classList.toggle('scrolls', !!pane && pane.scrollHeight > pane.clientHeight + 1);
  });
}
document.addEventListener('click', function(ev){
  var b = ev.target.closest('.ttab');
  if (!b) return;
  var card = b.closest('.tabgroup');
  if (!card) return;
  card.querySelectorAll('.ttab').forEach(function(x){
    var on = x === b;
    x.classList.toggle('on', on);
    x.setAttribute('aria-selected', on ? 'true' : 'false');
    var pane = document.getElementById(x.getAttribute('data-pane'));
    if (pane) pane.classList.toggle('on', on);
  });
  markScroll();
});
render();
markScroll();

// Embed mode. ?embed=1 hides the header and the outer padding so the page fills
// a frame edge to edge, and reports its height to the parent, which sizes the
// iframe from it. Nothing else changes: the same markup and the same data serve
// both the standalone page and the frame, and the header stays in the file.
(function(){
  var embed = /[?&]embed=1\b/.test(location.search);
  if (embed) document.body.classList.add('embed');
  if (window.parent === window) return;   // not framed: nothing to report to

  var last = -1;
  function report(){
    var h = Math.max(document.documentElement.scrollHeight,
                     document.body ? document.body.scrollHeight : 0);
    if (h === last) return;
    last = h;
    parent.postMessage({ source: 'resilience', type: 'height', height: h }, '*');
  }
  function soon(){ report(); setTimeout(report, 60); setTimeout(report, 250); }

  window.addEventListener('load', soon);
  window.addEventListener('resize', soon);
  if (window.ResizeObserver){
    new ResizeObserver(report).observe(document.documentElement);
  }
  // a tab switch or a redraw changes the height without a resize
  if (window.MutationObserver){
    new MutationObserver(report).observe(document.body, {
      childList: true, subtree: true, attributes: true, attributeFilter: ['class', 'style']
    });
  }
  document.addEventListener('click', function(){ setTimeout(report, 40); }, true);
  if (document.fonts && document.fonts.ready) document.fonts.ready.then(soon);
})();

// The air list may not decide the height of the row it sits in. It is given the
// room the chart card beside it leaves: the chart sets the row, the forecast
// takes its share, and the rest belongs to the station list. Re-run on resize.
(function(){
  function fit(){
    var row = document.querySelector('.firstrow');
    var chart = document.querySelector('.climate');
    var fc = document.querySelector('.fc-card');
    var air = document.querySelector('.air');
    if (!row || !chart || !fc || !air) return;
    if (getComputedStyle(row).gridTemplateColumns.split(' ').length < 2){
      air.style.removeProperty('--airmax');
      return;
    }
    var gap = parseFloat(getComputedStyle(row).rowGap) || 16;
    // Measure the chart with the air card out of the way. Left in, the card
    // stretches the chart to its own height and the room is read from a card
    // already made too tall by the very rows we are trying to fit.
    air.style.setProperty('--airmax', '0px');
    var chartH = chart.offsetHeight;
    air.style.removeProperty('--airmax');
    var room = chartH - fc.offsetHeight - gap;
    air.style.setProperty('--airmax', Math.max(160, Math.round(room)) + 'px');
  }
  window.addEventListener('load', fit);
  window.addEventListener('resize', fit);
  if (document.fonts && document.fonts.ready) document.fonts.ready.then(fit);
  setTimeout(fit, 60);
})();
</script>
</body>
</html>
"""

def main():
    files = sorted(p for p in DATA.glob('*.json') if not p.name.startswith('_'))
    if not files:
        sys.exit('no city files in data/city')
    cities = [json.loads(p.read_text(encoding='utf-8')) for p in files]
    standards = json.loads((ROOT / 'data' / 'advisories.json').read_text(encoding='utf-8'))
    for c in cities:
        c['advisories'] = standards['triggers']
    built = (datetime.datetime.now(ZoneInfo('Asia/Kolkata')) if ZoneInfo
             else datetime.datetime.utcnow()).strftime('%Y-%m-%d %H:%M IST')
    html = TEMPLATE.replace('__DATA__', json.dumps(cities, ensure_ascii=False)).replace('__BUILT__', built)
    OUT.write_text(html, encoding='utf-8')
    print('wrote %s from %d city file(s): %s' % (OUT.name, len(files), ', '.join(c['slug'] for c in cities)))

if __name__ == '__main__':
    main()
