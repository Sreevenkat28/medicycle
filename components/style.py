"""Global look & feel: clean, airy, Apple-inspired. Injected once per run from app.py."""
import streamlit as st

CSS = """
<style>
:root {
  --mc-ink: #1D1D1F; --mc-muted: #6E6E73; --mc-teal: #216477; --mc-navy: #15324B;
  --mc-mint: #E8F4F1; --mc-soft: #F5F5F7; --mc-line: #E5E5EA; --mc-danger: #A83232;
}
html, body, .stApp, .stMarkdown, button, input, textarea, label, p, h1, h2, h3, h4 {
  font-family: -apple-system, BlinkMacSystemFont, "SF Pro Display", "SF Pro Text", "Inter",
               "Segoe UI", Roboto, Helvetica, Arial, sans-serif;
}
[data-testid="stIconMaterial"], [data-testid$="DynamicIcon"], [data-testid*="IconMaterial"],
span[translate="no"], .material-symbols-rounded {
  font-family: "Material Symbols Rounded" !important;
}
#MainMenu, footer, [data-testid="stDecoration"] { display: none !important; }
[data-testid="stMainBlockContainer"], .block-container { max-width: 1140px; padding-top: 4.2rem; }

@keyframes mcFadeUp { from { opacity: 0; transform: translateY(18px); } to { opacity: 1; transform: none; } }
@keyframes mcFloat { 0%,100% { transform: translateY(0); } 50% { transform: translateY(-10px); } }

h1, h2, h3 { color: var(--mc-ink); letter-spacing: -0.022em; }

/* ---------- prototype strip ---------- */
.mc-strip { display: flex; justify-content: center; margin: 0 0 6px; }
.mc-strip span { background: var(--mc-soft); color: var(--mc-muted); font-size: 13px;
  padding: 7px 16px; border-radius: 999px; text-align: center; }
.mc-strip b { color: var(--mc-ink); }

/* ---------- hero ---------- */
.mc-hero { position: relative; text-align: center; padding: 48px 12px 18px; animation: mcFadeUp .9s ease both; }
.mc-hero .eyebrow { color: var(--mc-teal); font-weight: 600; font-size: 17px; letter-spacing: .01em; }
.mc-hero h1 { font-size: clamp(42px, 7vw, 80px); line-height: 1.04; font-weight: 700; margin: 6px 0 14px;
  background: linear-gradient(100deg, var(--mc-navy) 10%, var(--mc-teal) 55%, #36A88E 90%);
  -webkit-background-clip: text; background-clip: text; color: transparent; padding-bottom: 6px; }
.mc-hero.small h1 { font-size: clamp(36px, 5vw, 56px); }
.mc-hero p { font-size: clamp(18px, 2.2vw, 24px); color: var(--mc-muted); max-width: 760px; margin: 0 auto; line-height: 1.35; }
.mc-orb { position: absolute; border-radius: 50%; filter: blur(60px); opacity: .35; z-index: -1; animation: mcFloat 8s ease-in-out infinite; }
.mc-orb.a { width: 260px; height: 260px; background: #9ED9C9; top: -20px; left: 8%; }
.mc-orb.b { width: 220px; height: 220px; background: #9CC3E6; top: 40px; right: 10%; animation-delay: -3s; }

/* ---------- section headers ---------- */
.mc-section { text-align: center; margin: 76px 0 26px; animation: mcFadeUp .9s ease both; }
.mc-section .eyebrow { color: var(--mc-teal); font-weight: 600; font-size: 15px; }
.mc-section h2 { font-size: clamp(30px, 4.4vw, 52px); font-weight: 700; margin: 4px 0 10px; line-height: 1.08; }
.mc-section p { color: var(--mc-muted); font-size: 19px; max-width: 680px; margin: 0 auto; }

/* ---------- stat tiles ---------- */
.mc-tiles { display: grid; grid-template-columns: repeat(auto-fit, minmax(170px, 1fr)); gap: 14px; margin: 8px 0; }
.mc-tile { background: var(--mc-soft); border-radius: 22px; padding: 24px 22px;
  transition: transform .3s cubic-bezier(.2,.8,.2,1), box-shadow .3s; animation: mcFadeUp .9s ease both; }
.mc-tile:hover { transform: translateY(-5px); box-shadow: 0 16px 40px rgba(0,0,0,.08); }
.mc-tile .num { font-size: 46px; font-weight: 700; color: var(--mc-ink); line-height: 1; }
.mc-tile .label { color: var(--mc-muted); font-size: 15px; margin-top: 8px; }
.mc-tile.teal { background: linear-gradient(160deg, #E8F4F1, #D4ECE5); }
.mc-tile.teal .num { color: var(--mc-teal); }

/* ---------- steps ---------- */
.mc-steps { display: grid; grid-template-columns: repeat(auto-fit, minmax(210px, 1fr)); gap: 16px; }
.mc-step { background: #fff; border: 1px solid var(--mc-line); border-radius: 24px; padding: 28px 24px;
  transition: transform .3s, box-shadow .3s; animation: mcFadeUp .9s ease both; }
.mc-step:hover { transform: translateY(-5px); box-shadow: 0 16px 40px rgba(0,0,0,.07); }
.mc-step .n { width: 40px; height: 40px; border-radius: 50%; display: grid; place-items: center; font-weight: 700;
  color: #fff; background: linear-gradient(135deg, var(--mc-navy), var(--mc-teal)); margin-bottom: 14px; }
.mc-step h4 { margin: 0 0 6px; font-size: 20px; color: var(--mc-ink); }
.mc-step p { margin: 0; color: var(--mc-muted); font-size: 15px; line-height: 1.45; }

/* ---------- dark band ---------- */
.mc-dark { background: radial-gradient(120% 140% at 0% 0%, #23465F 0%, #111 60%); color: #F5F5F7; border-radius: 30px;
  padding: 60px 32px; text-align: center; margin: 72px 0 18px; animation: mcFadeUp .9s ease both; }
.mc-dark h2 { color: #F5F5F7; font-size: clamp(30px, 4.4vw, 50px); margin: 6px 0 10px; }
.mc-dark p { color: #A1A1A6; font-size: 19px; max-width: 640px; margin: 0 auto; }
.mc-dark .eyebrow { color: #7FD1BC; font-weight: 600; }

/* ---------- horizontal scroller ---------- */
.mc-scroll { display: flex; gap: 14px; overflow-x: auto; padding: 6px 2px 16px; scroll-snap-type: x mandatory; }
.mc-scroll::-webkit-scrollbar { height: 6px; } .mc-scroll::-webkit-scrollbar-thumb { background: #d2d2d7; border-radius: 9px; }
.mc-mini { flex: 0 0 230px; scroll-snap-align: start; background: var(--mc-soft); border-radius: 20px; padding: 20px;
  transition: transform .3s; }
.mc-mini:hover { transform: scale(1.03); }
.mc-mini .t { font-weight: 650; font-size: 17px; color: var(--mc-ink); }
.mc-mini .s { color: var(--mc-muted); font-size: 14px; margin: 4px 0 10px; }

/* ---------- chips ---------- */
.mc-chip { display: inline-block; padding: 3px 11px; border-radius: 999px; font-size: 13px; font-weight: 600;
  margin: 2px 6px 2px 0; background: var(--mc-soft); color: var(--mc-ink); white-space: nowrap; }
.mc-chip.teal { background: var(--mc-mint); color: var(--mc-teal); }
.mc-chip.warn { background: #FFF1DB; color: #8A5300; }
.mc-chip.danger { background: #FDECEC; color: var(--mc-danger); }
.mc-chip.dark { background: var(--mc-ink); color: #fff; }

/* ---------- card text ---------- */
.mc-card-title { font-size: 21px; font-weight: 650; color: var(--mc-ink); margin: 2px 0 2px; letter-spacing: -.01em; }
.mc-card-sub { color: var(--mc-muted); font-size: 14px; margin-bottom: 8px; }
.mc-card-body { color: #3A3A3C; font-size: 15px; line-height: 1.45; margin: 6px 0 8px; }

/* ---------- status stepper ---------- */
.mc-stepper { display: flex; align-items: center; gap: 0; margin: 14px 0 6px; flex-wrap: wrap; }
.mc-stepper .st { display: flex; align-items: center; gap: 8px; font-size: 14px; color: #AEAEB2; font-weight: 600; }
.mc-stepper .dot { width: 26px; height: 26px; border-radius: 50%; display: grid; place-items: center; font-size: 13px;
  background: #E5E5EA; color: #8E8E93; }
.mc-stepper .st.done { color: var(--mc-ink); } .mc-stepper .st.done .dot { background: var(--mc-teal); color: #fff; }
.mc-stepper .st.now .dot { box-shadow: 0 0 0 5px rgba(33,100,119,.18); }
.mc-stepper .bar { width: 42px; height: 2px; background: #E5E5EA; margin: 0 8px; }
.mc-stepper .bar.done { background: var(--mc-teal); }

/* ---------- streamlit widgets restyled ---------- */
div[data-testid="stVerticalBlockBorderWrapper"] { border-radius: 24px; transition: transform .3s cubic-bezier(.2,.8,.2,1), box-shadow .3s; }
div[data-testid="stVerticalBlockBorderWrapper"]:hover { box-shadow: 0 14px 36px rgba(0,0,0,.06); }
[data-testid="stForm"] { border-radius: 24px; border-color: var(--mc-line); }
.stButton > button, [data-testid="stFormSubmitButton"] > button {
  border-radius: 999px; padding: 0.55rem 1.4rem; font-weight: 600; white-space: nowrap; transition: transform .15s, box-shadow .2s; }
.stButton > button:hover, [data-testid="stFormSubmitButton"] > button:hover { transform: translateY(-1px); }
.stButton > button[kind="primary"], [data-testid="stFormSubmitButton"] > button[kind="primaryFormSubmit"] {
  background: linear-gradient(135deg, var(--mc-navy), var(--mc-teal)); border: none;
  box-shadow: 0 6px 18px rgba(33,100,119,.28); }
[data-testid="stMetric"] { background: var(--mc-soft); border-radius: 20px; padding: 18px 20px; }
[data-testid="stMetricValue"] { font-weight: 700; }
.stTabs [data-baseweb="tab-list"] { justify-content: center; gap: 6px; background: var(--mc-soft); padding: 6px;
  border-radius: 999px; width: fit-content; margin: 0 auto 18px; }
.stTabs [data-baseweb="tab"] { border-radius: 999px; padding: 8px 18px; height: auto; }
.stTabs [aria-selected="true"] { background: #fff; box-shadow: 0 2px 10px rgba(0,0,0,.08); }
.stTabs [data-baseweb="tab-highlight"], .stTabs [data-baseweb="tab-border"] { display: none; }
[data-testid="stAlert"] { border-radius: 18px; }
/* horizontal radios look like pills */
[data-testid="stRadio"] [role="radiogroup"] { gap: 8px; flex-wrap: wrap; }
[data-testid="stRadio"] [role="radiogroup"] > label { background: var(--mc-soft); border-radius: 999px;
  padding: 7px 16px; margin: 0; transition: background .2s, color .2s, transform .15s; cursor: pointer; }
[data-testid="stRadio"] [role="radiogroup"] > label:hover { transform: translateY(-1px); }
[data-testid="stRadio"] [role="radiogroup"] > label > div:first-child { display: none; }
[data-testid="stRadio"] [role="radiogroup"] > label:has(input:checked) { background: var(--mc-ink); }
[data-testid="stRadio"] [role="radiogroup"] > label:has(input:checked) p { color: #fff; }
[data-testid="stElementContainer"]:has(.mc-center-radio) + [data-testid="stElementContainer"] [role="radiogroup"],
.element-container:has(.mc-center-radio) + .element-container [role="radiogroup"] { justify-content: center; }
[data-testid="stExpander"] details { border-radius: 18px; }
.mc-footer { text-align: center; color: #86868B; font-size: 13px; margin-top: 64px; padding-top: 18px;
  border-top: 1px solid var(--mc-line); }
@media (max-width: 640px) { .mc-hero { padding-top: 24px; } .mc-dark { padding: 40px 20px; } }

/* Donation card */
.st-key-donation_card { background: #fff; border-radius: 28px; padding: 0 26px 26px !important;
  box-shadow: 0 24px 60px rgba(21,50,75,.12); border: 1px solid var(--mc-line); overflow: hidden;
  animation: mcFadeUp .6s cubic-bezier(.2,.8,.2,1) both; }
.mc-card-head { margin: 0 -26px 10px; padding: 22px 26px; color: #fff;
  background: linear-gradient(135deg, var(--mc-navy), var(--mc-teal) 70%, #36A88E); }
.mc-card-head small { opacity: .75; letter-spacing: .16em; font-weight: 700; font-size: 11px; }
.mc-card-head div { font-size: 24px; font-weight: 700; letter-spacing: -0.02em; margin-top: 2px; }
.mc-card-head span { font-size: 13px; opacity: .8; }
iframe[title="streamlit_components_v1.html"], iframe[title^="st.iframe"] { border-radius: 28px; }

/* Expiry panel, facts grid, account bits */
.mc-exp { border-radius: 18px; padding: 14px 16px; background: var(--mc-mint); margin: 6px 0 10px; }
.mc-exp.warn { background: #FFF4E0; } .mc-exp.danger { background: #FDECEC; }
.mc-exp-top { display: flex; justify-content: space-between; align-items: baseline; gap: 10px; color: var(--mc-ink); }
.mc-exp-top span { color: var(--mc-muted); font-size: 13px; }
.mc-exp-bar { height: 8px; border-radius: 6px; background: rgba(0,0,0,.08); margin: 10px 0 8px; overflow: hidden; }
.mc-exp-bar i { display: block; height: 100%; border-radius: 6px;
  background: linear-gradient(90deg, var(--mc-teal), #36A88E); transition: width .6s cubic-bezier(.2,.8,.2,1); }
.mc-exp.warn .mc-exp-bar i { background: linear-gradient(90deg, #E08A2C, #F2B254); }
.mc-exp.danger .mc-exp-bar i { background: linear-gradient(90deg, #A83232, #E06666); }
.mc-exp-note { font-size: 12.5px; color: var(--mc-muted); }
.mc-facts { display: grid; grid-template-columns: repeat(auto-fill, minmax(150px, 1fr)); gap: 10px; margin: 6px 0 12px; }
.mc-facts div { background: var(--mc-soft); border-radius: 14px; padding: 10px 12px; }
.mc-facts span { display: block; font-size: 11.5px; color: var(--mc-muted); text-transform: uppercase; letter-spacing: .04em; }
.mc-facts b { font-size: 14.5px; color: var(--mc-ink); word-break: break-word; }
.mc-who { font-size: 13px; color: var(--mc-muted); text-align: right; }
.mc-role { border-radius: 22px; padding: 18px 20px; background: var(--mc-soft); margin-bottom: 10px; }
/* Streamlit 1.60+ builds tabs, radios and bordered boxes differently */
[data-testid="stTabs"] [role="tablist"] { gap: 6px; background: var(--mc-soft); padding: 6px; border-radius: 999px;
  width: fit-content; max-width: 100%; overflow-x: auto; margin: 0 auto 18px; border: none; }
[data-testid="stTabs"] > div:has(> [role="tablist"])::before, [data-testid="stTabs"] > div:has(> [role="tablist"])::after,
[data-testid="stTabs"] [role="tablist"]::before, [data-testid="stTabs"] [role="tablist"]::after { display: none; }
[data-testid="stTab"] { border-radius: 999px; padding: 8px 18px; height: auto; white-space: nowrap; }
[data-testid="stRadioOption"] { background: var(--mc-soft); border-radius: 999px; padding: 7px 16px; }
[data-testid="stRadioOption"]:has(input:checked) { background: var(--mc-ink); }
[data-testid="stRadioOption"]:has(input:checked) p { color: #fff; }
[data-testid="stVerticalBlock"] { border-radius: 20px; }
.mc-role h4 { margin: 0 0 4px; } .mc-role p { margin: 0; color: var(--mc-muted); font-size: 14px; }
</style>
"""


# macOS-style motion: one highlight glides between tabs and menu items, and the new content slides in.
_GLIDE = "cubic-bezier(.34,1.4,.5,1)"  # goes slightly past the target, then settles back
_PAGES = ("", "explore",  # "" is the first page: Home, or Sign in when signed out
          "vendor", "organization", "admin", "information", "account", "about")

# A different animation name per page makes the browser replay the slide each time the page changes.
_PAGE_SLIDES = "".join(
    f"@keyframes mcPage-{page or 'first'} {{ from {{ opacity: 0; transform: translateX(36px); }} }}\n"
    f'.stApp:has([data-testid="stTopNavLink"][href$="/{page}"][aria-current="page"]) '
    f'[data-testid="stMainBlockContainer"] {{ animation: mcPage-{page or "first"} .65s {_GLIDE}; }}\n' for page in _PAGES)

MOTION_CSS = f"""
<style>
:root {{ --mc-pill: #FFFFFF; --mc-navpill: rgba(120,128,140,.18); }}

/* tabs inside a page (react-aria moves the indicator from the old tab to the new one) */
[data-testid="stTabs"] [role="tablist"] {{ isolation: isolate; scrollbar-width: none; }}
.stTabs [data-testid="stTab"][role="tab"][aria-selected="true"] {{ background: transparent !important; box-shadow: none; }}
.stTabs [data-testid="stTab"][role="tab"] .react-aria-SelectionIndicator {{ display: block; position: absolute; inset: 0;
  width: 100%; height: 100%; z-index: -1; border-radius: 999px; background: var(--mc-pill);
  box-shadow: 0 2px 10px rgba(0,0,0,.12);
  transition: translate .65s {_GLIDE}, width .65s {_GLIDE}, height .65s {_GLIDE}; }}
.stTabs [data-testid="stTab"] p {{ transition: color .25s; }}
@keyframes mcPanel {{ from {{ opacity: 0; transform: translateX(28px); }} }}
[data-testid="stTabPanel"]:not([inert]) {{ animation: mcPanel .65s {_GLIDE}; }}

/* top menu: a single highlight anchored to the current page's link */
@supports (left: anchor(left)) {{
  [data-testid="stTopNav"] {{ position: relative; isolation: isolate; }}
  [data-testid="stTopNavLink"][aria-current="page"] {{ anchor-name: --mc-nav; background: transparent !important; }}
  [data-testid="stTopNav"]:has([aria-current="page"])::before {{ content: ""; position: absolute; z-index: -1;
    position-anchor: --mc-nav; left: anchor(left); top: anchor(top); width: anchor-size(width);
    height: anchor-size(height); border-radius: 9px; background: var(--mc-navpill);
    transition: left .65s {_GLIDE}, width .65s {_GLIDE}; }}
}}

{_PAGE_SLIDES}
[data-testid="stMain"] {{ overflow-x: hidden; }}
@media (prefers-reduced-motion: reduce) {{
  [data-testid="stTabPanel"], [data-testid="stMainBlockContainer"] {{ animation: none !important; }}
  .react-aria-SelectionIndicator, [data-testid="stTopNav"]::before {{ transition: none !important; }}
}}
</style>
"""


# One palette for dark mode: page < box < field, each a clear step lighter; all text is at least 4.5:1.
DARK_CSS = """
<style>
:root {
  --mc-ink: #F2F4F6; --mc-muted: #B6BEC7; --mc-teal: #7AD3E4; --mc-navy: #A8DDEA;
  --mc-mint: #14393A; --mc-soft: #1F2429; --mc-line: #3A424B; --mc-danger: #FFA3A3;
  --mc-pill: #3A434C; --mc-navpill: rgba(200,210,220,.18);
  --mc-page: #101316; --mc-box: #171B1F; --mc-field: #272D33; --mc-edge: #56606B;
}
.stApp, [data-testid="stAppViewContainer"], [data-testid="stHeader"], [data-testid="stMain"],
[data-testid="stBottomBlockContainer"] { background: var(--mc-page) !important; color: var(--mc-ink); }
.stApp p, .stApp li, .stApp label, .stApp span, .stApp h1, .stApp h2, .stApp h3, .stApp h4, .stApp h5,
[data-testid="stMarkdownContainer"], [data-testid="stWidgetLabel"] * { color: var(--mc-ink); }
[data-testid="stCaptionContainer"] { opacity: 1 !important; }
[data-testid="stCaptionContainer"], [data-testid="stCaptionContainer"] * { color: var(--mc-muted) !important; }
.stApp [data-testid="stMarkdownContainer"] a { color: var(--mc-teal) !important; }
header[data-testid="stHeader"] a, [data-testid="stTopNavLinkContainer"] a span,
[data-testid="stNavSectionHeader"], [data-testid="stTopNavLink"] span { color: var(--mc-ink) !important; }
[data-testid="stTooltipIcon"] button, [data-testid="stTooltipIcon"] svg { color: var(--mc-muted) !important; }
hr { border-color: var(--mc-line) !important; }

/* fields: one box, one border */
[data-testid="stTextInputRootElement"], [data-testid="stTextAreaRootElement"], [data-testid="stNumberInputContainer"],
[data-testid="stSelectbox"] [role="group"], [data-testid="stMultiSelect"] .react-aria-ComboBox > [role="group"],
[data-baseweb="input"], [data-baseweb="base-input"], [data-baseweb="textarea"], [data-baseweb="select"] > div {
  background: var(--mc-field) !important; border-color: var(--mc-edge) !important; color: var(--mc-ink) !important; }
[data-testid="stTextInputRootElement"]:focus-within, [data-testid="stTextAreaRootElement"]:focus-within,
[data-testid="stNumberInputContainer"]:focus-within, [data-testid="stSelectbox"] [role="group"]:focus-within {
  border-color: var(--mc-teal) !important; }
.stApp input, .stApp textarea { background: transparent !important; color: var(--mc-ink) !important;
  -webkit-text-fill-color: var(--mc-ink); caret-color: var(--mc-ink); }
.stTextArea textarea { background: var(--mc-field) !important; border-color: var(--mc-edge) !important; }
.stApp input:-webkit-autofill, .stApp input:-webkit-autofill:hover, .stApp input:-webkit-autofill:focus,
.stApp input:-webkit-autofill:active, .stApp input:autofill {
  -webkit-box-shadow: 0 0 0 1000px var(--mc-field) inset !important; box-shadow: 0 0 0 1000px var(--mc-field) inset !important;
  -webkit-text-fill-color: var(--mc-ink) !important; caret-color: var(--mc-ink); transition: background-color 99999s 0s; }
.stApp input::placeholder, .stApp textarea::placeholder { color: #A3ACB5 !important; opacity: 1;
  -webkit-text-fill-color: #A3ACB5; }
[data-testid="stTextInputRootElement"] button, [data-testid="stSelectbox"] button, [data-testid="stMultiSelect"] button {
  background: transparent !important; color: var(--mc-muted) !important; }
[data-testid="stNumberInputStepDown"], [data-testid="stNumberInputStepUp"] { background: #343C44 !important;
  color: var(--mc-ink) !important; }
[data-testid="stNumberInput"] button:disabled { color: #8B959F !important; }
[data-testid="InputInstructions"] { color: var(--mc-muted) !important; }

/* menus */
[data-baseweb="popover"] ul, [data-baseweb="popover"] li, [data-baseweb="menu"],
[role="listbox"], [role="listbox"] [role="option"] { background: var(--mc-field) !important; color: var(--mc-ink) !important; }
.react-aria-Popover { background: var(--mc-field) !important; border-color: var(--mc-edge) !important; }
[data-baseweb="popover"] li:hover, [role="listbox"] [role="option"]:hover,
[role="listbox"] [role="option"][data-focused], [role="listbox"] [role="option"][aria-selected="true"] {
  background: #3A434C !important; }

/* buttons */
.stApp button[data-testid="stBaseButton-secondary"], .stButton > button[kind="secondary"],
[data-testid="stLinkButton"] a, [data-testid="stPopover"] button, [data-testid="stFormSubmitButton"] > button {
  background: var(--mc-field) !important; color: var(--mc-ink) !important; border: 1px solid var(--mc-edge) !important; }
.stApp button[data-testid="stBaseButton-secondary"]:hover, [data-testid="stLinkButton"] a:hover {
  background: #343C44 !important; border-color: var(--mc-teal) !important; }
.stButton > button[kind="tertiary"], .stButton > button[kind="tertiary"] * { background: transparent !important;
  color: var(--mc-teal) !important; }
.stButton > button[kind="primary"], [data-testid="stFormSubmitButton"] > button[kind="primaryFormSubmit"] {
  background: linear-gradient(135deg, #226A7E, #24745F) !important; color: #fff !important; border: none !important;
  box-shadow: none; }
.stButton > button[kind="primary"] *, [data-testid="stFormSubmitButton"] > button[kind="primaryFormSubmit"] * {
  color: #fff !important; }
.stApp button:disabled { opacity: .55; }

/* boxes, tabs, choices */
[data-testid="stVerticalBlock"], div[data-testid="stVerticalBlockBorderWrapper"], [data-testid="stForm"],
[data-testid="stExpander"] details { border-color: var(--mc-line) !important; }
[data-testid="stForm"], [data-testid="stExpander"] details { background: var(--mc-box); }
[data-testid="stExpander"] summary, [data-testid="stExpander"] summary * { color: var(--mc-ink) !important; }
[data-testid="stExpander"] summary, [data-testid="stExpander"] summary:focus,
[data-testid="stExpander"] summary:focus-visible, [data-testid="stExpander"] summary:active,
[data-testid="stExpander"] details[open] > summary { background: transparent !important; }
[data-testid="stExpander"] summary:hover { background: var(--mc-soft) !important; }
[data-testid="stTooltipContent"] { background: var(--mc-field) !important; color: var(--mc-ink) !important;
  border: 1px solid var(--mc-edge); }
[data-testid="stTooltipContent"] * { color: var(--mc-ink) !important; }
[data-testid="stTooltipContent"]:has(*), div:has(> [data-testid="stTooltipContent"]) { background: var(--mc-field) !important; }
.stTabs [data-baseweb="tab-list"], [data-testid="stTabs"] [role="tablist"] { background: var(--mc-soft) !important; }
.stTabs [role="tab"], .stTabs [role="tab"] p { color: var(--mc-muted) !important; }
.stTabs [role="tab"][aria-selected="true"] { background: #3A434C !important; }
.stTabs [role="tab"][aria-selected="true"] p { color: #fff !important; }
[data-testid="stRadioOption"], div[role="radiogroup"] > label { background: var(--mc-field) !important; }
[data-testid="stRadioOption"]:has(input:checked), div[role="radiogroup"] > label:has(input:checked) {
  background: #1F6476 !important; }
[data-testid="stRadioOption"] p, div[role="radiogroup"] > label p { color: var(--mc-ink) !important; }
[data-testid="stCheckbox"] label:has(input:not(:checked)) > span + div { background: #56606B !important; }
[data-testid="stCheckbox"] label:has(input[type="checkbox"]:not([role="switch"]):not(:checked)) > span + div {
  background: var(--mc-field) !important; border: 1.5px solid #8B959F !important; }
[data-testid="stCheckbox"] label:has(input:checked) > span + div { background: #2C8BA3 !important; }

/* messages: tinted by type, never light on light */
[data-testid="stAlert"] { background: transparent !important; }
[data-testid="stAlertContainer"], [data-testid="stAlertContainer"] * { color: var(--mc-ink) !important; }
[data-testid="stAlertContainer"] { background: #18323D !important; border: 1px solid #2F5C6D !important; }
[data-testid="stAlertContainer"]:has([data-testid="stAlertContentSuccess"]) { background: #15372B !important; border-color: #2C6650 !important; }
[data-testid="stAlertContainer"]:has([data-testid="stAlertContentWarning"]) { background: #3B2E14 !important; border-color: #6E5726 !important; }
[data-testid="stAlertContainer"]:has([data-testid="stAlertContentError"]) { background: #431E20 !important; border-color: #7C383C !important; }

[data-testid="stFileUploaderDropzone"] { background: var(--mc-field) !important; border-color: var(--mc-edge) !important; }
[data-testid="stFileUploaderDropzone"] *, [data-testid="stFileUploaderFile"] * { color: var(--mc-ink) !important; }
[data-testid="stProgressBarTrack"] { background: #3A424B !important; }
[data-testid="stProgressBarTrack"] > div { background: #4FB4CB !important; }
[data-testid="stDataFrame"], [data-testid="stArrowVegaLiteChart"], [data-testid="stVegaLiteChart"] {
  filter: invert(.9) hue-rotate(180deg); }
[data-testid="stCode"], [data-testid="stCode"] pre, .stApp code { background: var(--mc-field) !important; color: var(--mc-ink) !important; }

/* MediCycle's own pieces mostly follow the variables above */
.mc-hero h1 { background: linear-gradient(90deg, #A8DDEA, #6CCBDF 50%, #86E3C9) !important;
  -webkit-background-clip: text !important; background-clip: text !important; color: transparent !important; }
.stApp .mc-hero p, .stApp .mc-section p, .stApp .mc-step p, .stApp .mc-dark p, .stApp .mc-strip span,
.stApp .mc-facts span, .stApp .mc-exp-top span, .stApp .mc-exp-note { color: var(--mc-muted); }
.stApp .mc-hero h1 * { color: transparent; }
.mc-orb.a, .mc-orb.b { opacity: .12; }
.mc-tile.teal { background: #14393A; } .mc-tile.teal .num { color: #86E3C9; }
.mc-step { background: var(--mc-box); } .stApp .mc-step .n { color: #fff; background: #226A7E; }
.mc-dark { background: linear-gradient(160deg, #17405A, #171B1F 65%); border: 1px solid var(--mc-line); }
.st-key-donation_card { background: var(--mc-box); box-shadow: none; }
.mc-card-head { background: linear-gradient(135deg, #17405A, #226A7E 70%, #24745F); }
.stApp .mc-card-head span { color: #fff; opacity: .9; } .mc-card-head small { opacity: .9; }
.mc-card-body { color: #D7DCE1; }
.stApp .mc-chip { background: #343C44; color: var(--mc-ink); }
.stApp .mc-chip.teal { background: #14393A; color: #86E3C9; } .stApp .mc-chip.warn { background: #433416; color: #FFD08A; }
.stApp .mc-chip.danger { background: #4A2224; color: #FFB3B3; } .stApp .mc-chip.dark { background: #E8ECEF; color: #14181C; }
.mc-exp.warn { background: #3B2E14; } .mc-exp.danger { background: #431E20; }
.mc-exp-bar { background: rgba(255,255,255,.18); }
.mc-stepper .st { color: #A3ACB5; } .mc-stepper .dot { background: #343C44; color: var(--mc-ink); }
.mc-stepper .st.done .dot { background: #23758A; color: #fff; } .mc-stepper .bar { background: #3A424B; }
.mc-footer { color: #A3ACB5; }
</style>
"""


def inject(dark=False):
    st.html(CSS + MOTION_CSS + (DARK_CSS if dark else ""))
