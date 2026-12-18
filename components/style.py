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
.mc-role h4 { margin: 0 0 4px; } .mc-role p { margin: 0; color: var(--mc-muted); font-size: 14px; }
</style>
"""


DARK_CSS = """
<style>
:root {
  --mc-ink: #F5F5F7; --mc-muted: #A1A1A6; --mc-teal: #5CC5DA; --mc-navy: #9AD7E6;
  --mc-mint: #0F2A2A; --mc-soft: #1C1C1E; --mc-line: #2C2C2E; --mc-danger: #FF6B6B;
}
.stApp, [data-testid="stAppViewContainer"], [data-testid="stHeader"], [data-testid="stMain"],
[data-testid="stBottomBlockContainer"] { background: #000 !important; color: #F5F5F7; }
.stApp p, .stApp li, .stApp label, .stApp span, .stApp h1, .stApp h2, .stApp h3, .stApp h4, .stApp h5,
[data-testid="stMarkdownContainer"], [data-testid="stCaptionContainer"], [data-testid="stWidgetLabel"] * {
  color: #F5F5F7; }
[data-testid="stCaptionContainer"], [data-testid="stCaptionContainer"] * { color: #A1A1A6 !important; }
header[data-testid="stHeader"] a, [data-testid="stTopNavLinkContainer"] a span,
[data-testid="stNavSectionHeader"], [data-testid="stTopNavLink"] span { color: #F5F5F7 !important; }
[data-baseweb="input"], [data-baseweb="base-input"], [data-baseweb="textarea"], [data-baseweb="select"] > div,
[data-testid="stNumberInputContainer"], .stTextInput input, .stTextArea textarea, .stNumberInput input {
  background: #1C1C1E !important; color: #F5F5F7 !important; border-color: #3A3A3C !important; }
input::placeholder, textarea::placeholder { color: #8E8E93 !important; }
[data-baseweb="popover"] ul, [data-baseweb="popover"] li, [data-baseweb="menu"] { background: #1C1C1E !important;
  color: #F5F5F7 !important; }
[data-baseweb="popover"] li:hover { background: #2C2C2E !important; }
[data-testid="stNumberInputStepDown"], [data-testid="stNumberInputStepUp"] { background: #2C2C2E !important;
  color: #F5F5F7 !important; }
.stButton > button:not([kind="primary"]), [data-testid="stFormSubmitButton"] > button:not([kind="primaryFormSubmit"]),
[data-testid="stLinkButton"] a, [data-testid="stPopover"] button {
  background: #1C1C1E !important; color: #F5F5F7 !important; border-color: #3A3A3C !important; }
.stButton > button[kind="tertiary"] { background: transparent !important; color: #5CC5DA !important; }
div[data-testid="stVerticalBlockBorderWrapper"], [data-testid="stForm"], [data-testid="stExpander"] details {
  border-color: #2C2C2E !important; background: #0B0B0C; }
[data-testid="stExpander"] summary, [data-testid="stExpander"] summary * { color: #F5F5F7 !important; }
.stTabs [data-baseweb="tab-list"] { background: #1C1C1E !important; }
.stTabs [data-baseweb="tab"] { color: #F5F5F7 !important; }
.stTabs [aria-selected="true"] { background: #2C2C2E !important; color: #5CC5DA !important; }
div[role="radiogroup"] label { background: #1C1C1E !important; }
div[role="radiogroup"] label:has(input:checked) { background: #F5F5F7 !important; }
div[role="radiogroup"] label:has(input:checked) * { color: #000 !important; }
[data-testid="stFileUploaderDropzone"] { background: #1C1C1E !important; border-color: #3A3A3C !important; }
[data-testid="stFileUploaderDropzone"] * { color: #F5F5F7 !important; }
[data-testid="stDataFrame"], [data-testid="stArrowVegaLiteChart"], [data-testid="stVegaLiteChart"] {
  filter: invert(.92) hue-rotate(180deg); }
[data-testid="stCode"] pre, code { background: #1C1C1E !important; color: #F5F5F7 !important; }
.mc-strip span { background: #1C1C1E !important; color: #A1A1A6 !important; }
.mc-strip b { color: #F5F5F7 !important; }
.mc-hero h1, .mc-hero h1 * { background: linear-gradient(90deg, #9AD7E6, #5CC5DA 50%, #7FE0C4) !important;
  -webkit-background-clip: text !important; background-clip: text !important; color: transparent !important; }
.mc-hero p, .mc-section p { color: #A1A1A6 !important; }
.mc-orb.a, .mc-orb.b { opacity: .25; }
.mc-tile { background: #1C1C1E !important; } .mc-tile.teal { background: #0F2A2A !important; }
.mc-tile .num { color: #F5F5F7 !important; } .mc-tile.teal .num { color: #7FE0C4 !important; }
.mc-step { background: #0B0B0C !important; border-color: #2C2C2E !important; }
.mc-mini { background: #1C1C1E !important; }
.mc-dark { background: linear-gradient(160deg, #10324A, #050505 60%) !important; border: 1px solid #2C2C2E; }
.st-key-donation_card { background: #0B0B0C !important; border-color: #2C2C2E !important; }
.mc-chip { background: #2C2C2E; color: #F5F5F7; }
.mc-chip.teal { background: #0F2A2A; color: #7FE0C4; } .mc-chip.warn { background: #3A2A10; color: #F2C27A; }
.mc-chip.danger { background: #3A1515; color: #FF9B9B; } .mc-chip.dark { background: #F5F5F7; color: #000; }
.mc-exp { background: #0F2A2A; } .mc-exp.warn { background: #3A2A10; } .mc-exp.danger { background: #3A1515; }
.mc-exp-bar { background: rgba(255,255,255,.12); }
.mc-stepper .st { color: #8E8E93; } .mc-stepper .st.done { color: #F5F5F7; }
.mc-stepper .dot { background: #2C2C2E; color: #F5F5F7; } .mc-stepper .bar { background: #2C2C2E; }
.mc-footer { color: #6E6E73 !important; border-color: #2C2C2E !important; }
[data-testid="stAlert"] { background: #1C1C1E !important; }
.mc-card-body { color: #D1D1D6 !important; }
/* Streamlit 1.5x+ selectboxes (react-aria) */
.react-aria-ComboBox [role="group"], .react-aria-ComboBox input, [data-testid="stSelectbox"] [role="group"],
[data-testid="stMultiSelect"] [role="group"] { background: #1C1C1E !important; color: #F5F5F7 !important;
  border-color: #3A3A3C !important; }
[role="listbox"], [role="listbox"] [role="option"] { background: #1C1C1E !important; color: #F5F5F7 !important; }
[role="listbox"] [role="option"]:hover, [role="listbox"] [role="option"][data-focused] { background: #2C2C2E !important; }
.stButton > button[kind="primary"], [data-testid="stFormSubmitButton"] > button[kind="primaryFormSubmit"] {
  background: linear-gradient(135deg, #216477, #2E8C7A) !important; color: #FFFFFF !important; }
.stButton > button[kind="primary"] p, [data-testid="stFormSubmitButton"] > button[kind="primaryFormSubmit"] p { color: #FFFFFF !important; }
</style>
"""


def inject(dark=False):
    st.html(CSS + (DARK_CSS if dark else ""))
