# 효모실험실 — 발효 가스로 읽는 효모의 성장

포도당 양을 넣으면 효모 성장곡선을 예측하는 웹앱이에요.
2026-12-16에 직접 한 실험 데이터로 학습한 선형회귀 모델을 씁니다.

## 실행
```
pip install -r requirements.txt
streamlit run app.py
```

## 폴더
- `app.py` — 메뉴
- `app_pages/` — 화면
- `data/main_experiment.csv` — 본실험 측정값
- `yeast_model.json` — 학습한 AI 모델
- `arduino/` — 측정 장치 아두이노 코드
