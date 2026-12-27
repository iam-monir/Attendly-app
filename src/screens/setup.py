import streamlit as st

from src.database import db
from src.services import state
from src.services.state import PRESETS
from src.ui.brand import wordmark
from src.ui.kit import card, esc, footer, show

BLURB = {"School": "", "College": "", "University": "", "Polytechnic": "", "Madrasa": "", "Coaching centre": "",
         "Training institute": "", "Custom": "Define your own terms"}


def setup_screen():
    show(f'<div style="display:flex;justify-content:space-between;align-items:center;padding-bottom:14px;border-bottom:1px solid #E7E4DC">'
         f'{wordmark(dark_text=True)}<span class="pill tn">Institution setup</span></div>')
    chosen = st.session_state.setdefault("setup_type", "College")
    left, right = st.columns([1.5, 1], gap="large")
    with left:
        show('<div class="at-eyebrow" style="margin-top:18px">Institution setup</div>'
             '<h1 style="margin:6px 0">What kind of institution are you?</h1>'
             '<div class="at-muted" style="margin-bottom:14px">Attendly adapts its wording, groups and reports to match. You can change every term later.</div>')
        cols = st.columns(2)
        for i, (name, terms) in enumerate(PRESETS.items()):
            with cols[i % 2], card(f"type_{name}"):
                sel = name == chosen
                show(f'<h3 style="margin:0">{esc(name)}</h3><div class="at-muted">{esc(BLURB[name] or " · ".join(terms))}</div>')
                if st.button("Selected" if sel else "Select", key=f"type_{name}", type="primary" if sel else "secondary", width="stretch"):
                    st.session_state.setup_type = name
                    for k in ("setup_cls", "setup_grp", "setup_per"):
                        st.session_state.pop(k, None)
                    st.rerun()
    c, g, p = PRESETS[chosen]
    with right, card("setup_form"):
        st.markdown("### Your wording")
        cls = st.text_input("We take attendance for", c, key=f"setup_cls_{chosen}")
        grp = st.text_input("Groups are called", g, key=f"setup_grp_{chosen}")
        per = st.text_input("Terms are called", p, key=f"setup_per_{chosen}")
        st.markdown("### Attendance policy")
        minimum = st.slider("Minimum attendance (%)", 50, 100, 75)
        st.markdown("**Check-in methods**")
        face = st.checkbox("Face scan from a class photo", True)
        voice = st.checkbox("Voice roll call", True)
        manual = st.checkbox("Manual entry by teacher", True)
        st.checkbox("QR code check-in (coming soon)", False, disabled=True)
        st.markdown("### Institution and administrator")
        name = st.text_input("Institution name", placeholder="Greenfield College")
        admin_name = st.text_input("Your full name")
        username = st.text_input("Admin username")
        pw = st.text_input("Admin password", type="password")
        if st.button("Create institution", type="primary", width="stretch"):
            if not (name.strip() and admin_name.strip() and username.strip() and cls.strip() and grp.strip() and per.strip()):
                st.error("Please fill in the institution, wording and administrator fields.")
            elif len(pw) < 6:
                st.error("Password must be at least 6 characters.")
            elif not (face or voice or manual):
                st.error("Enable at least one check-in method.")
            else:
                inst = db.create_institution(name.strip(), chosen, cls.strip(), grp.strip(), per.strip(), minimum,
                                             {"face": face, "voice": voice, "manual": manual})
                admin = db.create_admin(inst["institution_id"], username.strip(), pw, admin_name.strip())
                state.sign_in("admin", admin, inst)
                st.session_state.show_invite = True
                st.rerun()
        if st.button("Back to sign in", type="tertiary"):
            st.session_state.auth_view = "signin"
            st.rerun()
    footer()
