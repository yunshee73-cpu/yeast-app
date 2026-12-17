# 효모 생장 측정 도구

분광광도계 없이, 발효 가스 센서값으로 효모 생장률을 구하는 Streamlit 앱입니다.

## 화면 8개
홈 · 실험 설계 · 장치 만들기 · 측정 입력 · 실험 데이터 · 성장곡선 · 조건 비교 · 실험 기록

## 아이패드에서 올리는 법 (GitHub → Streamlit)
1. github.com 에서 새 저장소 만들기 (Public)
2. **Add file → Upload files** 로 이 폴더 안의 파일을 전부 올리기
   - `app.py`, `utils.py`, `requirements.txt`, `README.md`
   - `app_pages` 폴더, `data` 폴더, `.streamlit` 폴더
3. share.streamlit.io 에서 **New app** → 저장소 고르기 → Main file `app.py`
4. 1~2분 뒤 `*.streamlit.app` 주소로 열림

고칠 때는 GitHub에서 파일을 열고 연필(✏️) → Commit 하면 앱이 저절로 다시 배포됩니다.

## AI 모델 바꾸기
코랩에서 만든 `yeast_model.json` 을 `app.py` 옆에 올리면 그 모델을 씁니다.
없으면 예시 모델로 돌아가고, 화면에 "예시 모델" 경고가 뜹니다.

## 내 컴퓨터에서 돌리기
```
pip install -r requirements.txt
python -m streamlit run app.py
```
