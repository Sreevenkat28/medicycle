"""Scroll-driven opening story, in seven scenes:
bottle → inside the bottle → one pill → checked by an admin → the world → the handover → your donation card.

Rendered in a self-contained iframe. Scrolling inside it drives the animation; when it ends, the page keeps
scrolling. Motion is eased with frame-rate-independent damping, heavy SVG filters are avoided, and drawing
pauses while the story is off screen. Only real numbers (cities, countries, programs) are shown."""
import json

import streamlit as st
import streamlit.components.v1 as components

from services.geo import CITIES

HEIGHT = 640

_HTML = r"""
<!DOCTYPE html><html><head><meta charset="utf-8">
<style>
  :root { --bg:#FFFFFF; --bg2:#EEF7F4; --ink:#1D1D1F; --muted:#6E6E73; --teal:#216477; --navy:#15324B;
          --mint:#36A88E; --card:#FFFFFF; --line:#F0F0F3; --dot:#D2D2D7; }
  :root.dark { --bg:#101316; --bg2:#142A2E; --ink:#F2F4F6; --muted:#B6BEC7; --teal:#5CC5DA; --navy:#9AD7E6;
               --mint:#7FE0C4; --card:#1C1C1E; --line:#2C2C2E; --dot:#3A3A3C; }
  * { box-sizing: border-box; margin: 0; padding: 0; }
  html { scrollbar-width: none; background: var(--bg); }
  html::-webkit-scrollbar { display: none; }
  body { overflow-x: hidden; font-family: -apple-system, BlinkMacSystemFont, "SF Pro Display", "Inter", "Segoe UI", Roboto, sans-serif; }
  #track { height: 760vh; position: relative; }
  #stage { position: sticky; top: 0; height: 100vh; width: 100%; overflow: hidden;
    background: radial-gradient(1200px 640px at 70% 40%, var(--bg2) 0%, var(--bg) 62%); }
  svg { position: absolute; right: 0; top: 0; width: 62%; height: 100%; }
  svg g { will-change: transform, opacity; }
  .copy { position: absolute; left: 6%; top: 50%; width: 40%; transform: translateY(-50%); }
  .scene { position: absolute; left: 0; top: 0; opacity: 0; pointer-events: none; will-change: opacity, transform; }
  .eyebrow { color: var(--teal); font-weight: 700; font-size: 15px; letter-spacing: .02em; margin-bottom: 12px; }
  h1 { font-size: clamp(34px, 4.6vw, 60px); line-height: 1.04; letter-spacing: -0.03em; color: var(--ink); font-weight: 800; }
  h1 .g { background: linear-gradient(90deg, var(--navy), var(--teal) 55%, var(--mint));
    -webkit-background-clip: text; background-clip: text; color: transparent; }
  p.body { margin-top: 16px; font-size: clamp(16px, 1.5vw, 20px); line-height: 1.5; color: var(--muted); max-width: 30em; }
  .stat { display: inline-block; margin: 18px 22px 0 0; }
  .stat b { display: block; font-size: 34px; color: var(--ink); letter-spacing: -0.02em; }
  .stat span { font-size: 13px; color: var(--muted); }
  #dots { position: absolute; right: 22px; top: 50%; transform: translateY(-50%); display: flex; flex-direction: column; gap: 10px; z-index: 5; }
  #dots button { width: 9px; height: 9px; border-radius: 50%; border: none; background: var(--dot); cursor: pointer;
    transition: height .35s cubic-bezier(.2,.8,.2,1), background .35s; }
  #dots button.on { background: var(--teal); height: 26px; border-radius: 6px; }
  #hint { position: absolute; left: 50%; bottom: 18px; transform: translateX(-50%); font-size: 13px; color: var(--muted);
    display: flex; align-items: center; gap: 8px; transition: opacity .4s; }
  #hint i { width: 18px; height: 28px; border: 2px solid var(--dot); border-radius: 10px; position: relative; }
  #hint i::after { content: ""; position: absolute; left: 50%; top: 5px; width: 3px; height: 6px; margin-left: -1.5px;
    background: var(--muted); border-radius: 2px; animation: wheel 1.6s infinite; }
  @keyframes wheel { 0% { opacity: 0; transform: translateY(0); } 30% { opacity: 1; } 100% { opacity: 0; transform: translateY(9px); } }
  #bar { position: absolute; left: 0; top: 0; height: 3px; background: linear-gradient(90deg, var(--teal), var(--mint)); width: 0; z-index: 6; }
  .card { position: absolute; left: 73%; top: 50%; width: min(360px, 32vw); transform: translate(-50%, -50%);
    background: var(--card); border-radius: 26px; box-shadow: 0 30px 80px rgba(21,50,75,.22); overflow: hidden;
    opacity: 0; pointer-events: none; will-change: opacity, transform; }
  .card .top { background: linear-gradient(135deg, #15324B, #216477); color: #fff; padding: 18px 22px; }
  .card .top small { opacity: .75; font-size: 11px; letter-spacing: .14em; font-weight: 700; }
  .card .top div { font-size: 20px; font-weight: 700; margin-top: 4px; }
  .card .rows { padding: 16px 22px 20px; }
  .card .row { display: flex; justify-content: space-between; align-items: center; padding: 10px 0;
    border-bottom: 1px solid var(--line); font-size: 14px; color: var(--muted); }
  .card .row:last-child { border: none; }
  .card .ln { height: 9px; border-radius: 5px; background: var(--line); width: 44%; }
  .card .ok { color: #2BA57F; font-weight: 700; font-size: 13px; }
  @media (max-width: 720px) {
    svg { width: 100%; height: 58%; top: 0; }
    .copy { left: 6%; right: 6%; width: auto; top: auto; bottom: 7%; transform: none; height: 40%; }
    .scene { top: auto; bottom: 0; }
    .card { left: 50%; top: 30%; width: 78vw; }
    #dots { right: 10px; } #hint { bottom: auto; top: 14px; }
    h1 { font-size: 30px; } p.body { font-size: 15px; margin-top: 8px; } .stat b { font-size: 24px; }
  }
</style></head>
<body>
<div id="track"><div id="stage">
  <div id="bar"></div>
  <svg id="svg" viewBox="0 0 800 600" preserveAspectRatio="xMidYMid meet">
    <defs>
      <linearGradient id="amber" x1="0" x2="1"><stop offset="0" stop-color="#F2B254"/><stop offset=".55" stop-color="#E08A2C"/><stop offset="1" stop-color="#B9661B"/></linearGradient>
      <linearGradient id="capg" x1="0" x2="1"><stop offset="0" stop-color="#FFFFFF"/><stop offset="1" stop-color="#E4E6EA"/></linearGradient>
      <linearGradient id="pillA" x1="0" x2="0" y1="0" y2="1"><stop offset="0" stop-color="#2D8A9F"/><stop offset="1" stop-color="#1B5466"/></linearGradient>
      <linearGradient id="pillB" x1="0" x2="0" y1="0" y2="1"><stop offset="0" stop-color="#FFFFFF"/><stop offset="1" stop-color="#E3E6EA"/></linearGradient>
      <radialGradient id="globeg" cx=".38" cy=".32" r=".8"><stop offset="0" stop-color="#2E7F93"/><stop offset=".7" stop-color="#15324B"/><stop offset="1" stop-color="#0E2234"/></radialGradient>
      <radialGradient id="glow"><stop offset="0" stop-color="#7FE0C4" stop-opacity=".5"/><stop offset="1" stop-color="#7FE0C4" stop-opacity="0"/></radialGradient>
      <radialGradient id="shadow"><stop offset="0" stop-color="#15324B" stop-opacity=".22"/><stop offset="1" stop-color="#15324B" stop-opacity="0"/></radialGradient>
    </defs>

    <ellipse id="bshadow" cx="400" cy="470" rx="110" ry="18" fill="url(#shadow)"/>
    <g id="bottleBack">
      <rect x="318" y="226" width="164" height="232" rx="30" fill="url(#amber)" opacity=".92"/>
      <rect x="336" y="212" width="128" height="26" rx="8" fill="#C9741F"/>
    </g>
    <g id="pills"></g>
    <g id="bottleFront">
      <rect x="318" y="226" width="164" height="232" rx="30" fill="none" stroke="#fff" stroke-opacity=".35" stroke-width="2"/>
      <rect x="334" y="246" width="16" height="190" rx="8" fill="#fff" opacity=".22"/>
      <rect x="318" y="318" width="164" height="84" fill="#FFFFFF" opacity=".96"/>
      <text x="400" y="352" text-anchor="middle" font-size="22" font-weight="800" fill="#15324B" font-family="-apple-system, Inter, sans-serif">MediCycle</text>
      <rect x="352" y="366" width="96" height="7" rx="3.5" fill="#D9DDE2"/>
      <rect x="366" y="380" width="68" height="7" rx="3.5" fill="#E6E9ED"/>
    </g>
    <g id="cap">
      <rect x="326" y="168" width="148" height="52" rx="12" fill="url(#capg)" stroke="#D5D9DE"/>
      <g stroke="#CDD1D6" stroke-width="3">
        <line x1="346" y1="178" x2="346" y2="210"/><line x1="366" y1="178" x2="366" y2="210"/><line x1="386" y1="178" x2="386" y2="210"/>
        <line x1="406" y1="178" x2="406" y2="210"/><line x1="426" y1="178" x2="426" y2="210"/><line x1="446" y1="178" x2="446" y2="210"/>
      </g>
    </g>
    <g id="hero">
      <g id="heroL"><path d="M0,-12 H-18 A12,12 0 0 0 -18,12 H0 Z" fill="url(#pillA)"/></g>
      <g id="heroR"><path d="M0,-12 H18 A12,12 0 0 1 18,12 H0 Z" fill="url(#pillB)" stroke="#D5D9DE" stroke-width=".8"/></g>
    </g>

    <g id="verify" opacity="0">
      <rect x="-140" y="-108" width="280" height="216" rx="24" fill="#FFFFFF" stroke="#D5D9DE" stroke-width="1.5"/>
      <rect x="-104" y="-74" width="208" height="104" rx="14" fill="#EEF2F5"/>
      <g id="blister"></g>
      <text x="0" y="66" text-anchor="middle" font-size="17" font-weight="700" fill="#15324B" font-family="-apple-system, Inter, sans-serif">EXP 08 · LOT ✓</text>
      <rect id="scan" x="-130" y="-98" width="260" height="4" rx="2" fill="#36A88E" opacity=".85"/>
      <g transform="translate(118 -96)">
        <circle r="36" fill="#216477"/>
        <path id="check" d="M-15,1 L-4,12 L17,-12" fill="none" stroke="#fff" stroke-width="7" stroke-linecap="round" stroke-linejoin="round"/>
      </g>
    </g>

    <g id="particles"></g>
    <g id="globe" opacity="0">
      <circle cx="400" cy="300" r="250" fill="url(#glow)"/>
      <circle cx="400" cy="300" r="190" fill="url(#globeg)"/>
      <path id="grat" fill="none" stroke="#9FD6E2" stroke-opacity=".22" stroke-width="1"/>
      <g id="arcs"></g>
      <g id="cities"></g>
    </g>

    <g id="handover" opacity="0">
      <path id="road" d="M190,392 C300,250 450,470 560,318" fill="none" stroke="#9FB8C4" stroke-width="4" stroke-dasharray="2 12" stroke-linecap="round"/>
      <g transform="translate(160 392)">
        <path d="M-46,10 L0,-30 L46,10 Z" fill="#E08A2C"/>
        <rect x="-36" y="8" width="72" height="56" rx="6" fill="#F7F8FA" stroke="#D5D9DE"/>
        <rect x="-10" y="30" width="20" height="34" rx="3" fill="#C9741F"/>
      </g>
      <g transform="translate(610 300)">
        <rect x="-62" y="-30" width="124" height="96" rx="10" fill="#F7F8FA" stroke="#D5D9DE"/>
        <rect x="-62" y="-46" width="124" height="22" rx="8" fill="#216477"/>
        <path d="M-7,-2 h14 v14 h14 v14 h-14 v14 h-14 v-14 h-14 v-14 h14 Z" fill="#36A88E" transform="translate(0 6)"/>
        <rect x="-14" y="40" width="28" height="26" rx="3" fill="#D9DDE2"/>
      </g>
      <g id="box">
        <rect x="-22" y="-18" width="44" height="36" rx="6" fill="#E9B872" stroke="#C9741F" stroke-width="1.5"/>
        <rect x="-4" y="-18" width="8" height="36" fill="#C9741F" opacity=".6"/>
      </g>
      <g id="heart" transform="translate(610 210)" opacity="0">
        <path d="M0,14 C-26,-6 -18,-30 0,-18 C18,-30 26,-6 0,14 Z" fill="#E0566B"/>
      </g>
    </g>
  </svg>
  <div class="copy">
    <div class="scene"><div class="eyebrow">Meet MediCycle</div>
      <h1>It starts in a <span class="g">cabinet.</span></h1>
      <p class="body">Almost every home has medicine it no longer needs: sealed boxes, spare strips, bottles bought just in case.</p></div>
    <div class="scene"><div class="eyebrow">Look closer</div>
      <h1>Inside, it's <span class="g">still good.</span></h1>
      <p class="body">A lot of it is unopened and in date. Thrown away, it's waste. Passed on the right way, it can still help someone.</p></div>
    <div class="scene"><div class="eyebrow">Why we exist</div>
      <h1>One pill.<br><span class="g">One person.</span></h1>
      <p class="body">MediCycle is built for that one pill: so good medicine reaches people, not landfill. Always free — nothing is ever sold.</p></div>
    <div class="scene"><div class="eyebrow">Safety first</div>
      <h1>Checked <span class="g">before it's shared.</span></h1>
      <p class="body">Every item comes with photos of the sealed pack. A MediCycle admin checks the details and the expiry date before it goes into stock.</p></div>
    <div class="scene"><div class="eyebrow">Around the world</div>
      <h1>Find help <span class="g">near you.</span></h1>
      <p class="body">Real donation and take-back programs, sorted by where you are, plus verified organizations on MediCycle.</p>
      <div class="stat"><b>__CITIES__</b><span>cities</span></div><div class="stat"><b>__COUNTRIES__</b><span>countries</span></div><div class="stat"><b>__PROGRAMS__</b><span>real programs listed</span></div></div>
    <div class="scene"><div class="eyebrow">The handover</div>
      <h1>To people who <span class="g">need it.</span></h1>
      <p class="body">Verified organizations claim what they need and arrange the handover. Something wrong? Report it, or ask for a return.</p></div>
    <div class="scene"><div class="eyebrow">Your turn</div>
      <h1>Give it a <span class="g">second life.</span></h1>
      <p class="body">Fill out a donation card in under a minute. An admin checks it, an organization claims it.<br><b style="color:var(--teal)">__ENDING__</b></p></div>
  </div>
  <div class="card" id="card">
    <div class="top"><small>DONATION CARD</small><div>Your medicine</div></div>
    <div class="rows">
      <div class="row">Medicine<span class="ln"></span></div>
      <div class="row">Expiry &amp; batch<span class="ln" style="width:30%"></span></div>
      <div class="row">Photos<span class="ln" style="width:24%"></span></div>
      <div class="row">Admin check<span class="ok">✓ Approved</span></div>
      <div class="row">Status<span class="ok">In stock</span></div>
    </div>
  </div>
  <div id="dots"></div>
  <div id="hint"><i></i>Scroll to explore</div>
</div></div>
<script>
if (__DARK__) document.documentElement.classList.add("dark");
const CITY = __CITY_JSON__;
const N = 7, NS = "http://www.w3.org/2000/svg";
const $ = id => document.getElementById(id);
const clamp = (x, a=0, b=1) => Math.max(a, Math.min(b, x));
const seg = (q, a, b) => clamp((q - a) / (b - a));
const ease = t => t < .5 ? 4*t*t*t : 1 - Math.pow(-2*t + 2, 3) / 2;
const easeOut = t => 1 - Math.pow(1 - t, 3);
const lerp = (a, b, t) => a + (b - a) * t;
const reduce = matchMedia("(prefers-reduced-motion: reduce)").matches;
const set = (el, k, v) => { if (el._c === undefined) el._c = {}; if (el._c[k] !== v) { el._c[k] = v; el.setAttribute(k, v); } };

// pills inside the bottle: [x, y, rot, kind] (kind 0 = capsule, 1 = tablet); index 0 is the hero pill
const PILLS = [[0,0,-20,0],[-44,-58,25,0],[42,-48,-35,1],[-40,56,10,1],[46,62,40,0],[-6,-92,70,1],[6,98,-60,0],[-52,-4,85,1],[52,8,-10,0],[0,48,20,1],[-18,-40,-50,1]];
const pillEls = PILLS.map((p, i) => {
  if (!i) return null;
  const g = document.createElementNS(NS, "g");
  g.innerHTML = p[3] ? '<circle r="13" fill="#F7F8FA" stroke="#D5D9DE"/><line x1="-8" y1="0" x2="8" y2="0" stroke="#D0D4DA" stroke-width="1.6"/>'
                     : '<path d="M0,-11 H-17 A11,11 0 0 0 -17,11 H0 Z" fill="url(#pillA)"/><path d="M0,-11 H17 A11,11 0 0 1 17,11 H0 Z" fill="url(#pillB)" stroke="#D5D9DE" stroke-width=".8"/>';
  $("pills").appendChild(g); return g;
});
for (let r = 0; r < 2; r++) for (let c = 0; c < 4; c++) {
  const e = document.createElementNS(NS, "circle");
  e.setAttribute("cx", -66 + c * 44); e.setAttribute("cy", -48 + r * 48); e.setAttribute("r", 15);
  e.setAttribute("fill", "#FFFFFF"); e.setAttribute("stroke", "#C9D2DA"); $("blister").appendChild(e);
}
const check = $("check"), checkLen = check.getTotalLength();
check.style.strokeDasharray = checkLen;

const parts = [];
for (let i = 0; i < 46; i++) {
  const c = document.createElementNS(NS, "circle"), a = Math.random() * Math.PI * 2, d = 120 + Math.random() * 220;
  c.setAttribute("r", (1.5 + Math.random() * 3.5).toFixed(1)); c.setAttribute("fill", i % 3 ? "#36A88E" : "#2D8A9F");
  $("particles").appendChild(c); parts.push({ el: c, dx: Math.cos(a) * d, dy: Math.sin(a) * d });
}
const cityEls = CITY.map(() => { const c = document.createElementNS(NS, "circle"); c.setAttribute("fill", "#7FE0C4"); $("cities").appendChild(c); return c; });
const ARC_PAIRS = []; for (let i = 0; i < 16; i++) ARC_PAIRS.push([(i * 7) % CITY.length, (i * 13 + 5) % CITY.length]);
const arcEls = ARC_PAIRS.map(() => { const p = document.createElementNS(NS, "path");
  p.setAttribute("fill", "none"); p.setAttribute("stroke", "#7FE0C4"); p.setAttribute("stroke-width", "1.2");
  p.setAttribute("stroke-opacity", ".55"); $("arcs").appendChild(p); return p; });
const road = $("road"), roadLen = road.getTotalLength();

const R = 190, CX = 400, CY = 300, TILT = 18 * Math.PI / 180;
function project(lat, lon, rot) {
  const la = lat * Math.PI / 180, lo = (lon + rot) * Math.PI / 180;
  const x = Math.cos(la) * Math.sin(lo);
  const y = Math.cos(TILT) * Math.sin(la) - Math.sin(TILT) * Math.cos(la) * Math.cos(lo);
  const z = Math.sin(TILT) * Math.sin(la) + Math.cos(TILT) * Math.cos(la) * Math.cos(lo);
  return [CX + R * x, CY - R * y, z];
}
function drawGlobe(rot) {
  let d = "";
  for (let lon = -180; lon < 180; lon += 30) { let pen = false;
    for (let lat = -90; lat <= 90; lat += 6) { const [x, y, z] = project(lat, lon, rot);
      if (z > 0) { d += (pen ? "L" : "M") + x.toFixed(1) + "," + y.toFixed(1); pen = true; } else pen = false; } }
  for (let lat = -60; lat <= 60; lat += 30) { let pen = false;
    for (let lon = -180; lon <= 180; lon += 6) { const [x, y, z] = project(lat, lon, rot);
      if (z > 0) { d += (pen ? "L" : "M") + x.toFixed(1) + "," + y.toFixed(1); pen = true; } else pen = false; } }
  $("grat").setAttribute("d", d);
  const pts = CITY.map(c => project(c[0], c[1], rot));
  pts.forEach((p, i) => { const el = cityEls[i];
    el.setAttribute("cx", p[0].toFixed(1)); el.setAttribute("cy", p[1].toFixed(1));
    el.setAttribute("r", p[2] > 0 ? (2 + 2.2 * p[2]).toFixed(1) : 0); el.setAttribute("opacity", clamp(p[2] * 1.6).toFixed(2)); });
  ARC_PAIRS.forEach(([a, b], i) => { const A = pts[a], B = pts[b], el = arcEls[i];
    if (A[2] > .05 && B[2] > .05) { const mx = (A[0] + B[0]) / 2, my = (A[1] + B[1]) / 2;
      const lift = 1 + Math.hypot(A[0] - B[0], A[1] - B[1]) / 260;
      el.setAttribute("d", `M${A[0].toFixed(1)},${A[1].toFixed(1)} Q${(CX + (mx - CX) * lift).toFixed(1)},${(CY + (my - CY) * lift).toFixed(1)} ${B[0].toFixed(1)},${B[1].toFixed(1)}`);
      el.style.display = "";
    } else el.style.display = "none"; });
}

const scenes = [...document.querySelectorAll(".scene")];
const dots = $("dots");
for (let i = 0; i < N; i++) { const b = document.createElement("button"); b.setAttribute("aria-label", "Go to part " + (i + 1));
  b.onclick = () => window.scrollTo({ top: i / (N - 1) * (document.documentElement.scrollHeight - innerHeight), behavior: "smooth" });
  dots.appendChild(b); }

let target = 0, q = 0, last = performance.now(), t0 = last, visible = true;
const progress = () => { const max = document.documentElement.scrollHeight - innerHeight; return max > 0 ? scrollY / max : 0; };
addEventListener("scroll", () => { target = progress() * (N - 1); }, { passive: true });
new IntersectionObserver(es => { visible = es[0].isIntersecting; }).observe($("stage"));

function render(now) {
  const t = reduce ? 0 : (now - t0) / 1000;
  $("bar").style.width = (q / (N - 1) * 100).toFixed(2) + "%";
  $("hint").style.opacity = q < .15 ? 1 : 0;
  const active = Math.round(q);
  [...dots.children].forEach((b, i) => b.classList.toggle("on", active === i));
  scenes.forEach((s, i) => { const o = clamp(1.3 - Math.abs(q - i) * 2);
    s.style.opacity = o.toFixed(3); s.style.transform = `translateY(calc(-50% + ${((q - i) * -28).toFixed(1)}px))`;
    if (innerWidth <= 720) s.style.transform = `translateY(${((q - i) * -20).toFixed(1)}px)`; });

  // 1) bottle floats, cap pops, camera zooms in
  const bob = Math.sin(t * 1.4) * 6 * (1 - seg(q, 0, .5));
  const capT = ease(seg(q, .25, .85)), zoom = ease(seg(q, .45, 1.35));
  const bt = `translate(400 ${(330 + bob).toFixed(2)}) scale(${(1 + zoom * 4.2).toFixed(3)}) translate(-400 -330)`;
  set($("bottleBack"), "transform", bt); set($("bottleFront"), "transform", bt);
  set($("bottleBack"), "opacity", (1 - seg(q, .7, 1.25)).toFixed(3));
  set($("bottleFront"), "opacity", (1 - seg(q, .5, .95)).toFixed(3));
  set($("bshadow"), "opacity", (1 - seg(q, .3, .8)).toFixed(3));
  set($("cap"), "transform", `translate(${(capT * 120).toFixed(1)} ${(bob - capT * 210).toFixed(1)}) rotate(${(capT * 38).toFixed(1)} 400 194)`);
  set($("cap"), "opacity", (1 - seg(q, .75, 1.05)).toFixed(3));

  // 2) pills spread as we "enter" the bottle, then all but the hero fade
  const spread = lerp(1, 2.5, zoom), pillFade = 1 - seg(q, 1.25, 1.75);
  PILLS.forEach((p, i) => { if (!i) return;
    const x = 400 + p[0] * spread + Math.sin(t * .9 + i) * 4 * zoom, y = 330 + p[1] * spread + Math.cos(t * .8 + i) * 4 * zoom;
    set(pillEls[i], "transform", `translate(${x.toFixed(1)} ${(y + bob).toFixed(1)}) rotate(${(p[2] + t * 6 * zoom).toFixed(1)}) scale(${lerp(1, 1.9, zoom).toFixed(3)})`);
    set(pillEls[i], "opacity", ((.55 + .45 * zoom) * pillFade).toFixed(3)); });

  // 3) hero capsule comes forward, then splits open
  const come = ease(seg(q, 1.2, 2)), split = ease(seg(q, 2.15, 2.7));
  const hx = lerp(400 + PILLS[0][0] * spread, 400, come), hy = lerp(330 + PILLS[0][1] * spread + bob, 300, come);
  const hs = lerp(lerp(1, 1.9, zoom), 5.2, come) * (1 + Math.sin(t * 1.6) * .015 * come);
  set($("hero"), "transform", `translate(${hx.toFixed(1)} ${hy.toFixed(1)}) rotate(${lerp(-20, -32, come).toFixed(1)}) scale(${hs.toFixed(3)})`);
  set($("heroL"), "transform", `translate(${(-split * 22).toFixed(2)} ${(split * 8).toFixed(2)}) rotate(${(-split * 28).toFixed(1)})`);
  set($("heroR"), "transform", `translate(${(split * 22).toFixed(2)} ${(-split * 8).toFixed(2)}) rotate(${(split * 28).toFixed(1)})`);
  set($("hero"), "opacity", ((.55 + .45 * Math.max(zoom, come)) * (1 - seg(q, 2.5, 2.85))).toFixed(3));

  // 4) checked before it's shared: a photo of the pack is scanned and gets a check mark
  const vIn = easeOut(seg(q, 2.45, 2.95)), vOut = ease(seg(q, 3.3, 3.7));
  set($("verify"), "opacity", (vIn * (1 - vOut)).toFixed(3));
  set($("verify"), "transform", `translate(400 300) scale(${(lerp(.6, 1, vIn) * lerp(1, 1.25, vOut)).toFixed(3)})`);
  const scanT = seg(q, 2.6, 2.9);
  set($("scan"), "transform", `translate(0 ${(scanT * 192).toFixed(1)})`);
  set($("scan"), "opacity", (scanT > 0 && scanT < 1 ? .85 : 0).toFixed(2));
  check.style.strokeDashoffset = (checkLen * (1 - easeOut(seg(q, 2.85, 3)))).toFixed(1);

  // particles burst out and settle into the globe
  const burst = seg(q, 3.35, 3.95);
  parts.forEach((p, i) => { const b = easeOut(burst), w = Math.sin(t * 2 + i) * 3;
    set(p.el, "cx", (400 + p.dx * b + w).toFixed(1)); set(p.el, "cy", (300 + p.dy * b - w).toFixed(1));
    set(p.el, "opacity", (burst > 0 ? 1 - seg(q, 3.8, 4.1) : 0).toFixed(3)); });

  // 5) the globe of real cities
  const gIn = easeOut(seg(q, 3.5, 4.05)), gOut = ease(seg(q, 4.3, 4.8));
  set($("globe"), "opacity", (gIn * (1 - gOut)).toFixed(3));
  set($("globe"), "transform", `translate(400 300) scale(${(lerp(.6, 1, gIn) * lerp(1, .7, gOut)).toFixed(3)}) translate(-400 -300)`);
  if (gIn > 0 && gOut < 1) drawGlobe(-75 + t * 5 - q * 12);

  // 6) the handover: a box travels from a home to a clinic
  const hIn = easeOut(seg(q, 4.45, 4.95)), hOut = ease(seg(q, 5.6, 5.95));
  set($("handover"), "opacity", (hIn * (1 - hOut)).toFixed(3));
  set($("handover"), "transform", `translate(0 ${((1 - hIn) * 30 - hOut * 30).toFixed(1)})`);
  const travel = ease(seg(q, 4.55, 5)), pt = road.getPointAtLength(travel * roadLen);
  set($("box"), "transform", `translate(${pt.x.toFixed(1)} ${(pt.y - 22 + Math.sin(t * 6) * 1.5 * (travel > 0 && travel < 1)).toFixed(1)})`);
  road.style.strokeDashoffset = (-t * 18).toFixed(1);
  const pop = seg(q, 4.95, 5.15);
  set($("heart"), "opacity", pop.toFixed(3));
  set($("heart"), "transform", `translate(610 ${(210 - pop * 14).toFixed(1)}) scale(${(.5 + easeOut(pop) * .6 + Math.sin(t * 4) * .03 * pop).toFixed(3)})`);

  // 7) the donation card arrives
  const cIn = easeOut(seg(q, 5.55, 6));
  const card = $("card");
  card.style.opacity = cIn.toFixed(3);
  card.style.transform = `translate(-50%, calc(-50% + ${((1 - cIn) * 60).toFixed(1)}px)) scale(${lerp(.92, 1, cIn).toFixed(3)})`;
}

function frame(now) {
  const dt = Math.min(.05, (now - last) / 1000); last = now;
  q += (target - q) * (reduce ? 1 : 1 - Math.exp(-dt * 9));   // frame-rate-independent easing
  if (Math.abs(target - q) < .0005) q = target;
  if (visible && !document.hidden) render(now);
  requestAnimationFrame(frame);
}
requestAnimationFrame(frame);
addEventListener("keydown", e => { if (["ArrowDown", "ArrowUp", " "].includes(e.key)) {
  const i = clamp(Math.round(q) + (e.key === "ArrowUp" ? -1 : 1), 0, N - 1);
  dots.children[i].click(); e.preventDefault(); } });
</script></body></html>
"""


def render(program_count, dark=False, ending="Keep scrolling ↓"):
    cities = [[round(lat, 2), round(lon, 2)] for lat, lon in CITIES.values()]
    countries = len({c.split(", ")[-1] for c in CITIES})
    html = (_HTML.replace("__CITY_JSON__", json.dumps(cities))
            .replace("__DARK__", "true" if dark else "false")
            .replace("__ENDING__", ending)
            .replace("__CITIES__", str(len(CITIES)))
            .replace("__COUNTRIES__", str(countries))
            .replace("__PROGRAMS__", str(program_count)))
    if hasattr(st, "iframe"):  # Streamlit 1.5x+: components.html is deprecated
        st.iframe(html, height=HEIGHT)
    else:
        components.html(html, height=HEIGHT, scrolling=True)
