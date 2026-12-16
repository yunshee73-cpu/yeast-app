import sys
from pathlib import Path

import streamlit as st

# app_pages 안의 화면들이 바깥의 utils.py를 찾을 수 있게 해요 (인터넷에 올렸을 때 필요)
BASE_DIR = Path(__file__).parent
if str(BASE_DIR) not in sys.path:
    sys.path.insert(0, str(BASE_DIR))
# ── 1. 웹사이트 기본 설정 ──────────────────────────────
st.set_page_config(page_title="효모실험실", page_icon="🧫", layout="wide")

# ── 2. 공통 디자인 (글꼴, 위쪽 메뉴바 색, 최대 폭) ─────────
st.markdown("""
<style>
@import url('https://cdn.jsdelivr.net/gh/orioncactus/pretendard@v1.3.9/dist/web/static/pretendard.min.css');
header[data-testid="stHeader"] { background: #15201C; }
[data-testid="stTopNavLink"] p { color: #C9D4CF; font-weight: 500; }
[data-testid="stTopNavLink"] [data-testid="stIconMaterial"] { color: #8FA39B; }
[data-testid="stTopNavLink"]:hover { background: #22302B; }
[data-testid="stTopNavLink"][aria-current="page"] { background: #0F6B5C; }
[data-testid="stTopNavLink"][aria-current="page"] p,
[data-testid="stTopNavLink"][aria-current="page"] [data-testid="stIconMaterial"] { color: #FFFFFF; font-weight: 700; }
.block-container { max-width: 1180px; padding-top: 4.5rem; }
[data-testid="stExpandSidebarButton"] [data-testid="stIconMaterial"] { color: #FFFFFF; }
[data-testid="stPageLink"] p { color: #0F6B5C; font-weight: 600; }
</style>
""", unsafe_allow_html=True)

# ── 3. 메뉴 만들기 ─────────────────────────────────────
# app_pages 폴더에 파일이 있으면 그 화면을, 아직 없으면 '준비 중' 화면을 보여 줘요.
BASE = Path(__file__).parent

def coming_soon(title):
    def page():
        st.title(title)
        st.info("이 화면은 준비 중이에요. 곧 만들어질 거예요.")
    return page

def make_page(file, title, icon, slug, default=False):
    path = BASE / "app_pages" / file
    if path.exists():
        return st.Page(path, title=title, icon=icon, url_path=slug, default=default)
    return st.Page(coming_soon(title), title=title, icon=icon, url_path=slug, default=default)

pages = {
    "home":       make_page("home.py",       "홈",                ":material/home:",          "home", default=True),
    "ai":         make_page("ai.py",         "AI 성장곡선 예측",   ":material/neurology:",     "ai"),
    "device":     make_page("device.py",     "① 측정 장치",        ":material/build:",         "device"),
    "experiment": make_page("experiment.py", "② 실험 방법과 측정값", ":material/science:",      "experiment"),
    "growth":     make_page("growth.py",     "③ 성장곡선 분석",    ":material/show_chart:",    "growth"),
    "model":      make_page("model.py",      "④ AI 학습",          ":material/model_training:", "model"),
    "guide":      make_page("guide.py",      "용어 · 질문",        ":material/help:",          "guide"),
}
st.session_state["pages"] = pages   # 다른 화면에서 메뉴로 이동할 때 써요

pg = st.navigation([pages["home"], pages["ai"], pages["device"], pages["experiment"],
                    pages["growth"], pages["model"], pages["guide"]], position="top")
pg.run()
