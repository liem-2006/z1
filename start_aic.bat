@echo off
setlocal

REM ---- chỉnh đường dẫn nếu Conda không ở %USERPROFILE% ----
CALL "%ProgramData%\anaconda3\Scripts\activate.bat" aic 2>nul || ^
CALL "%USERPROFILE%\anaconda3\Scripts\activate.bat" aic 2>nul || ^
CALL "C:\ProgramData\anaconda3\Scripts\activate.bat" aic 2>nul

IF ERRORLEVEL 1 (
  echo [ERROR] Could not activate conda env 'aic'. Please open Anaconda Prompt and run: conda activate aic
  pause
  exit /b 1
)

REM ---- optional: đặt cache HF để lần sau load model nhanh hơn ----
set HF_HOME=E:\AIC\hf-cache

REM ---- cd vào project ----
cd /d E:\AIC\z1

echo [INFO] Running preflight checks...
python preflight.py
IF ERRORLEVEL 1 (
  echo [ERROR] Preflight failed. See messages above.
  pause
  exit /b 1
)

echo [INFO] Starting retrieval app...
python run_retrieval_app.py

echo [INFO] App closed.
pause
endlocal
