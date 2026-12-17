import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st
from utils import (GAS_AXIS, GLU_COLOR, TEMP_OK, gas_rise_at, gompertz, load_experiments,
                   load_model, load_run, page_style, predict, process_run, style_fig, to_excel)

page_style()
st.title("조건 비교")
st.caption("포도당 양이 다른 비커들을 한 그래프에 겹쳐 봅니다.")

ex = load_experiments()
if ex.empty:
    st.info("저장된 실험이 없어요.")
    st.stop()

glus = sorted(ex["glucose_g"].dropna().unique())
pick = st.multiselect("비교할 포도당 (g)", glus, default=glus)
if not pick:
    st.info("하나 이상 골라 주세요.")
    st.stop()

model = load_model()
t_meas = float(model.get("t_measured", 4))
ts = np.linspace(0, max(8.0, t_meas + 2), 160)

fig_c, fig_g, rows = go.Figure(), go.Figure(), []
for g in pick:
    ids = ex.loc[ex["glucose_g"] == g, "id"]
    ds = [process_run(load_run(i)) for i in ids if load_run(i) is not None]
    ds = [d for d in ds if not d.empty]
    if not ds:
        continue
    color = GLU_COLOR.get(g, "#5fb8a4")
    rise = float(np.mean([gas_rise_at(d, 1.5) for d in ds]))
    p = predict(model, float(g), rise)
    fig_c.add_trace(go.Scatter(x=ts, y=gompertz(ts, p["A"], p["mu"], p["lam"]),
                               mode="lines", name=f"{g:g} g", line=dict(color=color, width=3)))
    t = ds[0]["time_h"]
    y = np.nanmean([d["gas_change"].values[:len(t)] for d in ds], axis=0)
    fig_g.add_trace(go.Scatter(x=t, y=y, mode="lines+markers", name=f"{g:g} g",
                               line=dict(color=color, width=3)))
    tv = pd.concat([d["temp_c"].where(d["temp_c"].between(*TEMP_OK)) for d in ds])
    rows.append({"포도당": f"{g:g} g", "비커 수": len(ds),
                 "최대 생장량 A": round(p["A"], 2), "최대 속도 µ": round(p["mu"], 2),
                 "지연기 λ": round(p["lam"], 2), "가스 증가": round(rise),
                 "평균 온도": round(tv.mean(), 1) if tv.notna().any() else None})

st.subheader("AI가 추정한 성장곡선")
st.plotly_chart(style_fig(fig_c, ytitle="OD 증가량 (처음 대비)"), width="stretch")

st.subheader("발효 가스 지표")
st.plotly_chart(style_fig(fig_g, ytitle=GAS_AXIS), width="stretch")

st.subheader("숫자로 비교")
tb = pd.DataFrame(rows)
st.dataframe(tb, width="stretch", hide_index=True)
st.download_button("엑셀 내려받기", to_excel({"조건 비교": tb}), file_name="조건비교.xlsx")
st.caption("성장곡선은 가스값으로 추정한 값입니다. 실제로 잰 OD가 아니에요.")
