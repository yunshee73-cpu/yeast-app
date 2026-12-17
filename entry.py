import numpy as np
import pandas as pd
import streamlit as st
from utils import (GAS_LABEL, GAS_NOTE, find_problems, load_experiments, load_run,
                   next_exp_id, page_style, process_run, save_run, upsert_experiment)

page_style()
pages = st.session_state.get("pages", {})

st.title("측정 입력")
st.caption("가스값과 온도만 채우면 됩니다. OD는 넣지 않아요.")

mode = st.radio("무엇을 하시겠어요?", ["새 실험 입력", "이미 있는 실험 고치기", "CSV 올리기"],
                horizontal=True, label_visibility="collapsed")

# ───────────────────────── 새 실험 ─────────────────────────
if mode == "새 실험 입력":
    plan = st.session_state.get("plan")
    if plan:
        st.success(f"실험 설계에서 만든 시간표를 가져왔어요 — "
                   f"{len(plan['times'])}회 · 포도당 {', '.join(str(g) for g in plan['glucose'])} g")
    times = plan["times"] if plan else [0, 60, 120, 180, 240]
    glus = plan["glucose"] if plan else [0, 2, 4]
    rep = plan["rep"] if plan else 2

    c1, c2 = st.columns(2)
    date = c1.date_input("실험 날짜")
    yeast = c2.number_input("효모 (g / 물 100 mL)", 0.0, 10.0, 0.6, 0.1, format="%g")

    beakers = [(i + 1, g) for i, g in enumerate([g for g in glus for _ in range(rep)])]
    st.caption(f"비커 {len(beakers)}개 — " + ", ".join(f"{n}번 {g}g" for n, g in beakers))

    blank = {"시간 (분)": times}
    for n, g in beakers:
        blank[f"{n}번 가스"] = [None] * len(times)
        blank[f"{n}번 온도"] = [None] * len(times)
    cfg = {c: st.column_config.NumberColumn(format="%g") for c in blank if c != "시간 (분)"}
    cfg["시간 (분)"] = st.column_config.NumberColumn(format="%d")
    table = st.data_editor(pd.DataFrame(blank), num_rows="dynamic", width="stretch",
                           hide_index=True, column_config=cfg)
    st.caption("빈칸은 비워 두세요. 나중에 다시 와서 채울 수 있어요.")

    if st.button("저장", type="primary"):
        saved = []
        for n, g in beakers:
            gc, tc = f"{n}번 가스", f"{n}번 온도"
            sub = table[["시간 (분)", gc, tc]].dropna(subset=[gc])
            if sub.empty:
                continue
            eid = next_exp_id()
            save_run(eid, pd.DataFrame({"time_min": sub["시간 (분)"].astype(float),
                                        "gas": sub[gc].astype(float),
                                        "temp_c": sub[tc], "od": np.nan}))
            upsert_experiment({"id": eid, "date": str(date), "glucose_g": g,
                               "yeast_g": yeast, "target_temp": 30.0,
                               "memo": f"직접 입력 · 비커 {n}"})
            saved.append(f"{eid}(비커 {n}, {g}g)")
        if saved:
            st.success("저장했어요 — " + ", ".join(saved))
            st.session_state.pop("plan", None)
        else:
            st.warning("가스값이 하나도 없어요. 한 칸이라도 채워 주세요.")

# ─────────────────────── 기존 실험 고치기 ───────────────────────
elif mode == "이미 있는 실험 고치기":
    ex = load_experiments()
    if ex.empty:
        st.info("저장된 실험이 없어요.")
        st.stop()
    label = {f"{r['id']} · 포도당 {r['glucose_g']:g}g": r["id"] for _, r in ex.iterrows()}
    pick = st.selectbox("실험 고르기", list(label))
    eid = label[pick]
    raw = load_run(eid)
    if raw is None:
        st.warning("측정값 파일이 없어요.")
        st.stop()
    show = raw.rename(columns={"time_min": "시간 (분)", "gas": GAS_LABEL, "temp_c": "온도 (℃)"})
    show = show[[c for c in ["시간 (분)", GAS_LABEL, "온도 (℃)"] if c in show.columns]]
    edited = st.data_editor(show, num_rows="dynamic", width="stretch", hide_index=True,
                            column_config={c: st.column_config.NumberColumn(format="%g") for c in show.columns})
    bad = find_problems(process_run(edited.rename(columns={"시간 (분)": "time_min", GAS_LABEL: "gas", "온도 (℃)": "temp_c"})))
    if bad:
        st.warning("이상한 값이 있어요 — " + " / ".join(f"{t}분 {k} {v}" for t, k, v, _ in bad))
    if st.button("저장", type="primary"):
        out = edited.rename(columns={"시간 (분)": "time_min", GAS_LABEL: "gas", "온도 (℃)": "temp_c"})
        old = raw.set_index("time_min")["od"] if "od" in raw.columns else None
        out["od"] = out["time_min"].map(old) if old is not None else np.nan
        save_run(eid, out.dropna(subset=["time_min", "gas"]))
        st.success(f"{eid} 저장했어요.")

# ───────────────────────── CSV 올리기 ─────────────────────────
else:
    st.info("필요한 열: `time_min`(분), `gas`(발효 가스 지표), `temp_c`(온도). `od`는 없어도 됩니다.")
    up = st.file_uploader("CSV 고르기", type="csv")
    c1, c2 = st.columns(2)
    glu = c1.number_input("포도당 (g / 물 100 mL)", 0.0, 50.0, 2.0, 0.5, format="%g")
    date = c2.date_input("실험 날짜")
    if up is not None:
        df = pd.read_csv(up)
        st.dataframe(df.head(10), width="stretch", hide_index=True)
        if {"time_min", "gas"} <= set(df.columns):
            if st.button("저장", type="primary"):
                eid = next_exp_id()
                if "temp_c" not in df: df["temp_c"] = np.nan
                if "od" not in df: df["od"] = np.nan
                save_run(eid, df[["time_min", "gas", "temp_c", "od"]])
                upsert_experiment({"id": eid, "date": str(date), "glucose_g": glu,
                                   "yeast_g": 0.6, "target_temp": 30.0, "memo": "CSV 올림"})
                st.success(f"{eid} 로 저장했어요.")
        else:
            st.error("`time_min` 과 `gas` 열이 꼭 있어야 해요.")

st.caption(GAS_NOTE)
