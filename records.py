import pandas as pd
import streamlit as st
from utils import (CAN_EDIT, build_tables, delete_experiment, load_experiments, load_run,
                   load_trash, page_style, restore_experiment, to_excel)

page_style()
pages = st.session_state.get("pages", {})

st.title("실험 기록")
st.caption("저장된 실험을 보고, AI 학습용 표를 내려받습니다.")

ex = load_experiments()
if ex.empty:
    st.info("저장된 실험이 없어요.")
    st.stop()

summary, long_df = build_tables()
a, b, c = st.columns(3)
a.metric("저장된 비커", f"{len(ex)}개")
b.metric("측정값", f"{len(long_df)}개")
c.metric("만든 곡선", f"{int(summary['od_A'].notna().sum()) if 'od_A' in summary else 0}개")

# ── 목록 ─────────────────────────────────────────────────
st.subheader("목록")
q = st.text_input("검색", placeholder="실험 번호나 메모로 찾기")
show = ex.copy()
if q:
    m = show.astype(str).apply(lambda r: q.lower() in " ".join(r).lower(), axis=1)
    show = show[m]
show = show.rename(columns={"id": "비커", "date": "날짜", "glucose_g": "포도당 (g)",
                            "yeast_g": "효모 (g)", "target_temp": "목표 온도", "memo": "메모"})
sel = st.dataframe(show, width="stretch", hide_index=True,
                   on_select="rerun", selection_mode="single-row")

rows = sel.selection.rows if sel and sel.selection else []
if rows:
    eid = show.iloc[rows[0]]["비커"]
    st.write(f"고른 실험: **{eid}**")
    c1, c2, c3 = st.columns(3)
    if c1.button("데이터 보기", width="stretch"):
        st.switch_page(pages["data"])
    if c2.button("성장곡선 보기", width="stretch"):
        st.switch_page(pages["growth"])
    if CAN_EDIT and c3.button("삭제", width="stretch"):
        st.session_state["del"] = eid

if st.session_state.get("del"):
    eid = st.session_state["del"]

    @st.dialog("정말 지울까요?")
    def ask():
        st.write(f"**{eid}** 을(를) 휴지통으로 보냅니다. 나중에 되살릴 수 있어요.")
        d1, d2 = st.columns(2)
        if d1.button("삭제", type="primary", width="stretch"):
            delete_experiment(eid)
            st.session_state.pop("del")
            st.rerun()
        if d2.button("취소", width="stretch"):
            st.session_state.pop("del")
            st.rerun()
    ask()

trash = load_trash()
if not trash.empty:
    with st.expander(f"휴지통 ({len(trash)}개)"):
        for _, r in trash.iterrows():
            c1, c2 = st.columns([3, 1])
            c1.write(f"{r['id']} · 포도당 {r['glucose_g']:g}g")
            if c2.button("되살리기", key=f"res_{r['id']}"):
                restore_experiment(r["id"])
                st.rerun()

# ── 내려받기 ──────────────────────────────────────────────
st.divider()
st.subheader("데이터 내려받기")
d1, d2, d3 = st.columns(3)
d1.download_button("AI 학습용 표 (CSV)", summary.to_csv(index=False).encode("utf-8-sig"),
                   file_name="ai_training.csv", type="primary", width="stretch",
                   help="실험 하나당 한 줄. 코랩에 바로 올려서 학습시킬 수 있어요.")
d2.download_button("전체 측정값 (CSV)", long_df.to_csv(index=False).encode("utf-8-sig"),
                   file_name="all_measurements.csv", width="stretch")
d3.download_button("실험 목록 (엑셀)", to_excel({"실험 기록": show, "AI 학습용": summary}),
                   file_name="실험기록.xlsx", width="stretch")

with st.expander("AI 학습용 표 미리 보기 · 열 설명"):
    st.dataframe(summary, width="stretch", hide_index=True)
    st.markdown("""
| 열 이름 | 뜻 |
|---|---|
| `glucose_g` | 포도당 양 — **AI 입력** |
| `gas_rise` | 1.5시간째까지 발효 가스 지표가 오른 양 — **AI 입력** |
| `gas_final`, `gas_max_rate` | 끝까지 오른 양, 가장 빠르게 오른 속도 |
| `temp_mean` | 실험 중 평균 온도 |
| `od_A`, `od_mu`, `od_lam` | 성장곡선의 최대 생장량·최대 속도·지연기 — **AI 정답** |
| `od_r2` | 곡선이 얼마나 잘 맞았는지 (1에 가까울수록 좋음) |
| `hit_max` | 센서가 최대치에 닿았으면 1 — 그 실험은 빼는 게 좋아요 |
| `n_problem` | 이상한 값의 개수 |
""")
