import streamlit as st

CSS = """
@import url('https://fonts.googleapis.com/css2?family=Manrope:wght@600;700;800&family=Inter:wght@400;500;600&display=swap');
html, body, .stApp, p, li, label, input, textarea, span { font-family: Inter, sans-serif; }
.stApp { background: #F6F5F1; color: #16151A; }
[data-testid="stToolbar"], #MainMenu, footer { visibility: hidden; }
[data-testid="stHeader"] { background: transparent; }
.block-container { padding: 1.6rem 2.4rem 3rem !important; max-width: 1240px; }
h1, h2, h3, h4 { font-family: Manrope, sans-serif !important; letter-spacing: -.02em; font-weight: 800 !important; color: #16151A; }
h1 { font-size: 2.1rem !important; } h2 { font-size: 1.5rem !important; } h3 { font-size: 1.15rem !important; }

/* sidebar */
[data-testid="stSidebar"] { background: #15131F; }
[data-testid="stSidebar"] * { color: #B7B4C7; }
[data-testid="stSidebar"] .stButton > button {
  justify-content: flex-start; background: transparent !important; border: 0 !important; box-shadow: none !important;
  border-radius: 10px !important; padding: .62rem .8rem !important; font-weight: 500 !important; color: #B7B4C7 !important; }
[data-testid="stSidebar"] .stButton > button:hover { background: #211E33 !important; color: #fff !important; transform: none; }
[data-testid="stSidebar"] .stButton > button[kind="primary"], [data-testid="stSidebar"] .stButton > button[data-testid="stBaseButton-primary"] {
  background: #2A2640 !important; color: #fff !important; }
[data-testid="stSidebar"] .stButton > button p { color: inherit !important; }
[data-testid="stSidebar"] .stButton > button > div { justify-content: flex-start !important; width: 100%; }
[data-testid="stSidebar"] hr { border-color: #2A2640 !important; }

/* buttons */
.stButton > button, .stDownloadButton > button, [data-testid="stFormSubmitButton"] > button {
  border-radius: 12px !important; font-weight: 600 !important; min-height: 2.75rem; transition: transform .15s, box-shadow .15s, background .15s !important; }
button p { color: inherit !important; font-weight: 600; }
.main button[kind="primary"], .main button[data-testid="stBaseButton-primary"], [data-testid="stFormSubmitButton"] button[kind="primaryFormSubmit"] {
  background: #5B4EF0 !important; color: #fff !important; border: 1.5px solid #5B4EF0 !important; }
.main button[kind="primary"]:hover, .main button[data-testid="stBaseButton-primary"]:hover { background: #4A3FD6 !important; transform: translateY(-1px); box-shadow: 0 8px 18px rgba(91,78,240,.28); }
.main button[kind="secondary"], .main button[data-testid="stBaseButton-secondary"] { background: #fff !important; color: #16151A !important; border: 1.5px solid #CFCBDD !important; }
.main button[kind="secondary"]:hover, .main button[data-testid="stBaseButton-secondary"]:hover { border-color: #5B4EF0 !important; color: #4338CA !important; transform: translateY(-1px); }
.main button[kind="tertiary"], .main button[data-testid="stBaseButton-tertiary"] { background: transparent !important; color: #4338CA !important; border: 0 !important; }
button:disabled { opacity: .45 !important; }

/* inputs */
div[data-baseweb="input"] > div, div[data-baseweb="select"] > div, div[data-baseweb="textarea"] {
  border-radius: 12px !important; border: 1.5px solid #CFCBDD !important; background: #fff !important; }
div[data-baseweb="input"]:focus-within > div, div[data-baseweb="select"]:focus-within > div { border-color: #5B4EF0 !important; box-shadow: 0 0 0 3px rgba(91,78,240,.18) !important; }
[data-testid="stWidgetLabel"] p { font-weight: 600; }
[data-testid="stSegmentedControl"] button { border-radius: 10px !important; }

/* cards and containers */
[class*="st-key-card_"] { background: #fff !important; border-radius: 16px !important; border: 1px solid #E7E4DC !important; }
[data-testid="stVerticalBlockBorderWrapper"] { background: #fff; border: 1px solid #E7E4DC !important; border-radius: 16px !important; }
[data-testid="stAlert"] { border-radius: 12px !important; }
div[role="dialog"] { border-radius: 20px !important; }
[data-testid="stDataFrame"], [data-testid="stDataEditor"] { border: 1px solid #E7E4DC; border-radius: 14px; overflow: hidden; }

/* reusable pieces */
.at-card { background: #fff; border: 1px solid #E7E4DC; border-radius: 16px; padding: 20px 22px; }
.at-muted { color: #63606E; font-size: 13px; }
.at-eyebrow { font-size: 12px; font-weight: 700; letter-spacing: .08em; text-transform: uppercase; color: #4338CA; }
.at-grid { display: grid; gap: 18px; grid-template-columns: repeat(auto-fit, minmax(210px, 1fr)); margin-bottom: 18px; }
.at-stat .v { font: 800 32px Manrope, sans-serif; margin: 4px 0 2px; }
.at-row { display: flex; align-items: center; gap: 14px; padding: 12px 0; border-top: 1px solid #EFECE6; }
.at-row:first-of-type { border-top: 0; }
.at-av { width: 36px; height: 36px; border-radius: 50%; background: #EEECFD; color: #4338CA; display: grid; place-items: center; font: 700 12px Manrope, sans-serif; flex: none; }
.at-bar { height: 8px; border-radius: 99px; background: #ECE9F5; overflow: hidden; } .at-bar i { display: block; height: 100%; background: #5B4EF0; }
.at-ring { border-radius: 50%; display: grid; place-items: center; flex: none; }
.at-ring span { border-radius: 50%; background: #fff; display: grid; place-items: center; font: 800 18px Manrope, sans-serif; }
.pill { display: inline-block; font-size: 12px; font-weight: 600; padding: 3px 10px; border-radius: 999px; white-space: nowrap; }
.pill.ok { background: #E3F5E9; color: #116B34; } .pill.no { background: #FDE7EC; color: #A5103A; }
.pill.wr { background: #FDF0DC; color: #8A4A06; } .pill.tn { background: #EEECFD; color: #4338CA; }
.at-panel { background: #15131F; color: #B7B4C7; border-radius: 22px; padding: 40px 38px; min-height: 620px; display: flex; flex-direction: column; justify-content: space-between; }
.at-panel h1 { color: #fff !important; font-size: 2.6rem !important; line-height: 1.08 !important; margin: 0 0 24px; }
.at-panel .b { display: flex; align-items: center; gap: 12px; margin-bottom: 14px; }
.at-panel .b i { width: 28px; height: 28px; border-radius: 50%; background: #2A2640; color: #C8F25C; display: grid; place-items: center; font-style: normal; font-weight: 800; }
.at-footer { margin: 2rem 0 .5rem; text-align: center; font-size: .85rem; color: #63606E; line-height: 1.7; }
.at-footer a { color: inherit !important; text-decoration: underline; text-underline-offset: 3px; } .at-footer small { display: block; opacity: .8; }

/* your photos in the sign-in panel (the height of the row is --h) */
.at-photos { --h: 110px; display: flex; align-items: center; gap: 14px; margin-top: 22px; }
.at-photos img { max-width: none !important; object-fit: cover !important; display: block; }
.at-me { width: var(--h) !important; height: var(--h) !important; border-radius: 50%; border: 3px solid #C8F25C; flex: none; }
.at-group { flex: 1; min-width: 0; width: 100% !important; height: var(--h) !important; border-radius: 14px; border: 2px solid #2A2640; }
"""


def inject_css():
    st.markdown(f"<style>{CSS}</style>", unsafe_allow_html=True)
