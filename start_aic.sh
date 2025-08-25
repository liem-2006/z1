#!/usr/bin/env bash
set -euo pipefail

# ==== CONFIG — CHỈNH LẠI CHO PHÙ HỢP MÁY CỦA BẠN ====
PROJECT_DIR="/data/AIC/z1"          # path dự án (đổi lại nếu khác)
CONDA_ENV="aic"                      # tên env conda
export HF_HOME="/data/AIC/hf-cache"  # (tuỳ chọn) cache HF để load model nhanh
FO_ADDR="127.0.0.1"
FO_PORT="5151"
# =====================================================

# ---- tìm & kích hoạt conda ----
if command -v conda >/dev/null 2>&1; then
  true
elif [ -f "$HOME/anaconda3/etc/profile.d/conda.sh" ]; then
  # thường khi cài Anaconda trong $HOME
  source "$HOME/anaconda3/etc/profile.d/conda.sh"
elif [ -f "/opt/conda/etc/profile.d/conda.sh" ]; then
  # khi chạy trên máy cài conda ở /opt/conda (docker, HPC…)
  source "/opt/conda/etc/profile.d/conda.sh"
else
  echo "[ERROR] Không tìm thấy conda. Hãy cài Anaconda/Miniconda và đảm bảo 'conda' có trong PATH."
  exit 1
fi

if ! conda activate "$CONDA_ENV" 2>/dev/null; then
  echo "[ERROR] Không activate được env '$CONDA_ENV'. Hãy tạo/env đúng tên rồi thử lại:"
  echo "       conda create -n $CONDA_ENV python=3.10 -y"
  exit 1
fi

# ---- vào thư mục dự án ----
cd "$PROJECT_DIR"

# ---- in info nhanh ----
python - <<'PY'
import sys, torch
try:
    import fiftyone
    print(f"python: {sys.executable}")
    print(f"torch : {torch.__version__} | cuda: {torch.cuda.is_available()}")
    import transformers
    print(f"transformers: {transformers.__version__}")
    print(f"fiftyone: {fiftyone.__version__}")
except Exception as e:
    print("[WARN] Quick imports failed:", e)
PY

# ---- preflight checks ----
echo "[INFO] Running preflight checks..."
python preflight.py
echo "[OK] Preflight passed."

# ---- chạy app truy vấn (mở popup browser) ----
# run_retrieval_app.py đã tự mở browser; nếu cần, bạn vẫn có thể copy URL in ra
echo "[INFO] Starting retrieval app on http://${FO_ADDR}:${FO_PORT} ..."
python run_retrieval_app.py
