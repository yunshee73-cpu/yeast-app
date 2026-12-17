import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st
from utils import (GAS_AXIS, GAS_LABEL, GAS_NOTE, GLU_COLOR, TARGET_TEMP, TEMP_OK, WARN,
                   find_problems, load_experiments, load_run, page_style, process_run, style_fig)

page_style()
st.title("실험 데이터")
st.caption("넣은 값을 그래프로 확인하고, 이상한 값을 자동으로 잡아냅니다.")

ex = load_experiments()
if ex.empty:
    st.info("저장된 실험이 없어요. **측정 입력** 화면에서 값을 먼저 넣어 주세요.")
    st.stop()

runs = {}
for _, e in ex.iterrows():
    raw = load_run(e["id"])
    if raw is not None and not raw.empty:
        runs[e["id"]] = (e, process_run(raw))
if not runs:
    st.info("측정값 파일이 없어요.")
    st.stop()

# ── 이상한 값 ────────────────────────────────────────────
bad = [(eid, *p) for eid, (e, d) in runs.items() for p in find_problems(d)]
if bad:
    lines = "\n".join(f"- **{eid}** · {t}분 · {k} **{v}** — {why}" for eid, t, k, v, why in bad)
    st.warning(f"**이상한 값 {len(bad)}개를 찾았어요**\n\n{lines}\n\n분석에서 빼거나 고쳐 주세요.")
else:
    st.success("이상한 값은 없어요.")

# ── 가스 그래프 ───────────────────────────────────────────
st.subheader("포도당별 발효 가스 지표")
fig = go.Figure()
for g, grp in pd.DataFrame([{"id": k, "g": v[0]["glucose_g"]} for k, v in runs.items()]).groupby("g"):
    ds = [runs[i][1] for i in grp["id"]]
    t = ds[0]["time_h"]
    y = np.nanmean([d["gas_change"].reindex(range(len(t))).values for d in ds], axis=0)
    fig.add_trace(go.Scatter(x=t, y=y, mode="lines+markers", name=f"{g:g} g",
                             line=dict(color=GLU_COLOR.get(g, "#5fb8a4"), width=3)))
st.plotly_chart(style_fig(fig, ytitle=GAS_AXIS), width="stretch")
st.caption(GAS_NOTE)

# ── 대사열 ────────────────────────────────────────────────
st.subheader("대사열")
st.write("효모가 양분을 쓰면서 내는 열입니다. 물 온도로 확인할 수 있어요.")

tf = go.Figure()
rows, all_t = [], []
for g, grp in pd.DataFrame([{"id": k, "g": v[0]["glucose_g"]} for k, v in runs.items()]).groupby("g"):
    ds = [runs[i][1] for i in grp["id"]]
    t = ds[0]["time_h"]
    arr = np.array([d["temp_c"].where(d["temp_c"].between(*TEMP_OK)).values for d in ds], dtype=float)
    y = np.nanmean(arr, axis=0)
    all_t.append(y)
    tf.add_trace(go.Scatter(x=t, y=y, mode="lines+markers", name=f"{g:g} g",
                            line=dict(color=GLU_COLOR.get(g, "#5fb8a4"), width=3)))
    ok = y[~np.isnan(y)]
    if len(ok) >= 2:
        rows.append({"포도당": f"{g:g} g", "처음": round(ok[0], 1), "끝": round(ok[-1], 1),
                     "변화": round(ok[-1] - ok[0], 1)})
tf.add_hline(y=TARGET_TEMP, line=dict(color=WARN, width=2, dash="dash"),
             annotation_text=f"목표 {TARGET_TEMP:g}℃", annotation_position="top left")
st.plotly_chart(style_fig(tf, ytitle="물 온도 (℃)"), width="stretch")

flat = np.concatenate([a[~np.isnan(a)] for a in all_t]) if all_t else np.array([])
if flat.size:
    a, b, c = st.columns(3)
    a.metric("평균", f"{flat.mean():.1f}℃")
    b.metric("최저~최고", f"{flat.min():.1f}~{flat.max():.1f}")
    c.metric("목표와 차이", f"{flat.mean() - TARGET_TEMP:+.1f}℃")

if rows:
    st.dataframe(pd.DataFrame(rows), width="stretch", hide_index=True)
    up = [r for r in rows if r["변화"] > 1]
    if up:
        names = ", ".join(r["포도당"] for r in up)
        st.write(f"**{names}** 비커에서 온도가 올라갔어요. 포도당을 많이 쓴 비커일수록 "
                 "대사열이 크게 나온 것으로 보입니다.")

if flat.size and abs(flat.mean() - TARGET_TEMP) > 2:
    st.warning(f"**온도가 목표보다 {TARGET_TEMP - flat.mean():.1f}℃ 낮았어요**\n\n"
               f"{TARGET_TEMP:g}℃로 맞추기로 했는데 평균 {flat.mean():.1f}℃였습니다. "
               "효모는 온도가 낮으면 느리게 자라요. 곡선이 충분히 펴지지 않은 가장 큰 이유입니다.")
if any(k == "온도" for _, _, k, _, _ in bad):
    st.warning("**대사열은 단정하면 안 돼요**\n\n온도 센서가 불가능한 값을 낸 적이 있습니다. "
               "센서 문제일 수도 있어요. 다음 실험에서 다시 확인해야 할 항목입니다.")

# ── 비커별 자세히 ─────────────────────────────────────────
st.divider()
st.subheader("비커별 자세히 보기")
label = {f"{eid} · 포도당 {e['glucose_g']:g}g": eid for eid, (e, d) in runs.items()}
pick = st.selectbox("비커 고르기", list(label))
e, d = runs[label[pick]]
m1, m2, m3 = st.columns(3)
m1.metric(f"{GAS_LABEL} 처음 → 끝", f"{d['gas'].iloc[0]:g} → {d['gas'].iloc[-1]:g}")
m2.metric("지표 증가량", f"{d['gas_change'].iloc[-1]:+.0f}")
tv = d["temp_c"].where(d["temp_c"].between(*TEMP_OK))
m3.metric("평균 온도", f"{tv.mean():.1f}℃" if tv.notna().any() else "—")
st.dataframe(d[["time_min", "time_h", "gas", "gas_change", "temp_c"]].rename(columns={
    "time_min": "시간 (분)", "time_h": "시간 (h)", "gas": GAS_LABEL,
    "gas_change": "지표 증가량", "temp_c": "온도 (℃)"}).round(2),
    width="stretch", hide_index=True)
