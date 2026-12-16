import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))   # 바깥의 utils.py를 찾기 위해

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from utils import GLUCOSE_COLORS, load_main, page_style, style_fig

page_style()
st.markdown('<div class="crumb">홈 › AI는 이렇게 만들었습니다</div>', unsafe_allow_html=True)
st.title("② 실험 방법과 측정값")
st.caption("AI를 학습시키려고 2026년 12월 16일에 한 실험입니다. 여기 있는 값은 실제로 측정한 결과입니다.")

d = load_main()

# ── 1. 실험 방법 ──────────────────────────────────────────
st.markdown("##### 실험 방법")
c1, c2 = st.columns([1, 1], gap="large")
with c1:
    cond = pd.DataFrame([
        ("배양액", "증류수 100 mL"),
        ("효모", "건조효모 0.3 g (비커마다 같은 양)"),
        ("포도당", "0 g · 2 g · 4 g, 조건마다 비커 2개씩 (총 6개)"),
        ("온도", "실온 (측정값 21~24 ℃)"),
        ("시작", "12:30에 효모를 넣고 바로 뚜껑을 닫음"),
        ("측정", "13:00부터 약 1시간 간격으로 6번 (마지막 17:30)"),
        ("가스", "비커마다 MQ-135, 뚜껑을 닫은 채로 측정"),
        ("OD", "분광광도계 600 nm, 포도당 조건마다 1번씩"),
    ], columns=["항목", "내용"])
    st.dataframe(cond, hide_index=True, use_container_width=True)
with c2:
    st.markdown("""<div class="explain">
<b>왜 이렇게 쟀나요?</b><br>
가스는 뚜껑을 닫아야 쌓이고, OD는 시료를 떠야 잴 수 있습니다. 그래서 뚜껑을 열지 않고 가스를 재면서,
같은 조건에서 따로 뜬 시료로 OD를 쟀습니다.<br><br>
<b>남은 아쉬움</b><br>
OD는 포도당 조건마다 한 번씩만 쟀습니다. 그래서 비커 1·2처럼 조건이 같은 두 비커는 OD 값이 같습니다.
비커마다 따로 쟀다면 같은 조건에서도 얼마나 다르게 자라는지 볼 수 있었을 거입니다.
</div>""", unsafe_allow_html=True)

# ── 2. 측정값 ─────────────────────────────────────────────
st.markdown("##### 측정값")
st.caption("경과시간은 효모를 넣은 12:30을 0시간으로 한 시간입니다. 마지막 측정(17:30)은 OD를 재지 못했습니다.")

tab1, tab2, tab3 = st.tabs(["OD (성장)", "가스값", "전체 표"])

with tab1:
    od = d.dropna(subset=["OD"]).groupby(["포도당_g", "경과시간_h"], as_index=False)["OD"].first()
    fig = go.Figure()
    for g, x in od.groupby("포도당_g"):
        fig.add_scatter(x=x["경과시간_h"], y=x["OD"], mode="markers+lines", name=f"포도당 {g:g} g",
                        line=dict(color=GLUCOSE_COLORS[g], width=3), marker=dict(size=9))
    st.plotly_chart(style_fig(fig, ytitle="OD (600 nm)"), use_container_width=True)
    st.caption("포도당을 넣은 비커가 0 g보다 더 많이 자랐습니다. 마지막 측정(4.5시간)에서 OD가 조금 줄었는데, "
               "성장이 멈춘 뒤의 측정 흔들림으로 보입니다.")

with tab2:
    fig = go.Figure()
    for b, x in d.groupby("비커"):
        g = x["포도당_g"].iloc[0]
        fig.add_scatter(x=x["경과시간_h"], y=x["가스값"], mode="markers+lines", name=f"비커 {b} ({g:g} g)",
                        line=dict(color=GLUCOSE_COLORS[g], width=2, dash="solid" if b % 2 else "dot"),
                        marker=dict(size=7))
    st.plotly_chart(style_fig(fig, ytitle="가스값 (MQ-135, 0~1023)"), use_container_width=True)
    st.caption("뚜껑을 닫아 뒀으니 가스값은 계속 올라가야 하는데, 여러 비커에서 오르내렸습니다. "
               "포도당 4 g인 비커 5만 260에서 822까지 꾸준히 올랐습니다. 이 점이 AI 학습에서 문제가 됐습니다 "
               "(④ AI 학습 참고).")

with tab3:
    show = d.rename(columns={"경과시간_h": "경과시간 (h)", "포도당_g": "포도당 (g)", "온도_C": "온도 (℃)"})
    st.dataframe(show, hide_index=True, use_container_width=True, height=430)
    st.caption("비커 5의 4시간째 온도 58.8 ℃는 센서 오류로 보입니다. 나머지는 21~24 ℃였습니다.")
