import streamlit as st
from utils import GAS_NOTE, load_experiments, load_model, page_style

page_style()
pages = st.session_state.get("pages", {})

st.markdown("""
<div style="background:linear-gradient(135deg,#0F6B5C,#148974);color:#fff;
            border-radius:14px;padding:26px 22px;margin-bottom:18px">
  <div style="font-size:23px;font-weight:700;letter-spacing:-.5px;line-height:1.35">
    분광광도계가 없어도<br>효모 생장률을 구할 수 있어요</div>
  <div style="font-size:14.5px;opacity:.93;margin-top:9px">
    값싼 가스 센서로 잰 값을 넣으면, AI가 성장곡선과 생장률 숫자를 돌려줍니다.</div>
</div>""", unsafe_allow_html=True)

steps = [("1", "실험 설계", "조건을 고르면 시간표가 나와요", "design"),
         ("2", "장치 만들기", "부품 · 배선 · 코드 · 점검", "device"),
         ("3", "측정 입력", "잰 값을 표에 적기", "entry"),
         ("4", "성장곡선", "곡선과 생장률 숫자", "growth")]
cols = st.columns(4)
for col, (n, title, desc, key) in zip(cols, steps):
    with col:
        st.markdown(
            f'<div style="background:#e6f2ef;color:#0a5247;width:28px;height:28px;border-radius:8px;'
            f'text-align:center;line-height:28px;font-weight:700;font-size:13px">{n}</div>'
            f'<div style="font-weight:700;font-size:14.5px;margin-top:7px">{title}</div>'
            f'<div style="font-size:11.5px;color:#6b7570;line-height:1.4;min-height:32px">{desc}</div>',
            unsafe_allow_html=True)
        if st.button("열기", key=f"go_{key}", width="stretch"):
            st.switch_page(pages[key])

st.divider()
st.subheader("이 도구가 하는 일")
st.write("효모가 자라는 정도는 보통 **분광광도계(OD600)** 로 잽니다. 학교나 작은 실험실에는 없는 경우가 많아요.")
st.write("대신 발효로 생기는 기체를 **가스 센서**로 재고, 그 값에서 생장률을 되찾는 것이 이 도구입니다.")

c1, c2 = st.columns(2)
c1.info("**AI가 하는 일**\n\n실험에서 잰 발효 가스값으로 **생장률을 알아냅니다.** "
        "분광광도계가 있어야 알 수 있던 것을, 센서값만으로 구하는 거예요.")
c2.info("**OD는 언제 쓰나요?**\n\nAI를 가르칠 때 썼습니다. 이 도구를 쓰는 사람은 "
        "**OD를 잴 필요가 없어요.**")
st.caption(GAS_NOTE)

st.divider()
st.subheader("시범 실험")
ex = load_experiments()
m = load_model()
a, b, c = st.columns(3)
a.metric("비커", f"{len(ex)}개")
b.metric("포도당 조건", f"{ex['glucose_g'].nunique() if not ex.empty else 0}종")
c.metric("총 시간", f"{m.get('t_measured', 4):g}시간")
st.caption("포도당 0 / 2 / 4 g 을 각각 2개씩. 이 데이터가 도구 안에 예시로 들어 있어요.")
if m.get("is_example"):
    st.warning("지금은 **예시 모델**로 움직입니다. 코랩에서 만든 `yeast_model.json` 을 "
               "`app.py` 옆에 두면 그 모델을 씁니다.")
if st.button("실험 기록 보기"):
    st.switch_page(pages["records"])
