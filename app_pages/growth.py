import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))   # 바깥의 utils.py를 찾기 위해

import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from utils import GLUCOSE_COLORS, gompertz, main_curves, page_style, style_fig

page_style()
st.markdown('<div class="crumb">홈 › AI는 이렇게 만들었습니다</div>', unsafe_allow_html=True)
st.title("③ 성장곡선 분석")
st.caption("측정한 OD에 S자 성장곡선 공식(Gompertz)을 맞춰, 성장을 숫자 3개로 정리했습니다. "
           "이 숫자 3개가 AI가 맞혀야 할 정답이 됩니다.")

curves = main_curves()

# ── 1. 곡선 ───────────────────────────────────────────────
st.markdown("##### 포도당 양별 성장곡선")
tt = np.linspace(0, 4.2, 200)
fig = go.Figure()
for c in curves:
    g = c["포도당_g"]
    fig.add_scatter(x=tt, y=gompertz(tt, c["A"], c["mu"], c["lam"]), mode="lines", name=f"포도당 {g:g} g",
                    line=dict(color=GLUCOSE_COLORS[g], width=3))
    fig.add_scatter(x=c["t"], y=c["dOD"], mode="markers", showlegend=False,
                    marker=dict(color="#FFFFFF", size=9, line=dict(color=GLUCOSE_COLORS[g], width=2)))
st.plotly_chart(style_fig(fig, ytitle="OD 증가량 (첫 측정 대비)",
                          xtitle="첫 측정 이후 시간 (h)"), use_container_width=True)
st.caption("점은 측정한 값, 선은 공식으로 맞춘 곡선입니다. 첫 측정(13:00)을 0시간, 그때의 OD를 0으로 놓고 얼마나 늘었는지 봅니다.")

# ── 2. 숫자 3개 ───────────────────────────────────────────
st.markdown("##### 곡선에서 뽑은 숫자 3개")
tbl = pd.DataFrame([{
    "포도당 (g)": c["포도당_g"],
    "최대 성장량 A": round(c["A"], 3),
    "최대 성장 속도 μm (OD/h)": round(c["mu"], 3),
    "지연기 λ (h)": round(c["lam"], 2),
    "곡선이 맞는 정도 R²": round(c["r2"], 3),
} for c in curves])
st.dataframe(tbl, hide_index=True, use_container_width=True)

k = {c["포도당_g"]: c for c in curves}
c1, c2, c3 = st.columns(3)
c1.metric("포도당 0 g 최대 성장량", f"{k[0.0]['A']:.2f}")
c2.metric("포도당 2 g 최대 성장량", f"{k[2.0]['A']:.2f}", f"{k[2.0]['A'] - k[0.0]['A']:+.2f}")
c3.metric("포도당 4 g 최대 성장량", f"{k[4.0]['A']:.2f}", f"{k[4.0]['A'] - k[0.0]['A']:+.2f}")

st.markdown("""
<div class="explain"><b>이 결과에서 알 수 있는 것</b><br>
① <b>포도당을 넣으면 더 많이 자랍니다.</b> 2 g과 4 g은 0 g보다 최대 성장량이 약 1.7배 컸습니다.<br>
② <b>2 g과 4 g의 최대 성장량은 비슷했습니다.</b> 포도당을 2 g에서 4 g으로 늘려도 더 자라지는 않았습니다.
증류수에는 효모가 몸을 만드는 데 필요한 질소 양분이 거의 없어서, 당이 남아도 더 자라지 못한 것으로 보입니다.<br>
③ <b>포도당 0 g도 조금 자랐습니다.</b> 건조효모 안에 남아 있던 양분으로 자란 것으로 보입니다.<br><br>
<b>조심해서 봐야 할 것</b><br>
포도당 4 g은 3시간째 OD가 가장 높았다가 그 뒤 줄었습니다. Gompertz 공식은 줄어드는 모양을 나타낼 수 없어서,
그냥 두면 "순간적으로 다 자랐다"는 비현실적인 곡선이 됩니다. 그래서 최대 성장 속도에 상한(1.5 OD/h)을 두고 맞췄습니다.
4 g의 성장 속도는 "적어도 이 정도는 된다"로 보는 게 맞습니다. 측정 간격이 1시간이라 생긴 한계입니다.
</div>
""", unsafe_allow_html=True)
