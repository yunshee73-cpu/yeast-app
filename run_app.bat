@echo off
rem ============================================================
rem  Yeast app launcher for Windows - just double-click this file
rem  First run: creates .venv and installs packages (2-5 min)
rem  Next runs: starts the app right away
rem ============================================================
cd /d "%~dp0"

rem --- 1. find Python ---
set "PY="
where py >nul 2>nul && set "PY=py"
if not defined PY (where python >nul 2>nul && set "PY=python")
if not defined PY goto nopython

rem --- 2. skip the Streamlit e-mail question on first run ---
if not exist "%USERPROFILE%\.streamlit\credentials.toml" (
  if not exist "%USERPROFILE%\.streamlit" mkdir "%USERPROFILE%\.streamlit"
  > "%USERPROFILE%\.streamlit\credentials.toml" (
    echo [general]
    echo email = ""
  )
)

rem --- 3. first run only: make .venv and install packages ---
if not exist ".venv\installed.txt" (
  echo.
  echo [First run] Installing packages. This takes 2-5 minutes...
  echo.
  if not exist ".venv\Scripts\python.exe" (
    %PY% -m venv .venv
    if errorlevel 1 goto nopython
  )
  ".venv\Scripts\python.exe" -m pip install --upgrade pip
  ".venv\Scripts\python.exe" -m pip install -r requirements.txt
  if errorlevel 1 goto fail
  echo ok> ".venv\installed.txt"
)

rem --- 4. start the app ---
echo.
echo Starting the app. A browser window will open.
echo To stop the app, close this black window.
echo.
".venv\Scripts\python.exe" -m streamlit run app.py
pause
goto :eof

:nopython
echo.
echo Python was not found.
echo Install it from https://www.python.org/downloads/
echo On the first install screen, CHECK "Add python.exe to PATH".
echo Then double-click this file again.
echo.
pause
goto :eof

:fail
echo.
echo Package install failed. Take a screenshot of the red text above and send it.
echo.
pause
