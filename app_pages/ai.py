import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))   # 바깥의 utils.py를 찾기 위해

import json
from pathlib import Path

import numpy as np
import plotly.graph_objects as go
import streamlit as st

from utils import COLORS, GLUCOSE_COLORS, main_points, page_style, style_fig

page_style()
st.markdown('<div class="crumb">홈 › AI 성장곡선 예측</div>', unsafe_allow_html=True)
st.title("AI 성장곡선 예측")
st.caption("포도당 양을 넣으면, 효모가 시간에 따라 얼마나 자랄지 예측합니다. 분광광도계도 센서도 필요 없습니다.")

MODEL_PATH = Path(__file__).parent.parent / "yeast_model.json"


@st.cache_data
def load_model(mtime):
    return json.loads(MODEL_PATH.read_text(encoding="utf-8"))


M = load_model(MODEL_PATH.stat().st_mtime)
T_MEAS = float(M.get("t_measured", 4.0))
G_LO, G_HI = M["range"]["glucose"]
RMSE = M.get("rmse", {}).get("model1", {})


def predict(g):
    coef = np.array(M["model1"]["coef"], dtype=float)
    y = coef @ np.array([g], dtype=float) + np.array(M["model1"]["intercept"], dtype=float)
    return [max(float(v), 0.0) for v in y]


def gompertz(t, A, mu, lam):
    if A <= 1e-6 or mu <= 1e-9:
        return np.zeros_like(t)
    return A * np.exp(-np.exp(mu * np.e / A * (lam - t) + 1))


left, right = st.columns([1, 1.7], gap="large")

with left:
    with st.container(border=True):
        st.markdown("**포도당 양을 정합니다**")
        st.caption("증류수 100 mL에 건조효모 0.3 g을 넣었을 때 기준입니다.")
        glucose = st.slider("포도당 (g / 증류수 100 mL)", 0.0, 6.0, 2.0, 0.5)
        st.caption(f"AI가 배운 범위: {G_LO:g} ~ {G_HI:g} g")

    A, mu, lam = predict(glucose)
    with st.container(border=True):
        st.markdown("**예측한 숫자 3개**")
        st.metric("최대 성장량 A", f"{A:.2f}", help="OD가 처음보다 최대 얼마나 늘어나는지")
        st.metric("최대 성장 속도 μm", f"{mu:.2f}", help="가장 빠르게 자랄 때 1시간에 늘어나는 OD")
        st.metric("지연기 λ", f"{lam:.2f} h", help="효모가 적응하느라 거의 자라지 않는 처음 시간")

with right:
    if not (G_LO <= glucose <= G_HI):
        st.warning(f"포도당 {glucose:g} g은 AI가 배운 범위({G_LO:g}~{G_HI:g} g) 밖입니다. "
                   "배우지 않은 조건이라 예측을 믿기 어렵습니다.")
    if RMSE:
        st.info(f"이 예측의 평균 오차는 최대 성장량 기준 약 ±{RMSE['A']:.2f}입니다. "
                "학습한 조건이 3개뿐이니 참고로만 보세요.")

    t_in = np.linspace(0, T_MEAS, 150)
    t_out = np.linspace(T_MEAS, 8, 150)
    fig = go.Figure()
    for p in main_points():
        g = p["포도당_g"]
        fig.add_scatter(x=p["t"], y=p["dOD"], mode="markers", name=f"실제 측정 {g:g} g",
                        marker=dict(color=GLUCOSE_COLORS[g], size=8, symbol="circle-open", line=dict(width=2)))
    fig.add_scatter(x=t_in, y=gompertz(t_in, A, mu, lam), mode="lines", name=f"AI 예측 ({glucose:g} g)",
                    line=dict(color=COLORS[0], width=4))
    fig.add_scatter(x=t_out, y=gompertz(t_out, A, mu, lam), mode="lines", name="실험하지 않은 구간",
                    line=dict(color=COLORS[0], width=2.5, dash="dash"))
    fig.add_vline(x=T_MEAS, line=dict(color="#C9D0CB", dash="dash"))
    fig.add_annotation(x=T_MEAS, y=1, yref="paper", text=f"실험한 시간 ({T_MEAS:g}h)", showarrow=False,
                       xanchor="left", font=dict(size=11, color="#8C9792"))
    st.plotly_chart(style_fig(fig, height=400, ytitle="OD 증가량 (첫 측정 대비)",
                              xtitle="첫 측정 이후 시간 (h)"), use_container_width=True)
    st.caption(f"굵은 선이 AI 예측이고, 동그라미는 실제로 측정한 값입니다. "
               f"{T_MEAS:g}시간 이후(파선)는 실험으로 확인하지 않은 구간이라 참고로만 보세요.")

st.markdown("""
<div class="explain"><b>AI는 이렇게 예측합니다</b><br>
① <b>선형회귀</b>가 포도당 양을 보고 숫자 3개 — 최대 성장량(A), 최대 성장 속도(μm), 지연기(λ) — 를 계산합니다.<br>
② 그 숫자 3개를 <b>Gompertz 성장곡선 공식</b>에 넣어 시간에 따른 곡선을 그립니다.<br>
이 AI가 무엇을 보고 배웠는지는 위 메뉴의 <b>① 측정 장치 ~ ④ AI 학습</b>에서 볼 수 있습니다.
</div>
""", unsafe_allow_html=True)
