import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))   # 바깥의 utils.py를 찾기 위해

import streamlit as st

from utils import page_style

page_style()

pages = st.session_state["pages"]

st.markdown("""
<style>
.hero { background: linear-gradient(120deg, #0F6B5C, #0B4F44); border-radius: 18px;
        padding: 28px 30px; color: #fff; position: relative; overflow: hidden; }
.hero h2 { color: #fff; font-size: 24px; font-weight: 800; margin: 4px 0 6px; padding: 0; }
.hero p { color: #CDE6DF; font-size: 15px; margin: 0; }
.hero .tag { font-size: 12.5px; font-weight: 700; color: #9FD8C9; letter-spacing: .5px; }
.hero svg { position: absolute; right: -10px; top: -20px; opacity: .45; }
.stepno { width: 34px; height: 34px; border-radius: 50%; background: #E2F0EC; color: #0F6B5C;
          font-weight: 800; font-size: 16px; display: flex; align-items: center; justify-content: center; }
.stitle { font-size: 17px; font-weight: 800; margin: 2px 0; }
.sbody { font-size: 14.5px; color: #3E4A45; margin: 4px 0 2px; }
.sbody ul { margin: 0; padding-left: 18px; }
.sbody li { margin-bottom: 3px; }
.side-title { font-size: 15px; font-weight: 700; margin-bottom: 6px; }
.cond { font-size: 14px; display: flex; justify-content: space-between; padding: 5px 0;
        border-bottom: 1px solid #EEF1EE; }
.cond span:first-child { color: #8C9792; }
.cond span:last-child { font-weight: 600; text-align: right; }
.lim li { font-size: 14px; margin-bottom: 5px; }
</style>
""", unsafe_allow_html=True)

st.markdown("""
<div class="hero">
  <svg width="240" height="200" viewBox="0 0 240 200" fill="none" stroke="#7FD1BD" stroke-width="1.5">
    <circle cx="150" cy="100" r="56"/><circle cx="70" cy="48" r="24"/><circle cx="215" cy="30" r="15"/><circle cx="100" cy="170" r="12"/>
  </svg>
  <div class="tag">창의주제탐구 · 생명과학 × AI</div>
  <h2>포도당으로 읽는 효모의 성장</h2>
  <p>분광광도계 없이, 포도당 양만 넣으면 효모 성장곡선을 예측하는 AI입니다.</p>
</div>
""", unsafe_allow_html=True)
st.write("")

with st.container(border=True):
    c1, c2 = st.columns([2.2, 1])
    with c1:
        st.markdown("**바로 써 보기**")
        st.caption("포도당 양을 정하면 시간에 따른 성장곡선을 그려 줍니다. 준비물도, 입력할 측정값도 없습니다.")
    with c2:
        st.page_link(pages["ai"], label="AI 성장곡선 예측 →")

st.write("")

steps = [
    ("device", 1, "측정 장치 만들기",
     ["비커 뚜껑에 가스 센서(MQ-135)와 온도센서를 달아, 효모가 만드는 발효 기체를 재는 장치를 만들었습니다.",
      "아두이노 1개에 비커 2개씩, 모두 6개 비커에 달았습니다."]),
    ("experiment", 2, "실험 방법과 측정값",
     ["증류수 100 mL에 효모 0.3 g을 넣고, 포도당을 0 · 2 · 4 g으로 다르게 넣어 비커 6개를 만들었습니다.",
      "13:00부터 17:30까지 약 1시간마다 가스값과 OD(분광광도계 600 nm)를 쟀습니다.",
      "실제로 측정한 값을 그대로 볼 수 있습니다."]),
    ("growth", 3, "성장곡선 분석",
     ["측정한 OD에 S자 성장곡선 공식(Gompertz)을 맞춰, 성장을 숫자 3개로 정리했습니다.",
      "최대 성장량(A) · 최대 성장 속도(μm) · 지연기(λ)",
      "포도당을 넣은 비커가 0 g보다 약 1.7배 더 자랐습니다."]),
    ("model", 4, "AI 학습",
     ["선형회귀로 '포도당 양 → 숫자 3개'를 배우게 했습니다. 데이터가 적어 단순한 방법이 더 안정적입니다.",
      "가스 센서 값을 더한 모델도 만들어 비교했는데, 오차가 오히려 커져서 쓰지 않았습니다. 그 이유도 정리해 두었습니다."]),
]

left, right = st.columns([2.6, 1], gap="large")

with left:
    st.subheader("이 AI는 이렇게 만들었습니다")
    st.caption("2026년 12월 16일에 직접 한 실험으로 만들었습니다. 각 단계를 눌러 과정과 실제 측정값을 볼 수 있습니다. 위 메뉴의 ①~④와 같습니다.")
    for key, no, title, body in steps:
        with st.container(border=True):
            a, b = st.columns([0.08, 1])
            with a:
                st.markdown(f'<div class="stepno">{no}</div>', unsafe_allow_html=True)
            with b:
                items = "".join(f"<li>{t}</li>" for t in body)
                st.markdown(f'<div class="stitle">{title}</div><div class="sbody"><ul>{items}</ul></div>',
                            unsafe_allow_html=True)
                st.page_link(pages[key], label="자세히 보기 →")

with right:
    with st.container(border=True):
        st.markdown('<div class="side-title">학습에 쓴 실험 조건</div>', unsafe_allow_html=True)
        st.caption("AI는 이 조건에서 가장 잘 맞습니다.")
        cond = [("배양액", "증류수 100 mL"), ("효모", "0.3 g"), ("포도당", "0 · 2 · 4 g"),
                ("온도", "실온 (21~24 ℃)"), ("측정", "4시간 (약 1시간 간격)"), ("성장곡선", "3개")]
        st.markdown("".join(f'<div class="cond"><span>{k}</span><span>{v}</span></div>' for k, v in cond),
                    unsafe_allow_html=True)
    with st.container(border=True):
        st.markdown('<div class="side-title">알아 둘 한계</div>', unsafe_allow_html=True)
        st.markdown("""<ul class="lim" style="padding-left:18px;margin:0">
<li>학습한 성장곡선이 3개뿐이라 오차가 큽니다.</li>
<li>위 조건을 벗어나면 예측을 믿기 어렵습니다.</li>
<li>4시간 이후는 실험으로 확인하지 않았습니다.</li>
<li>가스 센서 값은 이번 예측에 쓰지 않았습니다.</li>
</ul>""", unsafe_allow_html=True)
    with st.container(border=True):
        st.markdown('<div class="side-title">모르는 말이 있나요?</div>', unsafe_allow_html=True)
        st.caption("용어 사전과 자주 묻는 질문을 검색할 수 있습니다.")
        st.page_link(pages["guide"], label="용어 · 질문 찾기 →")

st.divider()
st.caption("© 2026 효모실험실 · 창의주제탐구 프로젝트")
