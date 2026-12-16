/* =========================================================
   효모 발효 측정 장치 - 아두이노 1개에 비커 2개
   ---------------------------------------------------------
   비커 A, B 에 각각 MQ-135(가스) + NTC 온도센서를 연결합니다.
   2초마다 시리얼 모니터(9600)에 한 줄씩 보여 줍니다.

     A gas=452 temp=30.1 | B gas=448 temp=30.0

   gas  : 발효 가스 지표 (0~1023, CO2 농도가 아님)
   temp : 온도 (C)
   ========================================================= */

// ---------- 1. 연결한 핀 (다르게 꽂았으면 여기만 바꾸세요) ----------
const int PIN_GAS_A  = A0;   // 비커 A  MQ-135 의 AO
const int PIN_TEMP_A = A1;   // 비커 A  온도센서의 AO(OUT)
const int PIN_GAS_B  = A2;   // 비커 B  MQ-135 의 AO
const int PIN_TEMP_B = A3;   // 비커 B  온도센서의 AO(OUT)

// ---------- 2. 온도센서 설정 (고릴라셀 NTC 기본값) ----------
const float R_FIXED = 10000.0;   // 모듈에 달린 고정저항 10k
const float R0      = 10000.0;   // 25C 일 때 NTC 저항 10k
const float B_VALUE = 3950.0;    // NTC B값
const float T0_K    = 298.15;    // 25C 를 켈빈으로

// 손으로 감쌌는데 온도가 내려가면 이 줄을 true 로 바꾸세요
const bool NTC_TO_VCC = false;

// ---------- 3. 기타 ----------
const int  SAMPLES  = 10;     // 평균 낼 횟수 (값 떨림 줄이기)
const long INTERVAL = 2000;   // 보내는 간격 (밀리초) = 2초

unsigned long lastSend = 0;

// 여러 번 읽어서 평균
float readAvg(int pin) {
  long sum = 0;
  for (int i = 0; i < SAMPLES; i++) {
    sum += analogRead(pin);
    delay(5);
  }
  return sum / (float)SAMPLES;
}

// 아날로그 값 -> 온도(C)
float toCelsius(float adc) {
  if (adc <= 0 || adc >= 1023) return -99.9;   // 선이 빠졌거나 잘못 꽂힘
  float r;
  if (NTC_TO_VCC) r = R_FIXED * (1023.0 / adc - 1.0);
  else            r = R_FIXED / (1023.0 / adc - 1.0);
  float invT = 1.0 / T0_K + log(r / R0) / B_VALUE;
  return 1.0 / invT - 273.15;
}

void printBeaker(const char* name, int pinGas, int pinTemp) {
  int   gas  = (int)(readAvg(pinGas) + 0.5);
  float temp = toCelsius(readAvg(pinTemp));
  Serial.print(name);
  Serial.print(" gas=");
  Serial.print(gas);
  Serial.print(" temp=");
  Serial.print(temp, 1);
}

void setup() {
  Serial.begin(9600);
  Serial.println("yeast sensor 2ch start (warm up 20-30 min)");
}

void loop() {
  if (millis() - lastSend >= INTERVAL) {
    lastSend = millis();
    printBeaker("A", PIN_GAS_A, PIN_TEMP_A);
    Serial.print(" | ");
    printBeaker("B", PIN_GAS_B, PIN_TEMP_B);
    Serial.println();
  }
}
