import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))   # 바깥의 utils.py를 찾기 위해

import streamlit as st

from utils import page_style

page_style()
st.markdown('<div class="crumb">홈 › 안내</div>', unsafe_allow_html=True)
st.title("용어 사전 · 자주 묻는 질문")
st.caption("궁금한 말을 검색하면 용어 사전과 자주 묻는 질문에서 함께 찾아 줍니다.")

# ── 1. 내용 ───────────────────────────────────────────────
terms = [
    ("OD (탁도)", "Optical Density", "액체가 얼마나 뿌연지 나타내는 값입니다. 효모가 많을수록 뿌옇고 OD가 커집니다."),
    ("MQ-135", "가스 센서", "발효로 생긴 기체에 반응해 0~1023 사이 숫자를 내는 센서입니다. CO₂만 골라 재지는 못해서, 발효가 얼마나 활발한지 보여 주는 지표로 씁니다."),
    ("발효 가스 지표", "Gas index", "CO₂ 농도가 아니라, 발효로 생긴 기체에 센서가 반응한 정도입니다. 실험을 시작할 때의 값을 기준으로 얼마나 올라갔는지 봅니다."),
    ("기준값", "Baseline", "효모를 넣기 전, 공기 중에서 잰 센서 값입니다. 가스값에서 이 값을 빼면 센서마다 다른 기본값의 영향이 줄어듭니다."),
    ("교차검증", "Cross validation", "데이터가 적을 때 정확도를 재는 방법입니다. 조건 하나를 빼고 나머지로 배운 뒤, 뺀 조건을 맞혀 보는 식으로 반복합니다."),
    ("성장곡선", "Growth curve", "시간에 따라 효모가 얼마나 자랐는지 그린 그래프입니다. 보통 S자 모양입니다."),
    ("Gompertz 모델", "Gompertz model", "S자 성장곡선을 나타내는 수학 공식입니다. A, μm, λ 세 숫자로 곡선 모양이 정해집니다."),
    ("지연기 (λ)", "Lag phase", "효모가 새 환경에 적응하느라 거의 자라지 않는 처음 시간입니다."),
    ("최대 생장 속도 (μm)", "Max growth rate", "효모가 가장 빠르게 자랄 때의 속도입니다."),
    ("예열", "Burn-in", "가스 센서를 미리 켜 두어 값이 안정되게 하는 과정입니다. 예열하지 않으면 값이 계속 변합니다."),
    ("R²", "결정계수", "공식이 실제 데이터를 얼마나 잘 설명하는지 나타냅니다. 1에 가까울수록 잘 맞습니다."),
    ("RMSE", "평균 제곱근 오차", "예측값과 실제값이 평균적으로 얼마나 다른지 나타냅니다. 작을수록 정확합니다."),
    ("선형회귀", "Linear Regression", "입력과 결과 사이의 관계를 직선(일차식)으로 나타내는 AI 방법입니다. 데이터가 적을 때도 쓰기 좋고, 결과를 설명하기 쉽습니다."),
    ("학습 범위", "Training range", "AI가 배운 데이터의 조건 범위입니다. 이 범위를 벗어나면 예측을 믿기 어렵습니다."),
]
faq = [
    ("가스 센서를 만들었는데 왜 예측에 쓰지 않나요?", "실험에서 가스값이 뚜껑을 닫아 뒀는데도 오르내려서, 넣었을 때 오히려 예측 오차가 커졌습니다. 습도와 예열 부족이 원인으로 보입니다. 자세한 내용은 '④ AI 학습'에 있습니다."),
    ("내가 측정한 값을 넣을 수 있나요?", "이 웹앱은 미리 학습해 둔 AI로 예측만 합니다. 측정값을 넣는 기능은 없습니다. 'AI 성장곡선 예측'에서 포도당 양만 정하면 됩니다."),
    ("발효 가스 지표가 올라가면 효모가 많이 자란 건가요?", "성장 초기에는 대체로 그렇습니다. 하지만 효모가 다 자란 뒤에도 당이 남아 있으면 발효 기체는 계속 나옵니다. 그래서 성장곡선 분석에서는 OD 값을 함께 확인합니다."),
    ("가스값이 1023에서 더 오르지 않습니다.", "센서가 잴 수 있는 최대치에 닿은 거입니다. 그 뒤의 값은 실제보다 작게 기록되니 분석에 쓰면 안 됩니다. 포도당이 많은 비커에서 생기기 쉽습니다."),
    ("AI는 어떤 방법을 쓰나요?", "선형회귀를 씁니다. 학습한 성장곡선이 3개뿐이라 복잡한 방법보다 단순한 방법이 더 안정적입니다. 포도당 양을 넣으면 최대 성장량·최대 성장 속도·지연기를 계산하고, 그 숫자를 Gompertz 공식에 넣어 곡선을 그립니다."),
    ("AI 예측에 경고가 뜹니다.", "AI가 배우지 않은 포도당 양을 넣었기 때문입니다. 예측은 보여 주지만 정확하지 않을 수 있으니 참고로만 보세요."),
]

# ── 2. 검색 ───────────────────────────────────────────────
q = st.text_input("검색", placeholder="예: 지연기, 기준값, 1023", label_visibility="collapsed").strip()
found_terms = [t for t in terms if not q or q.lower() in " ".join(t).lower()]
found_faq = [f for f in faq if not q or q.lower() in " ".join(f).lower()]
if q and not found_terms and not found_faq:
    st.caption("찾는 내용이 없습니다. 다른 말로 검색해 보세요.")

# ── 3. 용어 사전 ──────────────────────────────────────────
if found_terms:
    st.markdown("##### 용어 사전")
    cols = st.columns(2)
    for i, (name, en, desc) in enumerate(found_terms):
        with cols[i % 2]:
            with st.container(border=True):
                st.markdown(f"**{name}**  <span style='color:#8C9792;font-size:12px'>{en}</span>", unsafe_allow_html=True)
                st.caption(desc)

# ── 4. 자주 묻는 질문 ─────────────────────────────────────
if found_faq:
    st.markdown("##### 자주 묻는 질문")
    for qn, ans in found_faq:
        with st.expander(qn, expanded=bool(q)):
            st.write(ans)
