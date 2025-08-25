#!/usr/bin/env bash
# Double-clickable starter for macOS (Terminal opens automatically)
set -euo pipefail

# ====== CONFIG (chỉnh lại cho máy bạn) ======
PROJECT_DIR="$HOME/AIC/z1"           # thư mục project
CONDA_ENV="aic"                       # tên env
export HF_HOME="$HOME/AIC/hf-cache"   # (tuỳ chọn) cache HuggingFace
FO_ADDR="127.0.0.1"
FO_PORT="5151"
# ===========================================

# ---- tìm & kích hoạt conda (zsh/bash) ----
# Thử phổ biến: Miniconda/Anaconda user-local
if [ -f "$HOME/miniconda3/etc/profile.d/conda.sh" ]; then
  source "$HOME/miniconda3/etc/profile.d/conda.sh"
elif [ -f "$HOME/anaconda3/etc/profile.d/conda.sh" ]; then
  source "$HOME/anaconda3/etc/profile.d/conda.sh"
# Homebrew (nếu cài conda bằng brew)
elif [ -f "/opt/homebrew/Caskroom/miniconda/base/etc/profile.d/conda.sh" ]; then
  source "/opt/homebrew/Caskroom/miniconda/base/etc/profile.d/conda.sh"
# Fallback: conda đã có trong PATH
elif command -v conda >/dev/null 2>&1; then
  # shellcheck disable=SC1090
  eval "$(conda shell.bash hook)"
else
  echo "[ERROR] Không tìm thấy conda. Cài Miniconda/Anaconda và chạy 'conda init zsh' trước."
  read -n 1 -s -r -p "Press any key to exit..."
  exit 1
fi

if ! conda activate "$CONDA_ENV" 2>/dev/null; then
  echo "[ERROR] Không activate được env '$CONDA_ENV'. Tạo env trước:"
  echo "       conda create -n $CONDA_ENV python=3.10 -y"
  read -n 1 -s -r -p "Press any key to exit..."
  exit 1
fi

cd "$PROJECT_DIR"

echo "[INFO] Preflight checks..."
python preflight.py || { echo "[ERROR] Preflight failed"; read -n 1 -s -r -p "Press any key to exit..."; exit 1; }

echo "[INFO] Launching retrieval app at http://${FO_ADDR}:${FO_PORT} ..."
python run_retrieval_app.py

echo "[INFO] App closed."
read -n 1 -s -r -p "Press any key to exit..."
