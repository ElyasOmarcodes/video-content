"""Writes index.html + compositions/{captions,graphics}.html from the voice timings (audio/words.json)."""
import json, os, re
H = os.path.dirname(os.path.abspath(__file__)); D = 67.5
words = json.load(open(H+'/../audio/words.json')); tear = json.load(open(H+'/assets/tear.json'))
FONT = '\n'.join(f"@font-face{{font-family:'Plex';src:url('assets/fonts/IBMPlexSansArabic-{n}.ttf') format('truetype');font-weight:{w};}}" for n, w in (('Medium', 500), ('SemiBold', 600), ('Bold', 700)))+"\n@font-face{font-family:'Ruqaa';src:url('assets/fonts/ArefRuqaa-Bold.ttf') format('truetype');font-weight:700;}"
GOLD = "background:linear-gradient(180deg,#fff3c4 10%,#f8cd55 50%,#d8961a 92%);-webkit-background-clip:text;background-clip:text;color:transparent"; SOFT = "text-shadow:0 2px 5px rgba(4,6,12,.55),0 5px 30px rgba(4,6,12,.7)"
# shot: start, frames available (after post.py)
SHOTS = [('s01', 0, 158), ('s02', 5.0, 112), ('s03', 8.2, 170), ('s04', 13.6, 75), ('s05', 15.667, 75), ('s06', 17.867, 168), ('s07', 23.167, 152), ('s08', 28.0, 118), ('s09', 31.667, 105), ('s10', 34.9, 193), ('s11a', 41.067, 126), ('s11b', 45.0, 102), ('s12', 48.167, 75), ('s13', 50.4, 90), ('s14', 53.067, 286), ('s15', 62.2, 170)]
# ---------------------------------------------------------------- captions
KEY = {'L1': 'اووه سوه خبره', 'L2': 'الحمرا وروستۍ', 'L3': 'زر دوه سوه اته دېرشم ابن الاحمر غرناطې', 'L4': 'اوبه', 'L5': 'سیند وخېژاوه!', 'L6': 'شپږ کیلومتره باغ', 'L7': 'برجونه', 'L8': 'زمریانو یو سل او څلېرویشت', 'L9': 'دولس اوبه', 'L10': 'اسمان', 'L11': 'پنځو زرو ستوري.', 'L12': 'څوارلس سوه دوه نویم ابو عبدالله، کیلي', 'L13': 'لمر', 'L14': 'پاچاهان لښکرې', 'L15': 'خبره', 'L17': 'الله غالب', 'L18': 'تاسو'}
phr = []                                                                     # phrases (punctuation / pauses), long ones split evenly
for i, w in enumerate(words):
    if w['id'] in ('L16', 'L19'): continue                                   # the wall itself / the closing card carry these lines
    p = words[i-1] if i else None
    if not phr or p['id'] != w['id'] or p['w'][-1] in '،.:!؟' or w['s']-p['e'] > .45: phr.append([])
    phr[-1].append(w)
groups = []
def split(g):
    n = sum(len(x['w'])+1 for x in g)
    if n <= 31: return [g]
    best = min(range(1, len(g)), key=lambda k: abs(sum(len(x['w'])+1 for x in g[:k])-n/2)+(9 if g[k-1]['w'] in ('د', 'په', 'او', 'یو', 'دې', 'له', 'پر', 'لا') else 0)+(9 if g[k]['w'] in ('ته', 'کې', 'یې') else 0))
    return split(g[:best])+split(g[best:])
for g in phr: groups += split(g)
fixed = groups
groups = fixed; cap = []; js = []
for k, g in enumerate(groups):
    s = max(.12, g[0]['s']-.1); nxt = groups[k+1][0]['s']-.1 if k+1 < len(groups) else 63.6; e = min(g[-1]['e']+.55, nxt)
    if 56.3 < e < 58.9: e = min(e, 56.6)
    low = ' low' if 53.0 < s < 62.1 else ''; ks = KEY.get(g[0]['id'], '').split()
    sp = ' '.join(f'<span class="w{" k" if w["w"] in ks else ""}" id="c{k}-{j}">{w["w"]}</span>' for j, w in enumerate(g))
    cap.append(f'<div class="cg{low}" id="cg{k}"><p>{sp}</p></div>'); js.append([k, round(s, 3), round(e, 3), [round(max(s, w['s']-.05), 3) for w in g]])
CAP = f"""<template>
<style>
{FONT}
#root{{position:absolute;inset:0;overflow:hidden}}
#root .cg{{position:absolute;left:90px;right:90px;top:292px;height:270px;display:flex;align-items:center;justify-content:center;direction:rtl;visibility:hidden}}
#root .cg.low{{top:985px}}
#root .cg p{{position:relative;margin:0;font-family:'Plex';font-weight:700;font-size:94px;line-height:1.42;text-align:center;color:#fff;text-wrap:balance}}
#root .w{{display:inline-block;margin:0 .06em;opacity:.3;{SOFT}}}
#root .w.k{{{GOLD};text-shadow:none;filter:drop-shadow(0 3px 9px rgba(4,6,12,.65))}}
</style>
<div id="root" data-composition-id="captions" data-width="1080" data-height="1920" data-start="0" data-duration="{D}">
{chr(10).join(cap)}
</div>
<script>
(function(){{
 const G={json.dumps(js)}; const tl=gsap.timeline({{paused:true}});
 G.forEach(function(g){{ const c='#cg'+g[0]; tl.set(c,{{visibility:'visible'}},g[1]); tl.fromTo(c+' p',{{opacity:0,y:16,filter:'blur(8px)'}},{{opacity:1,y:0,filter:'blur(0px)',duration:.22,ease:'power3.out'}},g[1]);
  g[3].forEach(function(t,j){{ tl.fromTo('#c'+g[0]+'-'+j,{{opacity:.3}},{{opacity:1,duration:.15,ease:'power2.out'}},t); }});
  tl.fromTo(c,{{opacity:1}},{{opacity:0,duration:.1,ease:'power2.in',immediateRender:false}},Math.max(g[1]+.1,g[2]-.1)); tl.set(c,{{opacity:0,visibility:'hidden'}},g[2]); }});
 tl.to({{}},{{duration:.01}},{D}-.01); window.__timelines=window.__timelines||{{}}; window.__timelines['captions']=tl;
}})();
</script>
</template>"""
open(H+'/compositions/captions.html', 'w').write(CAP)
# ---------------------------------------------------------------- numbers, title, stamp, closing card
def clip(i, s, e, inner, cls=''): return f'<section class="clip g {cls}" id="{i}" data-start="{s}" data-duration="{round(e-s, 3)}" data-track-index="1">{inner}</section>'
num = lambda i, t, unit, sub='': f'<div class="in" id="{i}-in"><div class="n" id="{i}-n">{t}</div><div class="u">{unit}</div>{f"<div class=sub>{sub}</div>" if sub else ""}</div>'
GR = [clip('g-700', 0, 4.75, num('g-700', '۷۰۰', 'کاله', ''), 'lowr'),
      clip('g-title', 5.3, 8.15, '<div class="in" id="g-title-in"><div class="ttl" id="g-title-n">الحمرا</div><div class="u">غرناطه، اندلس</div></div>', 'lowr'),
      clip('g-1238', 8.6, 13.4, num('g-1238', '۱۲۳۸', 'میلادي کال'), 'side'),
      clip('g-km', 18.15, 23.05, num('g-km', '۰', 'کیلومتره ویاله'), 'lowr'),
      clip('g-250', 24.0, 27.75, num('g-250', '۲۵۰', 'کاله', 'د نصري کورنۍ واکمني'), 'lowr'),
      clip('g-124', 29.6, 31.6, num('g-124', '۰', 'ستنې'), 'lowr'),
      clip('g-12', 32.0, 34.75, num('g-12', '۱۲', 'زمریان'), 'mid'),
      clip('g-hall', 35.2, 36.75, '<div class="in" id="g-hall-in"><div class="u big">د دوو خویندو تالار</div></div>', 'lowr'),
      clip('g-5000', 36.95, 40.75, num('g-5000', '۰', 'کوچنۍ ټوټې'), 'lowr'),
      clip('g-1492', 41.4, 44.95, '<div class="stamp" id="g-1492-in"><svg viewBox="0 0 760 330" width="760" height="330" aria-hidden="true"><defs><filter id="rough" x="-5%" y="-5%" width="110%" height="110%"><feTurbulence type="fractalNoise" baseFrequency="0.035" numOctaves="3" seed="7" result="n"/><feDisplacementMap in="SourceGraphic" in2="n" scale="9"/></filter></defs><g filter="url(#rough)" fill="none" stroke="#d3140f"><rect x="16" y="16" width="728" height="298" rx="16" stroke-width="17"/><rect x="42" y="42" width="676" height="246" rx="8" stroke-width="5"/></g></svg><div class="sn">۱۴۹۲</div></div><div class="u day" id="g-day">د جنورۍ ۲مه</div>', 'sky'),
      clip('g-end', 63.55, D, '<div class="in" id="g-end-in"><p class="q"><span class="qw k" id="q0">الحمرا</span> <span class="qw" id="q1">څه</span> <span class="qw" id="q2">معنا</span> <span class="qw" id="q3">لري؟</span></p><div class="pill" id="g-pill">ځواب مو په کمېنټ کې ولیکئ</div></div>', 'end')]
GFX = f"""<template>
<style>
{FONT}
#root{{position:absolute;inset:0;overflow:hidden;direction:rtl;font-family:'Plex';font-weight:700;color:#fff}}
#root .g{{position:absolute;left:100px;right:100px;text-align:center}}
#root .lowr{{top:1050px;height:430px}} #root .mid{{top:628px;height:330px}} #root .sky{{top:628px;height:470px}} #root .side{{top:985px;height:400px;left:370px;right:80px}} #root .end{{top:440px;height:860px}}
#root .n{{font-size:262px;font-weight:700;line-height:1.1;{GOLD};filter:drop-shadow(0 4px 5px rgba(4,6,12,.45)) drop-shadow(0 12px 34px rgba(4,6,12,.6));font-variant-numeric:tabular-nums}}
#root .side .n{{font-size:226px}} #root .mid .n{{font-size:216px}}
#root .u{{display:flex;align-items:center;justify-content:center;gap:24px;font-size:64px;font-weight:600;line-height:1.4;color:#fff;{SOFT}}} #root .u::before,#root .u::after{{content:'';width:92px;height:4px;border-radius:2px;background:linear-gradient(90deg,#f8cd55,rgba(248,205,85,0))}} #root .u::before{{background:linear-gradient(270deg,#f8cd55,rgba(248,205,85,0))}} #root .u::before,#root .u::after{{transform:scaleX(-1)}}
#root .u.big{{font-size:86px;font-weight:700;white-space:nowrap}} #root .u.big::before,#root .u.big::after{{display:none}}
#root .sub{{font-size:52px;font-weight:500;line-height:1.6;color:#f3ead2;{SOFT}}}
#root .ttl{{font-family:'Ruqaa';font-weight:700;font-size:290px;line-height:1.12;padding-bottom:12px;{GOLD};filter:drop-shadow(0 4px 5px rgba(4,6,12,.5)) drop-shadow(0 12px 38px rgba(4,6,12,.7))}}
#root .stamp{{position:absolute;left:60px;top:0;width:760px;height:330px}} #root .stamp svg{{position:absolute;inset:0}} #root .stamp .sn{{position:absolute;inset:0;font-size:262px;font-weight:700;line-height:326px;color:#d3140f;text-align:center;filter:url(#rough)}}
#root .day{{position:absolute;left:0;right:0;top:352px}}
#root .q{{margin:0;font-size:156px;font-weight:700;line-height:1.36;color:#fff;white-space:nowrap}} #root .qw{{display:inline-block;margin:0 .05em;{SOFT}}} #root .qw.k{{display:block;font-family:'Ruqaa';font-weight:700;font-size:330px;line-height:1.12;{GOLD};text-shadow:none;filter:drop-shadow(0 4px 5px rgba(4,6,12,.5)) drop-shadow(0 12px 38px rgba(4,6,12,.7))}}
#root .pill{{display:inline-block;margin-top:52px;padding:16px 48px 22px;border-radius:70px;background:#fff;color:#17120a;font-size:54px;font-weight:700;line-height:1.4;box-shadow:0 14px 44px rgba(4,6,12,.5);white-space:nowrap}}
</style>
<div id="root" data-composition-id="graphics" data-width="1080" data-height="1920" data-start="0" data-duration="{D}">
{chr(10).join(GR)}
</div>
<script>
(function(){{
 const tl=gsap.timeline({{paused:true}}); const fa=function(s){{return String(s).replace(/[0-9]/g,function(d){{return '۰۱۲۳۴۵۶۷۸۹'[+d];}}).replace('.','٫');}};
 const land=function(id,t,from){{ tl.fromTo('#'+id+'-in',{{opacity:0}},{{opacity:1,duration:.12,ease:'none'}},t); tl.fromTo('#'+id+'-in',{{scale:from||1.45,filter:'blur(12px)'}},{{scale:1,filter:'blur(0px)',duration:.42,ease:'expo.out'}},t); }};
 const out=function(id,t){{ tl.fromTo('#'+id+'-in',{{opacity:1}},{{opacity:0,duration:.18,ease:'power2.in',immediateRender:false}},t-.18); }};
 const count=function(id,a,b,t,d,fmt,ease){{ const o={{v:a}}, el=document.getElementById(id+'-n'); tl.fromTo(o,{{v:a}},{{v:b,duration:d,ease:ease||'power2.out',onUpdate:function(){{ el.textContent=fmt(o.v); }}}},t); }};
 const pop=function(sel,t){{ tl.fromTo(sel,{{scale:1}},{{scale:1.1,duration:.09,ease:'power2.out',immediateRender:false}},t); tl.fromTo(sel,{{scale:1.1}},{{scale:1,duration:.3,ease:'power3.out',immediateRender:false}},t+.09); }};
 const R=function(v){{return fa(Math.round(v));}};
 // 0 s is already a finished picture: the number sits there and only settles
 tl.fromTo('#g-700-in',{{scale:1.16}},{{scale:1,duration:.7,ease:'expo.out'}},0); out('g-700',4.7);
 tl.fromTo('#g-title-in',{{opacity:0}},{{opacity:1,duration:.2,ease:'none'}},5.33); tl.fromTo('#g-title-n',{{clipPath:'inset(-10% -5% -10% 100%)'}},{{clipPath:'inset(-10% -5% -10% -5%)',duration:.6,ease:'power2.inOut'}},5.33);
 land('g-1238',8.62,1.1); count('g-1238',2026,1238,8.62,1.25,R,'power3.inOut'); pop('#g-1238-n',9.86); out('g-1238',13.35);
 land('g-km',18.18,1.1); count('g-km',0,6,18.3,4.0,function(v){{return v>5.96?'۶':fa(v.toFixed(1)).replace('٫','.');}},'power1.inOut'); pop('#g-km-n',22.3); out('g-km',23.05);
 land('g-250',24.02); out('g-250',27.72);
 land('g-124',29.62,1.1); count('g-124',0,124,29.62,1.2,R,'power2.inOut'); pop('#g-124-n',30.82);
 land('g-12',32.04); out('g-12',34.72);
 tl.fromTo('#g-hall-in',{{opacity:0,filter:'blur(10px)'}},{{opacity:1,filter:'blur(0px)',duration:.3,ease:'power2.out'}},35.22); out('g-hall',36.74);
 land('g-5000',36.97,1.1); count('g-5000',0,5000,36.97,.9,function(v){{const n=Math.round(v/10)*10; return n>=5000?'+'+fa(5000):fa(n);}},'power2.inOut'); pop('#g-5000-n',37.87); out('g-5000',40.74);
 tl.fromTo('#g-1492-in',{{opacity:0}},{{opacity:1,duration:.05,ease:'none'}},41.42); tl.fromTo('#g-1492-in',{{scale:2.7,rotation:-15}},{{scale:1,rotation:-6,duration:.15,ease:'power3.in'}},41.42);
 tl.fromTo('#g-day',{{opacity:0,y:26}},{{opacity:1,y:0,duration:.3,ease:'power3.out'}},43.62);
 [63.65,64.2,64.38,64.7].forEach(function(t,i){{ tl.fromTo('#q'+i,{{opacity:0,scale:i?.8:1.5}},{{opacity:1,scale:1,duration:i?.2:.4,ease:i?'power3.out':'expo.out'}},t); }});
 tl.fromTo('#g-pill',{{opacity:0}},{{opacity:1,duration:.12,ease:'none'}},65.05); tl.fromTo('#g-pill',{{scale:.6}},{{scale:1,duration:.5,ease:'back.out(1.6)'}},65.05);
 tl.to({{}},{{duration:.01}},{D}-.01); window.__timelines=window.__timelines||{{}}; window.__timelines['graphics']=tl;
}})();
</script>
</template>"""
open(H+'/compositions/graphics.html', 'w').write(GFX)
# ---------------------------------------------------------------- root
SHADE = {'s10': '<div class="fx clip" @T style="background:linear-gradient(180deg,rgba(9,6,4,.7) 0%,rgba(9,6,4,.62) 27%,rgba(9,6,4,0) 43%)"></div>', 's14': '<div class="fx clip" @T style="background:linear-gradient(180deg,rgba(9,6,4,0) 42%,rgba(9,6,4,.66) 53%,rgba(9,6,4,.66) 64%,rgba(9,6,4,0) 75%)"></div>', 's09': '<div class="fx clip" @T style="background:linear-gradient(180deg,rgba(9,6,4,.42) 0%,rgba(9,6,4,.42) 40%,rgba(9,6,4,0) 54%)"></div>'}   # calm the busy ornament behind the captions
def shot(i, n, s, c):
    d = round(min(c/30, D-s), 3); sh = SHADE.get(n, '').replace('@T', f'id="shade-{n}" data-start="{s}" data-duration="{d}" data-track-index="5"')
    return f'  <div class="shot" id="w-{n}" style="z-index:{10+i}"><video class="clip" id="v-{n}" src="assets/shots/{n}.mp4" data-start="{s}" data-duration="{d}" data-track-index="{i%2}" muted playsinline></video>{sh}</div>'
vids = '\n'.join(shot(i, *x) for i, x in enumerate(SHOTS))
IDX = f"""<!doctype html>
<html lang="ps">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=1080, height=1920" />
<title>الحمرا</title>
<script src="assets/gsap.min.js"></script>
<style>
{FONT}
*{{margin:0;padding:0;box-sizing:border-box}}
html,body{{width:1080px;height:1920px;overflow:hidden;background:#000}}
#root{{position:relative;width:1080px;height:1920px;overflow:hidden;background:#000}}
.shot{{position:absolute;inset:0;overflow:hidden}} .shot video{{position:absolute;inset:0;width:100%;height:100%;object-fit:cover}}
.fx{{position:absolute;inset:0;pointer-events:none}} #black,#flash,#sun{{opacity:0}} #black{{background:#000;z-index:40}} #flash{{background:radial-gradient(circle at 50% 45%,#fff 0%,#c9f3ff 45%,#6fd3ee 100%);z-index:41;mix-blend-mode:screen}} #sun{{background:radial-gradient(circle at 50% 52%,#ffe1a0 0%,#ff9a3d 40%,#a12a08 100%);z-index:41;mix-blend-mode:screen}}
#grad{{z-index:42;background:linear-gradient(180deg,rgba(6,8,14,.38) 0%,rgba(6,8,14,.26) 26%,rgba(6,8,14,0) 40%,rgba(6,8,14,0) 52%,rgba(6,8,14,.26) 68%,rgba(6,8,14,.42) 100%)}}
.tear{{position:absolute;top:-140px;left:-120px;width:300px;height:2200px;z-index:39}}
#gfx,#caps{{z-index:50}} #caps{{z-index:51}}
</style>
</head>
<body>
<div id="root" data-composition-id="main" data-start="0" data-duration="{D}" data-width="1080" data-height="1920">
{vids}
  <img class="tear" id="tearA" src="assets/tear.png" alt="" /><img class="tear" id="tearB" src="assets/tear.png" alt="" />
  <div class="fx" id="black"></div><div class="fx" id="flash"></div><div class="fx" id="sun"></div><div class="fx" id="grad"></div>
  <div id="gfx" data-composition-id="graphics" data-composition-src="compositions/graphics.html" data-start="0" data-duration="{D}" data-track-index="2" data-track-kind="graphics" data-width="1080" data-height="1920"></div>
  <div id="caps" data-composition-id="captions" data-composition-src="compositions/captions.html" data-start="0" data-duration="{D}" data-track-index="3" data-track-kind="captions" data-width="1080" data-height="1920"></div>
  <audio id="mix" src="assets/audio/mix.wav" data-start="0" data-duration="{D}" data-track-index="4" data-volume="1"></audio>
</div>
<script>
const tl=gsap.timeline({{paused:true}}); const W='#w-';
const E={json.dumps(tear)};
// helpers: every move is a tween on the shot's wrapper
const inZoom=function(s,t,from,blur,d){{ tl.fromTo(W+s,{{scale:from,filter:'blur('+blur+'px)'}},{{scale:1,filter:'blur(0px)',duration:d||.55,ease:'expo.out'}},t); }};
const outZoom=function(s,t,to,blur,d){{ tl.fromTo(W+s,{{scale:1,filter:'blur(0px)'}},{{scale:to,filter:'blur('+blur+'px)',duration:d,ease:'power3.in',immediateRender:false}},t-d); }};
const fadeIn=function(s,t,d){{ tl.fromTo(W+s,{{opacity:0}},{{opacity:1,duration:d,ease:'power1.inOut'}},t); }};
tl.set('#black,#flash,#sun',{{opacity:0}},0);
const blink=function(id,t,peak,a,b){{ tl.fromTo(id,{{opacity:0}},{{opacity:peak,duration:a,ease:'power2.in',immediateRender:false}},t-a); tl.fromTo(id,{{opacity:peak}},{{opacity:0,duration:b,ease:'power2.out',immediateRender:false}},t); }};
// torn paper: the new picture is uncovered from the right behind a ragged white edge
const tearOpen=function(s,img,t,d){{ const o={{x:1300}}, el=document.querySelector(W+s); const draw=function(){{ el.style.clipPath='polygon('+E.map(function(p){{return (o.x+p[0]-0)+'px '+(p[1]-140)+'px';}}).join(',')+',2700px 2100px,2700px -160px)'; }};
  draw(); tl.fromTo(o,{{x:1300}},{{x:-420,duration:d,ease:'power2.inOut',onUpdate:draw}},t); tl.fromTo(img,{{x:1300+120,scaleX:-1}},{{x:-420+120,scaleX:-1,duration:d,ease:'power2.inOut'}},t); }};
fadeIn('s02',5.0,.26);
tearOpen('s03','#tearA',8.12,.5);
inZoom('s04',13.6,1.16,14); blink('#black',13.6,.45,.1,.14);
inZoom('s05',15.667,1.22,12); blink('#flash',15.667,.85,.08,.4);
outZoom('s05',17.867,1.6,18,.24); inZoom('s06',17.867,1.3,16,.7);
outZoom('s06',23.167,1.5,16,.24); inZoom('s07',23.167,1.22,14,.7);
outZoom('s07',28.0,1.9,20,.32); inZoom('s08',28.0,1.24,16,.7);
inZoom('s09',31.667,1.14,10,.5); blink('#black',31.667,.4,.1,.12);
tl.fromTo(W+'s10',{{y:-1920,filter:'blur(24px)'}},{{y:0,filter:'blur(0px)',duration:.27,ease:'power3.out'}},34.9); tl.fromTo(W+'s09',{{y:0}},{{y:1920,duration:.27,ease:'power3.out',immediateRender:false}},34.9);
tl.fromTo('#black',{{opacity:0}},{{opacity:1,duration:.2,ease:'power2.in',immediateRender:false}},40.867); tl.fromTo('#black',{{opacity:1}},{{opacity:0,duration:.5,ease:'power2.out',immediateRender:false}},41.067);
[[-14,9],[11,-8],[-7,5],[4,-3],[0,0]].forEach(function(p,i){{ tl.to(W+'s11a',{{x:p[0],y:p[1],scale:i<4?1.03:1,duration:.05,ease:'none'}},41.57+i*.05); }});
inZoom('s11b',45.0,1.12,12); blink('#black',45.0,.6,.12,.2);
fadeIn('s12',48.167,.26); blink('#sun',48.2,.42,.16,.7);
fadeIn('s13',50.4,.26);
tl.fromTo('#black',{{opacity:0}},{{opacity:1,duration:.25,ease:'power2.in',immediateRender:false}},52.817); tl.fromTo('#black',{{opacity:1}},{{opacity:0,duration:.8,ease:'power2.out',immediateRender:false}},53.067);
tearOpen('s15','#tearB',62.1,.52);
window.__timelines=window.__timelines||{{}}; window.__timelines['main']=tl;
</script>
</body>
</html>"""
open(H+'/index.html', 'w').write(IDX)
for k, g in enumerate(groups): print(k, js[k][1], js[k][2], ' '.join(w['w'] for w in g))
