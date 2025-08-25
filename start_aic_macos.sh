#!/usr/bin/env bash
set -euo pipefail

PROJECT_DIR="$HOME/AIC/z1"
CONDA_ENV="aic"
export HF_HOME="$HOME/AIC/hf-cache"

# conda init (zsh/mac)
if [ -f "$HOME/miniconda3/etc/profile.d/conda.sh" ]; then
  source "$HOME/miniconda3/etc/profile.d/conda.sh"
elif [ -f "$HOME/anaconda3/etc/profile.d/conda.sh" ]; then
  source "$HOME/anaconda3/etc/profile.d/conda.sh"
elif [ -f "/opt/homebrew/Caskroom/miniconda/base/etc/profile.d/conda.sh" ]; then
  source "/opt/homebrew/Caskroom/miniconda/base/etc/profile.d/conda.sh"
else
  eval "$(conda shell.bash hook)"
fi

conda activate "$CONDA_ENV"

cd "$PROJECT_DIR"
python preflight.py
python run_retrieval_app.py
