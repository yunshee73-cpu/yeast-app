import pandas as pd
import streamlit as st
from utils import GAS_MAX, page_style

page_style()
st.title("장치 만들기")
st.caption("부품 → 배선 → 코드 → 점검까지 한 화면에 있습니다.")

st.subheader("1. 부품")
st.dataframe(pd.DataFrame({
    "부품": ["아두이노 우노", "MQ-135 가스 센서", "NTC 온도 센서", "점퍼선 / 브레드보드", "USB 케이블"],
    "개수": ["1", "2", "2", "—", "1"],
    "쓰임": ["값 읽기", "발효 기체", "물 온도", "연결", "노트북 연결"],
}), width="stretch", hide_index=True)
st.caption("아두이노 1대에 센서 2쌍이 들어갑니다. 비커 6개면 3대가 필요해요.")

st.subheader("2. 배선")
c1, c2 = st.columns([1, 1])
with c1:
    st.dataframe(pd.DataFrame({
        "센서": ["MQ-135 ① AO", "온도 ① AO", "MQ-135 ② AO", "온도 ② AO", "VCC 전부", "GND 전부"],
        "핀": ["A0", "A1", "A2", "A3", "5V", "GND"],
    }), width="stretch", hide_index=True)
with c2:
    st.info("센서는 **뚜껑 안쪽**에, 물에서 최대한 멀리 다세요. 물방울이 닿으면 값이 튑니다.")
    st.info("비커는 뚜껑을 **닫아야** 기체가 쌓여요.")

st.subheader("3. 아두이노 코드")
CODE = '''// 효모 발효 측정 — MQ-135 2개 + NTC 온도 센서 2개
// 1분마다 "가스①,온도①,가스②,온도②" 한 줄을 보냅니다.

const int PIN_GAS[2]  = {A0, A2};
const int PIN_TEMP[2] = {A1, A3};

const float R_FIXED = 10000.0;   // 모듈 고정저항 10kΩ
const float R0      = 10000.0;   // 25°C 일 때 NTC 저항
const float B_VALUE = 3950.0;    // NTC B값
const float T0_K    = 298.15;

// 온도가 거꾸로 나오면 true 로 바꾸세요 (센서별로 따로)
const bool NTC_TO_VCC[2] = {false, false};
const bool TEST_MODE = false;    // 센서 없이 확인할 때 true

const int  SAMPLES  = 10;
const long INTERVAL = 60000;     // 1분마다
unsigned long lastSend = 0;

void setup() { Serial.begin(9600); }

float readAvg(int pin) {
  long sum = 0;
  for (int i = 0; i < SAMPLES; i++) { sum += analogRead(pin); delay(2); }
  return (float)sum / SAMPLES;
}

float readTempC(int n) {
  float raw = readAvg(PIN_TEMP[n]);
  if (raw < 1.0 || raw > 1022.0) return -999.0;   // 선 빠짐/합선
  float rNtc = NTC_TO_VCC[n] ? R_FIXED * (1023.0 - raw) / raw
                             : R_FIXED * raw / (1023.0 - raw);
  float invT = 1.0 / T0_K + (1.0 / B_VALUE) * log(rNtc / R0);
  return (1.0 / invT) - 273.15;
}

void loop() {
  if (millis() - lastSend < INTERVAL) return;
  lastSend = millis();
  for (int n = 0; n < 2; n++) {
    float gas, tempC;
    if (TEST_MODE) {
      gas   = 440.0 + (millis() / 60000.0) * (8.0 + n * 4) + random(-3, 4);
      tempC = 30.0 + random(-5, 6) / 10.0;
    } else {
      gas   = readAvg(PIN_GAS[n]);
      tempC = readTempC(n);
    }
    Serial.print(gas, 0); Serial.print(',');
    Serial.print(tempC, 1);
    if (n == 0) Serial.print(',');
  }
  Serial.println();
}
'''
st.code(CODE, language="cpp")
st.download_button("코드 내려받기 (.ino)", CODE.encode("utf-8"),
                   file_name="yeast_sensor.ino", type="primary")
st.caption("아두이노 IDE → 파일 열기 → 업로드 → 시리얼 모니터(9600)")

st.subheader("4. 잘 되는지 점검")
check = pd.DataFrame({
    "확인할 것": ["예열 시간 (분)", "기준값 (공기 중)", "입김 불었을 때 최고값", "회복까지 걸린 시간 (분)"],
    "기준": ["30 이상", "300~500", "기준값 +30 이상", "3 이내"],
    "내 값": [None, None, None, None],
})
res = st.data_editor(check, width="stretch", hide_index=True, disabled=["확인할 것", "기준"],
                     column_config={"내 값": st.column_config.NumberColumn(format="%g")})

v = res["내 값"]
if v.notna().all():
    base, peak = float(v.iloc[1]), float(v.iloc[2])
    ok = float(v.iloc[0]) >= 30 and (peak - base) >= 30 and float(v.iloc[3]) <= 3
    if ok:
        st.success(f"**통과** — 입김에 {peak - base:.0f} 만큼 올라갔어요. 실험을 시작해도 됩니다.")
    else:
        st.warning("기준을 못 넘은 항목이 있어요. 예열을 더 하거나 배선을 확인하세요.")
else:
    st.caption("네 칸을 모두 채우면 통과 여부를 알려드려요.")

st.info("입김을 불면 값이 **올라갔다가** 원래대로 **돌아와야** 정상입니다. "
        f"값이 {GAS_MAX} 근처에 붙어 있으면 센서가 포화된 것이라 실험에 쓸 수 없어요.")
st.info("손으로 온도 센서를 감쌌을 때 숫자가 **내려가면** 코드의 `NTC_TO_VCC` 를 `true` 로 바꾸세요.")
