"""Scroll-driven opening story: bottle → inside the bottle → one pill → the world → your donation card.

Rendered in a self-contained iframe. Scrolling inside it drives the animation; when it ends, the page
keeps scrolling. Only real numbers (cities, countries, programs) are shown."""
import json

import streamlit.components.v1 as components

from services.geo import CITIES

HEIGHT = 620

_HTML = r"""
<!DOCTYPE html><html><head><meta charset="utf-8">
<style>
  :root { --ink:#1D1D1F; --muted:#6E6E73; --teal:#216477; --navy:#15324B; --mint:#36A88E; }
  * { box-sizing: border-box; margin: 0; padding: 0; }
  html { scrollbar-width: none; background: #fff; }
  html::-webkit-scrollbar { display: none; }
  body { overflow-x: hidden;
    font-family: -apple-system, BlinkMacSystemFont, "SF Pro Display", "Inter", "Segoe UI", Roboto, sans-serif; }
  #track { height: 520vh; position: relative; }
  #stage { position: sticky; top: 0; height: 100vh; width: 100%; overflow: hidden;
    background: radial-gradient(1200px 600px at 70% 40%, #EEF7F4 0%, #fff 60%); }
  svg { position: absolute; right: 0; top: 0; width: 62%; height: 100%; }
  .copy { position: absolute; left: 6%; top: 50%; width: 40%; transform: translateY(-50%); }
  .scene { position: absolute; left: 0; top: 0; transform: translateY(-50%); opacity: 0; transition: none;
    pointer-events: none; }
  .eyebrow { color: var(--teal); font-weight: 700; font-size: 15px; letter-spacing: .02em; margin-bottom: 12px; }
  h1 { font-size: clamp(34px, 4.6vw, 60px); line-height: 1.04; letter-spacing: -0.03em; color: var(--ink);
    font-weight: 800; }
  h1 .g { background: linear-gradient(90deg, var(--navy), var(--teal) 55%, var(--mint));
    -webkit-background-clip: text; background-clip: text; color: transparent; }
  p.body { margin-top: 16px; font-size: clamp(16px, 1.5vw, 20px); line-height: 1.5; color: var(--muted);
    max-width: 30em; }
  .stat { display: inline-block; margin: 18px 22px 0 0; }
  .stat b { display: block; font-size: 34px; color: var(--ink); letter-spacing: -0.02em; }
  .stat span { font-size: 13px; color: var(--muted); }
  #dots { position: absolute; right: 22px; top: 50%; transform: translateY(-50%); display: flex;
    flex-direction: column; gap: 10px; z-index: 5; }
  #dots button { width: 9px; height: 9px; border-radius: 50%; border: none; background: #D2D2D7;
    cursor: pointer; transition: all .25s; }
  #dots button.on { background: var(--teal); height: 26px; border-radius: 6px; }
  #hint { position: absolute; left: 50%; bottom: 18px; transform: translateX(-50%); font-size: 13px;
    color: var(--muted); display: flex; align-items: center; gap: 8px; transition: opacity .3s; }
  #hint i { width: 18px; height: 28px; border: 2px solid #C7C7CC; border-radius: 10px; position: relative; }
  #hint i::after { content: ""; position: absolute; left: 50%; top: 5px; width: 3px; height: 6px; margin-left: -1.5px;
    background: #8E8E93; border-radius: 2px; animation: wheel 1.6s infinite; }
  @keyframes wheel { 0% { opacity: 0; transform: translateY(0); } 30% { opacity: 1; } 100% { opacity: 0; transform: translateY(9px); } }
  #bar { position: absolute; left: 0; top: 0; height: 3px; background: linear-gradient(90deg, var(--teal), var(--mint));
    width: 0; z-index: 6; }
  .card { position: absolute; left: 73%; top: 50%; width: min(360px, 32vw); transform: translate(-50%, -50%);
    background: #fff; border-radius: 26px; box-shadow: 0 30px 80px rgba(21,50,75,.18); overflow: hidden;
    opacity: 0; pointer-events: none; }
  .card .top { background: linear-gradient(135deg, var(--navy), var(--teal)); color: #fff; padding: 18px 22px; }
  .card .top small { opacity: .75; font-size: 11px; letter-spacing: .14em; font-weight: 700; }
  .card .top div { font-size: 20px; font-weight: 700; margin-top: 4px; }
  .card .rows { padding: 16px 22px 20px; }
  .card .row { display: flex; justify-content: space-between; align-items: center; padding: 10px 0;
    border-bottom: 1px solid #F0F0F3; font-size: 14px; color: var(--muted); }
  .card .row:last-child { border: none; }
  .card .ln { height: 9px; border-radius: 5px; background: #ECECF0; width: 44%; }
  .card .ok { color: #1E7B62; font-weight: 700; font-size: 13px; }
  @media (max-width: 720px) {
    svg { width: 100%; height: 58%; top: 0; }
    .copy { left: 6%; right: 6%; width: auto; top: auto; bottom: 7%; transform: none; height: 40%; }
    .scene { top: auto; bottom: 0; transform: none; }
    .card { left: 50%; top: 30%; width: 78vw; }
    #dots { right: 10px; }
    #hint { bottom: auto; top: 14px; }
    h1 { font-size: 30px; } p.body { font-size: 15px; margin-top: 8px; }
    .stat b { font-size: 24px; }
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
      <radialGradient id="glow"><stop offset="0" stop-color="#7FE0C4" stop-opacity=".55"/><stop offset="1" stop-color="#7FE0C4" stop-opacity="0"/></radialGradient>
      <filter id="soft" x="-30%" y="-30%" width="160%" height="160%"><feDropShadow dx="0" dy="18" stdDeviation="18" flood-color="#15324B" flood-opacity=".18"/></filter>
    </defs>
    <g id="bottleBack" filter="url(#soft)">
      <rect x="318" y="226" width="164" height="232" rx="30" fill="url(#amber)" opacity=".9"/>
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
      <rect x="326" y="168" width="148" height="52" rx="12" fill="url(#capg)" filter="url(#soft)"/>
      <g stroke="#CDD1D6" stroke-width="3">
        <line x1="346" y1="178" x2="346" y2="210"/><line x1="366" y1="178" x2="366" y2="210"/><line x1="386" y1="178" x2="386" y2="210"/>
        <line x1="406" y1="178" x2="406" y2="210"/><line x1="426" y1="178" x2="426" y2="210"/><line x1="446" y1="178" x2="446" y2="210"/>
      </g>
    </g>
    <g id="hero">
      <g id="heroL"><path d="M0,-12 H-18 A12,12 0 0 0 -18,12 H0 Z" fill="url(#pillA)"/></g>
      <g id="heroR"><path d="M0,-12 H18 A12,12 0 0 1 18,12 H0 Z" fill="url(#pillB)" stroke="#D5D9DE" stroke-width=".8"/></g>
    </g>
    <g id="particles"></g>
    <g id="globe" opacity="0">
      <circle cx="400" cy="300" r="250" fill="url(#glow)"/>
      <circle cx="400" cy="300" r="190" fill="url(#globeg)"/>
      <path id="grat" fill="none" stroke="#9FD6E2" stroke-opacity=".22" stroke-width="1"/>
      <g id="arcs"></g>
      <g id="cities"></g>
    </g>
  </svg>
  <div class="copy">
    <div class="scene" data-i="0"><div class="eyebrow">Meet MediCycle</div>
      <h1>It starts in a <span class="g">cabinet.</span></h1>
      <p class="body">Almost every home has medicine it no longer needs: sealed boxes, spare strips, bottles bought just in case.</p></div>
    <div class="scene" data-i="1"><div class="eyebrow">Look closer</div>
      <h1>Inside, it's <span class="g">still good.</span></h1>
      <p class="body">A lot of it is unopened and in date. Thrown away, it's waste. Passed on the right way, it can still help someone.</p></div>
    <div class="scene" data-i="2"><div class="eyebrow">Why we exist</div>
      <h1>One pill.<br><span class="g">One person.</span></h1>
      <p class="body">MediCycle is built for that one pill: so good medicine reaches people, not landfill, and so what can't be reused is disposed of safely.</p></div>
    <div class="scene" data-i="3"><div class="eyebrow">Around the world</div>
      <h1>Find help <span class="g">near you.</span></h1>
      <p class="body">Real donation and take-back programs, sorted by where you are. Organizations can join to post what they need.</p>
      <div class="stat"><b>__CITIES__</b><span>cities</span></div><div class="stat"><b>__COUNTRIES__</b><span>countries</span></div><div class="stat"><b>__PROGRAMS__</b><span>real programs listed</span></div></div>
    <div class="scene" data-i="4"><div class="eyebrow">Your turn</div>
      <h1>Give it a <span class="g">second life.</span></h1>
      <p class="body">Fill out a donation card in under a minute. Track it any time. The organization always decides.<br><b style="color:#216477">Keep scrolling ↓</b></p></div>
  </div>
  <div class="card" id="card">
    <div class="top"><small>DONATION CARD</small><div>Your medicine</div></div>
    <div class="rows">
      <div class="row">Medicine<span class="ln"></span></div>
      <div class="row">Quantity &amp; form<span class="ln" style="width:30%"></span></div>
      <div class="row">Expiry month<span class="ln" style="width:24%"></span></div>
      <div class="row">Sealed &amp; in date<span class="ok">✓ Checked</span></div>
      <div class="row">Status<span class="ok">Listed</span></div>
    </div>
  </div>
  <div id="dots"></div>
  <div id="hint"><i></i>Scroll to explore</div>
</div></div>
<script>
const CITY = __CITY_JSON__;
const N = 5, NS = "http://www.w3.org/2000/svg";
const $ = id => document.getElementById(id);
const clamp = (x, a=0, b=1) => Math.max(a, Math.min(b, x));
const seg = (q, a, b) => clamp((q - a) / (b - a));
const ease = t => t < .5 ? 4*t*t*t : 1 - Math.pow(-2*t + 2, 3) / 2;
const lerp = (a, b, t) => a + (b - a) * t;
const reduce = matchMedia("(prefers-reduced-motion: reduce)").matches;

// pills inside the bottle: [x, y, rot, kind]  (kind 0 = capsule, 1 = tablet)
const PILLS = [[0,0,-20,0],[-44,-58,25,0],[42,-48,-35,1],[-40,56,10,1],[46,62,40,0],[-6,-92,70,1],[6,98,-60,0],[-52,-4,85,1],[52,8,-10,0],[0,48,20,1],[-18,-40,-50,1]];
const pillsG = $("pills"), pillEls = [];
PILLS.forEach((p, i) => {
  if (i === 0) { pillEls.push(null); return; }      // index 0 is the hero pill
  const g = document.createElementNS(NS, "g");
  g.innerHTML = p[3] ? '<circle r="13" fill="#F7F8FA" stroke="#D5D9DE"/><line x1="-8" y1="0" x2="8" y2="0" stroke="#D0D4DA" stroke-width="1.6"/>'
                     : '<path d="M0,-11 H-17 A11,11 0 0 0 -17,11 H0 Z" fill="url(#pillA)"/><path d="M0,-11 H17 A11,11 0 0 1 17,11 H0 Z" fill="url(#pillB)" stroke="#D5D9DE" stroke-width=".8"/>';
  pillsG.appendChild(g); pillEls.push(g);
});

const partG = $("particles"), parts = [];
for (let i = 0; i < 46; i++) {
  const c = document.createElementNS(NS, "circle");
  const a = Math.random() * Math.PI * 2, d = 120 + Math.random() * 220;
  c.setAttribute("r", (1.5 + Math.random() * 3.5).toFixed(1));
  c.setAttribute("fill", i % 3 ? "#36A88E" : "#2D8A9F");
  partG.appendChild(c); parts.push({ el: c, dx: Math.cos(a) * d, dy: Math.sin(a) * d });
}

const cityG = $("cities"), cityEls = CITY.map(() => {
  const c = document.createElementNS(NS, "circle"); c.setAttribute("fill", "#7FE0C4"); cityG.appendChild(c); return c;
});
const arcG = $("arcs");
const ARC_PAIRS = []; for (let i = 0; i < 16; i++) ARC_PAIRS.push([(i * 7) % CITY.length, (i * 13 + 5) % CITY.length]);
const arcEls = ARC_PAIRS.map(() => { const p = document.createElementNS(NS, "path");
  p.setAttribute("fill", "none"); p.setAttribute("stroke", "#7FE0C4"); p.setAttribute("stroke-width", "1.2");
  p.setAttribute("stroke-opacity", ".55"); arcG.appendChild(p); return p; });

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
    el.setAttribute("r", p[2] > 0 ? (2 + 2.2 * p[2]).toFixed(1) : 0); el.setAttribute("opacity", clamp(p[2] * 1.6)); });
  ARC_PAIRS.forEach(([a, b], i) => { const A = pts[a], B = pts[b], el = arcEls[i];
    if (A[2] > .05 && B[2] > .05) { const mx = (A[0] + B[0]) / 2, my = (A[1] + B[1]) / 2;
      const lift = 1 + Math.hypot(A[0] - B[0], A[1] - B[1]) / 260;
      const qx = CX + (mx - CX) * lift, qy = CY + (my - CY) * lift;
      el.setAttribute("d", `M${A[0]},${A[1]} Q${qx},${qy} ${B[0]},${B[1]}`); el.style.display = "";
    } else el.style.display = "none"; });
}

const scenes = [...document.querySelectorAll(".scene")];
const dots = $("dots");
for (let i = 0; i < N; i++) { const b = document.createElement("button"); b.setAttribute("aria-label", "Go to part " + (i + 1));
  b.onclick = () => window.scrollTo({ top: i / (N - 1) * (document.body.scrollHeight - innerHeight), behavior: "smooth" });
  dots.appendChild(b); }

let target = 0, q = 0, t0 = performance.now();
function progress() { const max = document.body.scrollHeight - innerHeight; return max > 0 ? scrollY / max : 0; }
addEventListener("scroll", () => { target = progress() * (N - 1); }, { passive: true });

function frame(now) {
  q += (target - q) * (reduce ? 1 : 0.14);
  const t = reduce ? 0 : (now - t0) / 1000;
  $("bar").style.width = (q / (N - 1) * 100) + "%";
  $("hint").style.opacity = q < .15 ? 1 : 0;
  [...dots.children].forEach((b, i) => b.classList.toggle("on", Math.round(q) === i));
  scenes.forEach((s, i) => { const o = clamp(1.3 - Math.abs(q - i) * 2);
    s.style.opacity = o; s.style.translate = `0 ${(q - i) * -30}px`; });

  // 1) bottle floats, cap pops, camera zooms in
  const bob = Math.sin(t * 1.4) * 6 * (1 - seg(q, 0, .5));
  const capT = ease(seg(q, .25, .85));
  const zoom = ease(seg(q, .45, 1.35));
  const bs = 1 + zoom * 4.2, bo = 1 - seg(q, .7, 1.25);
  const bt = `translate(400 ${330 + bob}) scale(${bs}) translate(-400 -330)`;
  $("bottleBack").setAttribute("transform", bt); $("bottleFront").setAttribute("transform", bt);
  $("bottleBack").setAttribute("opacity", bo); $("bottleFront").setAttribute("opacity", 1 - seg(q, .5, .95));
  $("cap").setAttribute("transform", `translate(${capT * 120} ${bob - capT * 210}) rotate(${capT * 38} 400 194)`);
  $("cap").setAttribute("opacity", 1 - seg(q, .75, 1.05));

  // 2) pills spread out as we "enter" the bottle, then all but the hero fade
  const spread = lerp(1, 2.5, zoom), pillFade = 1 - seg(q, 1.25, 1.75);
  PILLS.forEach((p, i) => { if (!i) return;
    const drift = Math.sin(t * .9 + i) * 4 * zoom;
    const x = 400 + p[0] * spread + drift, y = 330 + p[1] * spread + Math.cos(t * .8 + i) * 4 * zoom;
    pillEls[i].setAttribute("transform", `translate(${x} ${y + bob}) rotate(${p[2] + t * 6 * zoom}) scale(${lerp(1, 1.9, zoom)})`);
    pillEls[i].setAttribute("opacity", (.55 + .45 * zoom) * pillFade); });

  // 3) hero capsule comes forward, turns, then splits open
  const come = ease(seg(q, 1.2, 2));
  const hx = lerp(400 + PILLS[0][0] * spread, 400, come), hy = lerp(330 + PILLS[0][1] * spread + bob, 300, come);
  const hs = lerp(lerp(1, 1.9, zoom), 5.2, come) * (1 + Math.sin(t * 1.6) * .015 * come);
  const split = ease(seg(q, 2.15, 2.75));
  $("hero").setAttribute("transform", `translate(${hx} ${hy}) rotate(${lerp(-20, -32, come) + split * 0}) scale(${hs})`);
  $("heroL").setAttribute("transform", `translate(${-split * 16} ${split * 6}) rotate(${-split * 25})`);
  $("heroR").setAttribute("transform", `translate(${split * 16} ${-split * 6}) rotate(${split * 25})`);
  $("hero").setAttribute("opacity", (.55 + .45 * Math.max(zoom, come)) * (1 - seg(q, 2.6, 2.95)));

  // particles burst from the split pill and settle into the globe
  const burst = seg(q, 2.2, 2.95);
  parts.forEach((p, i) => { const b = ease(burst), w = Math.sin(t * 2 + i) * 3;
    p.el.setAttribute("cx", (400 + p.dx * b + w).toFixed(1)); p.el.setAttribute("cy", (300 + p.dy * b - w).toFixed(1));
    p.el.setAttribute("opacity", burst > 0 ? (1 - seg(q, 2.75, 3.1)) : 0); });

  // 4) the globe of real cities
  const gIn = ease(seg(q, 2.55, 3.05)), gOut = ease(seg(q, 3.35, 4));
  $("globe").setAttribute("opacity", gIn * (1 - .78 * gOut));
  const gs = lerp(.6, 1, gIn) * lerp(1, .78, gOut);
  $("globe").setAttribute("transform", `translate(${400 - gOut * 70} ${300 - gOut * 40}) scale(${gs}) translate(-400 -300)`);
  if (gIn > 0) drawGlobe(-75 + t * 5 - q * 12);

  // 5) the donation card arrives
  const cIn = ease(seg(q, 3.45, 4));
  const card = $("card");
  card.style.opacity = cIn; card.style.translate = `0 ${(1 - cIn) * 60}px`;
  card.style.scale = lerp(.92, 1, cIn);
  requestAnimationFrame(frame);
}
requestAnimationFrame(frame);
addEventListener("keydown", e => { if (["ArrowDown", "ArrowUp", " "].includes(e.key)) {
  const i = clamp(Math.round(q) + (e.key === "ArrowUp" ? -1 : 1), 0, N - 1);
  dots.children[i].click(); e.preventDefault(); } });
</script></body></html>
"""


def render(program_count):
    cities = [[round(lat, 2), round(lon, 2)] for lat, lon in CITIES.values()]
    countries = len({c.split(", ")[-1] for c in CITIES})
    html = (_HTML.replace("__CITY_JSON__", json.dumps(cities))
            .replace("__CITIES__", str(len(CITIES)))
            .replace("__COUNTRIES__", str(countries))
            .replace("__PROGRAMS__", str(program_count)))
    components.html(html, height=HEIGHT, scrolling=True)
