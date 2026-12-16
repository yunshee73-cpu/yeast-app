import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))   # 바깥의 utils.py를 찾기 위해

import json
from pathlib import Path

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from utils import GLUCOSE_COLORS, load_main, main_curves, page_style, style_fig

page_style()
st.markdown('<div class="crumb">홈 › AI는 이렇게 만들었습니다</div>', unsafe_allow_html=True)
st.title("④ AI 학습")
st.caption("성장곡선에서 뽑은 숫자 3개를 포도당 양으로 맞히도록 AI를 학습시켰습니다. "
           "가스 센서 값을 더한 모델도 만들어 비교했습니다.")

M = json.loads((Path(__file__).parent.parent / "yeast_model.json").read_text(encoding="utf-8"))
R = M["rmse"]

# ── 1. 학습 방법 ──────────────────────────────────────────
st.markdown("##### 어떻게 학습시켰나요")
st.markdown("""<div class="explain">
<b>쓴 방법: 선형회귀</b> — 입력과 결과의 관계를 직선으로 나타내는 가장 단순한 방법입니다.
학습한 성장곡선이 3개(포도당 0 · 2 · 4 g)뿐이라, 랜덤포레스트 같은 복잡한 방법은 오히려 불안정합니다.<br><br>
<b>출력</b> 최대 성장량 A · 최대 성장 속도 μm · 지연기 λ &nbsp;→&nbsp; 이 숫자 3개를 Gompertz 공식에 넣으면 성장곡선이 그려집니다.<br>
<b>모델 1</b> 포도당 양만 입력 &nbsp;·&nbsp; <b>모델 2</b> 포도당 양 + 초기 가스 증가량 입력
</div>""", unsafe_allow_html=True)

st.markdown("##### 학습에 쓴 값")
fits = pd.DataFrame([{
    "포도당 (g)": c["포도당_g"],
    "최대 성장량 A": round(c["A"], 3),
    "최대 성장 속도 μm": round(c["mu"], 3),
    "지연기 λ (h)": round(c["lam"], 2),
    "곡선이 맞는 정도 R²": round(c["r2"], 3),
} for c in main_curves()])
st.dataframe(fits, hide_index=True, use_container_width=True)
st.caption("③ 성장곡선 분석에서 구한 값입니다. AI는 이 표의 '포도당'으로 나머지 숫자를 맞히도록 배웠습니다.")

# ── 2. 두 모델 비교 ───────────────────────────────────────
st.markdown("##### 가스 센서를 넣으면 더 정확해질까?")
cmp = pd.DataFrame({
    "": ["최대 성장량 A", "최대 성장 속도 μm", "지연기 λ"],
    "모델 1 (포도당만)": [R["model1"]["A"], R["model1"]["mu"], R["model1"]["lam"]],
    "모델 2 (포도당 + 가스)": [R["model2"]["A"], R["model2"]["mu"], R["model2"]["lam"]],
})
c1, c2 = st.columns([1.1, 1], gap="large")
with c1:
    st.dataframe(cmp.round(4), hide_index=True, use_container_width=True)
    st.caption("숫자는 평균 오차(작을수록 정확합니다). 하나씩 빼고 맞혀 보는 방법(교차검증)으로 구했습니다.")
with c2:
    worse = (R["model2"]["A"] - R["model1"]["A"]) / R["model1"]["A"] * 100
    st.metric("모델 2를 썼을 때 오차 변화 (A 기준)", f"{worse:+.0f} %",
              help="양수면 가스 센서를 넣었을 때 오히려 오차가 커졌다는 뜻입니다")
    st.markdown("**결과: 가스 센서를 넣어도 예측이 좋아지지 않았습니다.** 세 숫자 모두 모델 2의 오차가 더 컸습니다. "
                "그래서 이 웹앱의 AI 예측에는 모델 1(포도당만)을 썼습니다.")

# ── 3. 왜 그랬을까 ────────────────────────────────────────
st.markdown("##### 왜 가스 센서가 도움이 안 됐을까요")
d = load_main()
fig = go.Figure()
for b, x in d.groupby("비커"):
    g = x["포도당_g"].iloc[0]
    fig.add_scatter(x=x["경과시간_h"], y=x["가스값"], mode="lines+markers", name=f"비커 {b} ({g:g} g)",
                    line=dict(color=GLUCOSE_COLORS[g], width=2, dash="solid" if b % 2 else "dot"))
st.plotly_chart(style_fig(fig, height=320, ytitle="가스값 (MQ-135)",
                          xtitle="효모를 넣은 뒤 지난 시간 (h)"), use_container_width=True)

st.markdown("""<div class="explain">
포도당이 많을수록 가스가 더 많이 늘어난 것은 맞습니다. 하지만 뚜껑을 한 번도 열지 않았는데도
여러 비커에서 가스값이 올랐다 내렸다 했습니다. 포도당 4 g인 비커 6은 470 → 219 → 578 → 738 → 350처럼 크게 흔들렸습니다.
값이 이렇게 흔들리면 AI가 배울 규칙이 없어서, 넣을수록 예측이 흐려집니다.<br><br>
<b>원인으로 보이는 것</b><br>
① MQ-135는 습도에 민감한데, 물이 든 밀폐 용기 안은 습도가 매우 높습니다.<br>
② 센서를 충분히 예열하지 못했고, 효모를 넣기 전 기준값도 재지 못했습니다.<br>
③ 비커마다 다른 센서를 썼는데, MQ-135는 제품마다 기본값과 반응 크기가 다릅니다.<br>
④ OD를 포도당 조건마다 한 번씩만 재서, 같은 조건 두 비커의 정답이 같습니다. 그래서 가스값 차이로 설명할 성장 차이 자체가 없었습니다.
</div>""", unsafe_allow_html=True)

# ── 4. 정확도와 한계 ──────────────────────────────────────
st.markdown("##### 이 AI는 얼마나 정확한가요")
c1, c2, c3 = st.columns(3)
c1.metric("최대 성장량 A 평균 오차", f"±{R['model1']['A']:.3f}")
c2.metric("최대 성장 속도 μm 평균 오차", f"±{R['model1']['mu']:.3f}")
c3.metric("지연기 λ 평균 오차", f"±{R['model1']['lam']:.3f} h")

st.markdown("""<div class="explain">
<b>솔직한 평가</b><br>
실제 최대 성장량이 0.5~0.9인 것에 비하면 오차가 작지 않습니다. 조건이 3개뿐이라 하나를 빼면
2개로 직선을 그어야 해서 생긴 결과입니다. 배운 범위(0~4 g) 밖은 더 믿기 어렵습니다.<br><br>
<b>다음에 한다면</b><br>
① 포도당 조건을 더 늘리고(예: 0 · 1 · 2 · 3 · 4 g), 비커마다 OD를 따로 재기<br>
② 센서를 충분히 예열하고 기준값을 기록하기, 습기를 막을 방법 찾기<br>
③ 성장이 완전히 멈출 때까지 더 오래 재기
</div>""", unsafe_allow_html=True)
