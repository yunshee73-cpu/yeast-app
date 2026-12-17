import streamlit as st
from pathlib import Path

st.set_page_config(page_title="효모 생장 측정 도구", page_icon="🧫",
                   layout="centered", initial_sidebar_state="collapsed")

st.markdown("""<style>
 header[data-testid="stHeader"]{background:#0F6B5C}
 header[data-testid="stHeader"] *{color:#fff !important}
 [data-testid="stTopNavLink"]{color:#cfe3de !important}
 [data-testid="stTopNavLink"][aria-current="page"]{color:#fff !important;font-weight:600}
 .stApp{background:#F5F6F2}
 .block-container{padding-top:2.4rem}
</style>""", unsafe_allow_html=True)

BASE = Path(__file__).parent


def make_page(file, title, icon, url, default=False):
    path = BASE / "app_pages" / file
    if not path.exists():
        def ph(t=title):
            st.title(t)
            st.info("준비 중인 화면입니다.")
        return st.Page(ph, title=title, icon=icon, url_path=url, default=default)
    return st.Page(str(path), title=title, icon=icon, url_path=url, default=default)


pages = {
    "home":    make_page("home.py",    "홈",          ":material/home:",              "home", default=True),
    "design":  make_page("design.py",  "실험 설계",   ":material/event_note:",        "design"),
    "device":  make_page("device.py",  "장치 만들기", ":material/build:",             "device"),
    "entry":   make_page("entry.py",   "측정 입력",   ":material/edit_note:",         "entry"),
    "data":    make_page("data.py",    "실험 데이터", ":material/insights:",          "data"),
    "growth":  make_page("growth.py",  "성장곡선",    ":material/show_chart:",        "growth"),
    "compare": make_page("compare.py", "조건 비교",   ":material/stacked_line_chart:", "compare"),
    "records": make_page("records.py", "실험 기록",   ":material/folder_open:",       "records"),
}
st.session_state["pages"] = pages
st.navigation(list(pages.values()), position="top").run()
