import pandas as pd
import streamlit as st
from utils import TARGET_TEMP, page_style

page_style()
pages = st.session_state.get("pages", {})

st.title("실험 설계")
st.caption("조건을 고르면 측정 시간표와 점검표를 만들어 줍니다.")

st.subheader("조건 고르기")
c1, c2 = st.columns(2)
glucose = c1.multiselect("포도당 종류 (g / 물 100 mL)", [0, 1, 2, 3, 4], default=[0, 2, 4])
rep = c2.selectbox("종류마다 비커 수", [1, 2, 3], index=1)
c3, c4 = st.columns(2)
hours = c3.selectbox("총 실험 시간", [4, 6, 8, 10], index=2)
step = c4.selectbox("측정 간격 (분)", [30, 50, 60, 90], index=2)

n_beaker = len(glucose) * rep
n_round = int(hours * 60 // step) + 1

a, b, c = st.columns(3)
a.metric("비커 수", f"{n_beaker}개")
b.metric("측정 횟수", f"{n_round}회")
c.metric("학습 데이터", f"{n_beaker}줄")

if n_beaker < 6:
    st.warning(f"**비커가 {n_beaker}개뿐이에요.** 학습 데이터가 {n_beaker}줄이라 AI가 제대로 배우기 어렵습니다. "
               "종류마다 2개씩, 최소 6개를 권합니다.")
if n_round < 6:
    st.warning(f"**측정이 {n_round}회뿐이에요.** 곡선 모양이 나오려면 6회 이상이 좋습니다.")
if 0 not in glucose:
    st.warning("**포도당 0 g(대조군)이 빠졌어요.** 대조군이 없으면 "
               "\"포도당 때문에 올라갔다\"를 보여줄 수 없습니다.")
if n_beaker >= 6 and n_round >= 6 and 0 in glucose:
    st.success("이 조건이면 성장곡선과 AI 학습 모두 가능합니다.")

st.divider()
st.subheader("측정 시간표")
rows = []
for i in range(n_round):
    t = i * step
    rows.append({"회차": i + 1, "시각": f"{t}분" if t < 60 else f"{t // 60}시간 {t % 60}분".replace(" 0분", ""),
                 "분": t, "잴 것": "가스 + 온도", "비커": f"{n_beaker}개 전부"})
plan = pd.DataFrame(rows)
st.dataframe(plan.drop(columns=["분"]), width="stretch", hide_index=True, height=min(400, 40 + 35 * n_round))

d1, d2 = st.columns(2)
d1.download_button("시간표 내려받기 (CSV)", plan.to_csv(index=False).encode("utf-8-sig"),
                   file_name="측정시간표.csv", width="stretch")
if d2.button("측정 입력표로 만들기", type="primary", width="stretch"):
    st.session_state["plan"] = {"times": [r["분"] for r in rows],
                                "glucose": sorted(glucose), "rep": rep}
    st.switch_page(pages["entry"])

st.divider()
st.subheader("지켜야 할 것")
st.markdown(f"""
- 곡선이 제대로 나오려면 **측정 6회 이상** 필요해요
- 물 온도 **{TARGET_TEMP:g}℃ 유지**. 식으면 발효가 느려져 곡선이 안 펴져요
- 가스 센서 **예열 30분** 뒤에 효모를 넣으세요
- 센서를 옮겨 가며 잴 때는 비커마다 **1분 대기**, 다음 비커 전 **2~3분 회복**
- 뚜껑을 닫아야 기체가 쌓여요. 열려 있으면 값이 안 올라갑니다
""")

st.divider()
st.subheader("시범 실험은 이 권장안과 이렇게 달랐어요")
st.dataframe(pd.DataFrame({
    "항목": ["총 시간", "측정 횟수", "OD 측정", "물 온도"],
    "권장": ["8시간", "9회", "모델 만들 때만", f"{TARGET_TEMP:g}℃"],
    "시범 실험": ["4시간", "5회", "종류당 1회", "약 22.9℃"],
}), width="stretch", hide_index=True)
st.caption("이 차이가 결과에 어떤 영향을 줬는지는 보고서의 한계 항목으로 그대로 쓸 수 있어요.")
