#!/bin/bash
# ============================================================
#  효모 앱 실행 (맥) - 이 파일을 더블클릭하세요
#  처음 실행: .venv를 만들고 필요한 도구를 설치해요 (2~5분)
#  다음부터: 바로 앱이 켜져요
# ============================================================
cd "$(dirname "$0")"

# Streamlit 첫 실행 때 이메일 묻는 질문 건너뛰기
mkdir -p "$HOME/.streamlit"
[ -f "$HOME/.streamlit/credentials.toml" ] || printf '[general]\nemail = ""\n' > "$HOME/.streamlit/credentials.toml"

if [ ! -f ".venv/installed.txt" ]; then
  echo ""
  echo "[처음 실행] 필요한 도구를 설치해요. 2~5분 걸려요..."
  echo ""
  if [ ! -x ".venv/bin/python" ]; then
    python3 -m venv .venv || { echo "python3를 찾을 수 없어요. python.org에서 설치해 주세요."; read -p "엔터를 누르면 닫혀요"; exit 1; }
  fi
  .venv/bin/python -m pip install --upgrade pip
  .venv/bin/python -m pip install --no-cache-dir -r requirements.txt || { echo ""; echo "설치 중 오류가 났어요. 위 빨간 글씨를 캡처해서 보내 주세요."; read -p "엔터를 누르면 닫혀요"; exit 1; }
  echo ok > .venv/installed.txt
fi

echo ""
echo "앱을 켜요. 브라우저가 열리면 사용하세요."
echo "끄려면 이 창에서 Control + C 를 누르거나 창을 닫으세요."
echo ""
.venv/bin/python -m streamlit run app.py
