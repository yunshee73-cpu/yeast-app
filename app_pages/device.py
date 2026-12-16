import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))   # 바깥의 utils.py를 찾기 위해

from pathlib import Path

import pandas as pd
import streamlit as st

from utils import page_style

page_style()
st.markdown("""
<style>
.sec { display: flex; align-items: center; gap: 10px; margin: 26px 0 8px; }
.sec .no { width: 30px; height: 30px; border-radius: 50%; background: #0F6B5C; color: #fff;
           font-weight: 800; display: flex; align-items: center; justify-content: center; font-size: 15px; }
.sec .t { font-size: 19px; font-weight: 800; }
.box ul { margin: 0; padding-left: 18px; }
.box li { margin-bottom: 4px; font-size: 14.5px; }
</style>
""", unsafe_allow_html=True)


def section(no, title):
    st.markdown(f'<div class="sec"><div class="no">{no}</div><div class="t">{title}</div></div>',
                unsafe_allow_html=True)


st.markdown('<div class="crumb">홈 › AI는 이렇게 만들었습니다</div>', unsafe_allow_html=True)
st.title("① 측정 장치")
st.caption("효모가 만드는 발효 기체를 재려고 직접 만든 장치입니다. 비커 뚜껑에 가스 센서(MQ-135)와 온도센서를 달고, "
           "아두이노 1개에 비커 2개씩 연결했습니다. 같은 장치를 만들어 보고 싶은 사람을 위해 만드는 방법을 적어 뒀습니다.")

# ── 1. 부품 ───────────────────────────────────────────────
section(1, "부품 준비하기")
parts = pd.DataFrame([
    ("아두이노 우노", "3개", "1개에 비커 2개"),
    ("MQ-135 가스센서 모듈", "6개", "비커마다 1개"),
    ("NTC 온도센서 모듈 (고릴라셀)", "6개", "비커마다 1개"),
    ("미니 브레드보드", "3개", "5V · GND를 여러 센서에 나눠 주는 용도"),
    ("점퍼선 (암-수, 수-수)", "약 40개", "센서 1개에 3개씩 + 여유"),
    ("USB 케이블", "3개", "아두이노 ↔ 노트북"),
    ("뚜껑 있는 비커", "6개", "장치 비커. OD 비커 6개는 뚜껑이 없어도 됩니다"),
    ("글루건 또는 실리콘 · 테이프", "조금", "뚜껑 구멍 틈 막기"),
], columns=["부품", "개수 (비커 6개 기준)", "설명"])
st.dataframe(parts, hide_index=True, use_container_width=True)

# ── 2. 연결 ───────────────────────────────────────────────
section(2, "선 연결하기")
st.caption("아두이노 1개 기준입니다. 나머지 2개도 똑같이 연결하면 됩니다. 모든 센서의 VCC는 5V, GND는 GND에 연결합니다. "
           "아두이노에는 5V 핀이 하나라서, 브레드보드에 5V와 GND를 꽂아 여러 센서에 나눠 줍니다.")

left, right = st.columns([1, 1.15], gap="large")
with left:
    wiring = pd.DataFrame([
        ("비커 A", "MQ-135", "AO", "A0"),
        ("비커 A", "온도센서", "AO (OUT)", "A1"),
        ("비커 B", "MQ-135", "AO", "A2"),
        ("비커 B", "온도센서", "AO (OUT)", "A3"),
        ("모든 센서", "공통", "VCC", "5V (브레드보드 + 줄)"),
        ("모든 센서", "공통", "GND", "GND (브레드보드 − 줄)"),
    ], columns=["비커", "센서", "센서 핀", "아두이노 핀"])
    st.dataframe(wiring, hide_index=True, use_container_width=True)
    st.caption("다른 핀에 꽂았다면 아두이노 코드 맨 위의 핀 번호만 바꾸면 됩니다.")
with right:
    st.markdown("""
<svg viewBox="0 0 460 250" width="100%" style="background:#fff;border:1px solid #E2E6E1;border-radius:12px">
  <rect x="20" y="70" width="120" height="120" rx="10" fill="#0F6B5C"/>
  <text x="80" y="62" font-size="13" text-anchor="middle" fill="#15201C" font-weight="700">아두이노</text>
  <g font-size="12" fill="#fff" font-family="sans-serif">
    <text x="30" y="92">5V</text><text x="30" y="112">GND</text>
    <text x="30" y="139">A0</text><text x="30" y="155">A1</text>
    <text x="30" y="171">A2</text><text x="30" y="187">A3</text>
  </g>
  <rect x="175" y="20" width="40" height="215" rx="6" fill="#F4F6F4" stroke="#D5DBD6"/>
  <line x1="185" y1="28" x2="185" y2="228" stroke="#C4553D" stroke-width="3"/>
  <line x1="205" y1="28" x2="205" y2="228" stroke="#3E4A45" stroke-width="3"/>
  <text x="195" y="14" font-size="11" text-anchor="middle" fill="#5F6B66">브레드보드</text>
  <path d="M140 88 H185" stroke="#C4553D" stroke-width="2.5"/>
  <path d="M140 108 H205" stroke="#3E4A45" stroke-width="2.5"/>
  <g font-size="12" font-family="sans-serif">
    <rect x="290" y="22" width="150" height="44" rx="8" fill="#FBF0DF" stroke="#E4D3B4"/>
    <text x="300" y="40" font-weight="700" fill="#15201C">비커 A · MQ-135</text><text x="300" y="57" fill="#5F6B66">AO → A0</text>
    <rect x="290" y="74" width="150" height="44" rx="8" fill="#E2F0EC" stroke="#BFDCD2"/>
    <text x="300" y="92" font-weight="700" fill="#15201C">비커 A · 온도센서</text><text x="300" y="109" fill="#5F6B66">AO → A1</text>
    <rect x="290" y="134" width="150" height="44" rx="8" fill="#FBF0DF" stroke="#E4D3B4"/>
    <text x="300" y="152" font-weight="700" fill="#15201C">비커 B · MQ-135</text><text x="300" y="169" fill="#5F6B66">AO → A2</text>
    <rect x="290" y="186" width="150" height="44" rx="8" fill="#E2F0EC" stroke="#BFDCD2"/>
    <text x="300" y="204" font-weight="700" fill="#15201C">비커 B · 온도센서</text><text x="300" y="221" fill="#5F6B66">AO → A3</text>
  </g>
  <g stroke="#C4553D" stroke-width="1.5" fill="none">
    <path d="M185 44 H290"/><path d="M185 96 H290"/><path d="M185 156 H290"/><path d="M185 208 H290"/>
  </g>
  <g stroke="#3E4A45" stroke-width="1.5" fill="none" stroke-dasharray="4 3">
    <path d="M205 52 H290"/><path d="M205 104 H290"/><path d="M205 164 H290"/><path d="M205 216 H290"/>
  </g>
  <text x="230" y="246" font-size="10.5" text-anchor="middle" fill="#8C9792">빨강: 5V · 검정 점선: GND · 신호선(AO)은 표 참고</text>
</svg>
""", unsafe_allow_html=True)

st.caption("MQ-135는 안에 히터가 있어서 전기를 많이 씁니다. 아두이노 1개에 MQ-135 2개까지는 노트북 USB 전원으로 괜찮습니다. "
           "값이 이상하게 흔들리면 USB 허브 대신 노트북에 직접 꽂아 보세요.")

# ── 3. 코드 ───────────────────────────────────────────────
section(3, "아두이노 코드 올리기")
code_path = Path(__file__).parent.parent / "arduino" / "yeast_sensor_2ch" / "yeast_sensor_2ch.ino"
code = code_path.read_text(encoding="utf-8") if code_path.exists() else "// 코드 파일을 찾을 수 없습니다."
st.markdown("""<div class="explain box"><ul>
<li>아두이노 IDE를 열고 코드를 붙여 넣거나, 아래 버튼으로 내려받은 파일을 여세요.</li>
<li><b>도구 → 보드</b>에서 Arduino Uno, <b>도구 → 포트</b>에서 연결한 아두이노를 고르세요.</li>
<li><b>업로드(→)</b>를 누르고, <b>시리얼 모니터</b>를 열어 속도를 <b>9600</b>으로 맞추세요.</li>
<li>2초마다 <code>A gas=452 temp=30.1 | B gas=448 temp=30.0</code> 같은 줄이 보이면 성공입니다.</li>
</ul></div>""", unsafe_allow_html=True)
st.write("")
st.download_button("코드 파일 내려받기 (yeast_sensor_2ch.ino)", code, file_name="yeast_sensor_2ch.ino",
                   mime="text/plain")
with st.expander("코드 보기 · 복사하기"):
    st.code(code, language="cpp")
st.caption("아두이노마다 어느 비커를 A, B로 연결했는지 이름표를 붙여 두세요. 예) 아두이노 1: A = 1-0g-가스, B = 2-2g-가스")

# ── 4. 뚜껑 ───────────────────────────────────────────────
section(4, "뚜껑에 센서 달기")
st.markdown("""<div class="explain box"><ul>
<li>뚜껑에 MQ-135 머리가 들어갈 만큼 구멍을 뚫고, 센서가 비커 <b>안쪽을 향하게</b> 끼우세요.</li>
<li>센서 끝과 액체 표면 사이 거리를 <b>모든 비커에서 같게</b> 맞추세요. 액체에 닿으면 안 됩니다.</li>
<li>온도센서도 뚜껑 안쪽에 붙이세요. 액체에 닿지 않게 하세요.</li>
<li>구멍 틈은 글루건이나 테이프로 막으세요. 틈이 있으면 발효 기체가 새서 값이 덜 올라갑니다.</li>
</ul></div>""", unsafe_allow_html=True)

# ── 5. 작동 확인 ──────────────────────────────────────────
section(5, "작동 확인하기")
st.caption("실험 전에 센서마다 한 번씩 확인하세요. 이번 실험에서는 예열과 기준값 기록을 충분히 하지 못했는데, "
           "그 점이 결과에 영향을 준 것으로 보입니다 (④ AI 학습 참고).")
checks = pd.DataFrame([
    ("예열", "전원을 켜고 20~30분 기다리세요.", "값이 거의 변하지 않으면 준비 완료"),
    ("기준값", "효모를 넣기 전, 공기 중에서 값을 적으세요.", "보통 400~500 근처 (센서마다 조금씩 다릅니다)"),
    ("가스 반응", "센서에 입김을 부세요.", "값이 확 올랐다가 천천히 내려오면 정상"),
    ("온도 반응", "온도센서를 손으로 감싸세요.", "온도가 올라가면 정상"),
], columns=["확인", "하는 방법", "정상이면"])
st.dataframe(checks, hide_index=True, use_container_width=True)

with st.expander("값이 이상할 때"):
    st.markdown("""
- **temp=-99.9가 나옵니다** — 온도센서 선이 빠졌거나 다른 핀에 꽂혔습니다.
- **손으로 감쌌는데 온도가 내려갑니다** — 코드의 `NTC_TO_VCC`를 `true`로 바꾸고 다시 올리세요.
- **온도가 실온과 10℃ 넘게 다릅니다** — 모듈의 저항값이나 B값이 다릅니다. 설명서에 적힌 값으로 `R_FIXED`, `R0`, `B_VALUE`를 바꾸세요.
- **gas가 0이나 1023에서 안 움직입니다** — AO 선과 5V · GND 연결을 확인하세요.
- **gas가 계속 내려가기만 합니다** — 예열이 덜 된 것입니다. 더 기다리세요.
- **시리얼 모니터에 글자가 깨집니다** — 속도가 9600인지 확인하세요.
""")
