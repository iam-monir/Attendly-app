"""Small HTML builders for the design's cards, pills, rings and bars. Output is always one line."""
import html

import streamlit as st

from src.ui.brand import CREDIT, GITHUB_URL, OWNER, PORTFOLIO_URL


def esc(x):
    return html.escape(str(x))


def card(key):
    """A white bordered container (styled through the st-key-card_ class)."""
    return st.container(border=True, key=f"card_{key}")


def show(markup):
    st.markdown(markup, unsafe_allow_html=True)


def pill(text, kind="tn"):
    return f'<span class="pill {kind}">{esc(text)}</span>'


def avatar(name):
    initials = "".join(w[0] for w in str(name).split()[:2]).upper() or "?"
    return f'<span class="at-av">{esc(initials)}</span>'


def bar(p, warn=False):
    return f'<div class="at-bar"><i style="width:{max(0, min(100, p))}%;{"background:#D97706;" if warn else ""}"></i></div>'


def ring(p, size=84, warn=False):
    color, inner, fs = ("#E11D48" if warn else "#5B4EF0"), size - 20, (34 if size >= 120 else 18)
    return (f'<div class="at-ring" style="width:{size}px;height:{size}px;background:conic-gradient({color} 0 {p}%,#ECE9F5 0)">'
            f'<span style="width:{inner}px;height:{inner}px;font-size:{fs}px">{p}%</span></div>')


def stat(label, value, sub=""):
    return f'<div class="at-card at-stat"><div class="at-muted">{esc(label)}</div><div class="v">{esc(value)}</div><div class="at-muted">{esc(sub)}</div></div>'


def stats_row(items):
    show('<div class="at-grid">' + "".join(stat(*i) for i in items) + "</div>")


def list_card(title, rows):
    """rows: list of (left_html, middle_html, right_html)."""
    body = "".join(f'<div class="at-row">{l}<div style="flex:1;min-width:0">{m}</div>{r}</div>' for l, m, r in rows)
    if not rows:
        body = '<div class="at-muted" style="padding:10px 0">Nothing to show yet.</div>'
    show(f'<div class="at-card" style="padding:8px 24px 12px"><h3 style="padding:14px 0 6px;margin:0">{esc(title)}</h3>{body}</div>')


def page_title(eyebrow, title):
    show(f'<div class="at-muted">{esc(eyebrow)}</div><h1 style="margin:0 0 .6rem">{esc(title)}</h1>')


# Put ONLY test-institution accounts here: everyone can see these
TEST_INSTITUTION = "Dinajpur Polytechnic Institute"
TEST_ACCOUNTS = [
    ("Teacher", "rabbysir", "rabbysir123"),
    ("Student", "moniruzzaman", "12345678"),
    ("Admin", "monir", "monir123"),
]


def test_accounts():
    show("""<style>
    .st-key-test_accounts {background:#FFFBEB; border:1.5px solid #F5B301; border-radius:12px;
        padding:12px 16px; margin:18px auto 0; max-width:580px; gap:6px}
    .st-key-test_accounts pre {padding:6px 36px 6px 10px !important}
    .st-key-test_accounts code {font-size:15px; font-weight:700}
    .st-key-test_accounts [data-testid="stCode"] * {opacity:1 !important; visibility:visible !important}
    </style>""")
    with st.container(key="test_accounts"):
        st.markdown("**🔑 Test accounts**")
        st.caption(f"Select {TEST_INSTITUTION} and your role, then copy and sign in.")
        for role, username, password in TEST_ACCOUNTS:
            c1, c2, c3 = st.columns([1, 2, 2], vertical_alignment="center")
            c1.markdown(f"**{role}**")
            c2.code(username, language=None)
            c3.code(password, language=None)


def footer():
    if not st.session_state.get("user"):  # only before sign-in
        test_accounts()
    show(f'<div class="at-footer">Designed and built by <b>{esc(OWNER)}</b> · <a href="{PORTFOLIO_URL}" target="_blank">Portfolio</a> · '
         f'<a href="{GITHUB_URL}" target="_blank">GitHub</a></div>')


def empty(title, text):
    show(f'<div class="at-card" style="text-align:center;padding:36px"><h3 style="margin:0 0 6px">{esc(title)}</h3><div class="at-muted">{esc(text)}</div></div>')
