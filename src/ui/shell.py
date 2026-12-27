import streamlit as st

from src.services import state
from src.ui.brand import wordmark
from src.ui.kit import avatar, esc, show

NAV = {
    "admin": [("overview", "Overview", ":material/grid_view:"), ("classes", "{cls_p}", ":material/menu_book:"),
              ("teachers", "Teachers", ":material/groups:"), ("students", "Students", ":material/school:"),
              ("reports", "Reports", ":material/bar_chart:"), ("settings", "Settings", ":material/settings:")],
    "teacher": [("overview", "Overview", ":material/grid_view:"), ("classes", "{cls_p}", ":material/menu_book:"),
                ("attendance", "Take attendance", ":material/photo_camera:"), ("reports", "Records", ":material/history:")],
    "student": [("overview", "Overview", ":material/grid_view:"), ("classes", "My {cls_p}", ":material/menu_book:"),
                ("history", "Attendance history", ":material/history:"), ("profile", "Face profile", ":material/face:")],
}


def sidebar():
    u, inst, t = state.user(), state.inst(), state.terms()
    with st.sidebar:
        show(f'<div style="padding:6px 8px 14px">{wordmark()}</div>')
        show(f'<div style="background:#211E33;border-radius:12px;padding:10px 12px;margin-bottom:12px;display:flex;align-items:center;gap:10px">'
             f'<span class="at-av" style="background:#5B4EF0;color:#fff;border-radius:10px">{esc(inst.get("name", "?")[:2].upper())}</span>'
             f'<div style="min-width:0"><div style="font-weight:600;font-size:14px;color:#fff">{esc(inst.get("name", ""))}</div>'
             f'<div style="font-size:12px">{esc(inst.get("type", ""))}</div></div></div>')
        for key, label, icon in NAV[u["role"]]:
            active = st.session_state.get("page") == key
            if st.button(label.format(**t), key=f"nav_{key}", icon=icon, width="stretch", type="primary" if active else "tertiary"):
                st.session_state.page = key
                st.rerun()
        st.divider()
        show(f'<div style="display:flex;align-items:center;gap:10px;color:#fff">{avatar(u["name"])}'
             f'<div><div style="font-weight:600">{esc(u["name"])}</div><div style="font-size:12px;color:#B7B4C7">{u["role"].title()}</div></div></div>')
        if st.button("Sign out", icon=":material/logout:", width="stretch", type="tertiary", key="signout"):
            state.sign_out()
            st.rerun()
