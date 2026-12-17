import numpy as np
import pandas as pd
import streamlit as st
from utils import (GAS_LABEL, TARGET_TEMP, TEMP_OK, curve_figure, fit_gompertz, gas_rise_at,
                   load_experiments, load_model, load_run, out_of_range, page_style,
                   predict, process_run, to_excel)

page_style()
st.title("성장곡선")
st.caption("분광광도계 없이, 실험에서 잰 발효 가스값으로 성장곡선을 그립니다.")

model = load_model()
t_meas = float(model.get("t_measured", 4))

# ── 값 넣기 ───────────────────────────────────────────────
ex = load_experiments()
choices = {"직접 입력": None}
for _, e in ex.iterrows():
    choices[f"{e['id']} · 포도당 {e['glucose_g']:g}g"] = e["id"]

pick = st.selectbox("불러오기", list(choices), index=1 if len(choices) > 1 else 0)
eid = choices[pick]

glu_d, rise_d, temp_d, run = 2.0, 100.0, TARGET_TEMP, None
if eid:
    raw = load_run(eid)
    if raw is not None and not raw.empty:
        run = process_run(raw)
        glu_d = float(ex.loc[ex["id"] == eid, "glucose_g"].iloc[0])
        rise_d = float(gas_rise_at(run, 1.5))
        tv = run["temp_c"].where(run["temp_c"].between(*TEMP_OK))
        temp_d = float(tv.mean()) if tv.notna().any() else TARGET_TEMP

c1, c2, c3 = st.columns(3)
glucose = c1.number_input("포도당 (g / 물 100 mL)", 0.0, 50.0, glu_d, 0.5, format="%g")
use_gas = c2.toggle("가스 센서 값 쓰기", value=True)
rise = c2.number_input("가스값 증가량 (1.5시간째)", -500.0, 2000.0, rise_d, 1.0,
                       format="%g", disabled=not use_gas)
temp = c3.number_input("실험 중 평균 온도 (℃)", 0.0, 60.0, round(temp_d, 1), 0.1, format="%g")

st.caption(f"사용 중인 모델: **{'예시 모델' if model.get('is_example') else 'yeast_model.json'}**"
           "  ·  OD는 넣지 않습니다. 실험에서는 재지 않는 값이에요.")
if model.get("is_example"):
    st.warning("지금은 **예시 모델**입니다. 코랩에서 만든 `yeast_model.json` 을 `app.py` 옆에 두면 그 모델을 씁니다.")

st.divider()

# ── 추정 ──────────────────────────────────────────────────
p = predict(model, glucose, rise if use_gas else None)
st.subheader("AI가 추정한 곡선")

points = None
if run is not None and run["od"].notna().sum() >= 2:
    od = run[["time_h", "od"]].dropna()
    points = (od["time_h"].values, (od["od"] - od["od"].iloc[0]).values)

st.plotly_chart(curve_figure(p, t_measured=t_meas, t_max=max(8.0, t_meas + 2), points=points),
                width="stretch")

a, b, c = st.columns(3)
a.metric("최대 생장량 A", f"{p['A']:.2f}")
b.metric("최대 속도 µ", f"{p['mu']:.2f}", help="OD / 시간")
c.metric("지연기 λ", f"{p['lam']:.2f}", help="시간")
st.caption(f"입력에 {'포도당 + 가스값' if p['used'] == 'model2' else '포도당만'} 을 썼습니다. "
           f"{t_meas:g}시간까지가 실선, 그 뒤 점선은 실험으로 확인하지 않은 구간이에요.")

# ── 경고 ──────────────────────────────────────────────────
for m in out_of_range(model, glucose, rise if use_gas else None):
    st.warning(f"**배운 범위 밖이에요** — {m}. 추정이 많이 어긋날 수 있습니다.")

if abs(temp - TARGET_TEMP) > 2:
    worse = "작을" if temp < TARGET_TEMP else "클"
    st.warning(f"**온도가 기준에서 벗어났어요 — 추정을 그대로 믿지 마세요**\n\n"
               f"이 모델은 **{TARGET_TEMP:g}℃** 를 기준으로 만들어졌는데, 이 실험의 평균 온도는 "
               f"**{temp:.1f}℃** 였습니다. 실제 생장률은 추정값보다 {worse} 수 있어요.")

# ── 검증 ──────────────────────────────────────────────────
if run is not None and run["od"].notna().sum() >= 4:
    real = fit_gompertz(run["time_h"], run["od"])
    if real:
        st.divider()
        st.subheader("실측값과 비교")
        cmp = pd.DataFrame({
            "항목": ["최대 생장량 A", "최대 속도 µ", "지연기 λ"],
            "실측": [real["A"], real["mu"], real["lam"]],
            "AI 추정": [p["A"], p["mu"], p["lam"]],
        })
        cmp["차이"] = (cmp["AI 추정"] - cmp["실측"]).abs()
        st.dataframe(cmp.round(3), width="stretch", hide_index=True)
        st.info("이 비교는 **시범 실험처럼 OD를 따로 잰 경우**에만 나옵니다. "
                "보통의 실험에서는 OD를 재지 않으니 이 표가 없어요.")
        st.caption(f"실측 곡선이 얼마나 잘 맞았나 (R²) : {real['r2']:.3f}")

        st.download_button("이 결과 엑셀로 내려받기",
                           to_excel({"비교": cmp.round(4),
                                     "측정값": run[["time_min", "gas", "gas_change", "temp_c", "od"]].round(3)}),
                           file_name=f"{eid}_성장곡선.xlsx")

# ── 모델 한계 ─────────────────────────────────────────────
rm = model.get("rmse", {})
if rm:
    st.divider()
    st.subheader("모델 정확도")
    rows = []
    for key, name in [("model1", "포도당만"), ("model2", "포도당 + 가스값")]:
        if key in rm:
            rows.append({"입력": name, **{k: round(v, 3) for k, v in rm[key].items()}})
    if rows:
        st.dataframe(pd.DataFrame(rows), width="stretch", hide_index=True)
        st.caption("하나씩 빼고 맞혀 보는 방식(LOOCV)의 평균 오차. 작을수록 좋아요.")

st.warning("**지금 모델의 한계**\n\n시범 실험에서 OD를 포도당 종류당 한 번만 쟀습니다. "
           "학습에 쓸 수 있는 줄이 **3줄**뿐이라, 가스값이 생장률에 주는 영향을 모델이 충분히 "
           "배우지 못했습니다. 비커마다 OD를 따로 재면 크게 좋아집니다.")
