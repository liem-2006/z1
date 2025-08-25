# -*- coding: utf-8 -*-
import os, sys, json
import pandas as pd

def ok(p): return os.path.exists(p)

def fail(msg):
    print("[ERROR]", msg)
    sys.exit(1)

def info(msg):
    print("[INFO]", msg)

# đường dẫn cơ bản
PROJ = r"E:\AIC\z1"
CFG  = os.path.join(PROJ, "config.yaml")
CACHE_DIR = os.path.join(PROJ, "cache")
MAPPER = os.path.join(CACHE_DIR, "mapper.csv")
FAISS  = os.path.join(CACHE_DIR, "faiss.index")

# 1) python / env
try:
    import torch, fiftyone
    print("python:", sys.executable)
    print("torch:", torch.__version__, "| cuda:", torch.cuda.is_available())
    print("fiftyone:", fiftyone.__version__)
except Exception as e:
    fail(f"Missing core packages: {e}")

# 2) config.yaml
if not ok(CFG):
    fail(f"Missing config.yaml at {CFG}")

# 3) cache dir + files
if not ok(CACHE_DIR):
    fail(f"Missing cache dir: {CACHE_DIR} (run Step 6/7 first)")
if not ok(MAPPER):
    fail(f"Missing mapper.csv at {MAPPER} (run Step 6/7 to build mapping)")
if not ok(FAISS):
    fail(f"Missing faiss.index at {FAISS} (run Step 6/7 to build index)")

# 4) quick sanity of mapper
try:
    df = pd.read_csv(MAPPER, nrows=5)
    need = {"video_id","frame_id","filepath"}
    if not need.issubset(df.columns):
        fail(f"mapper.csv must have columns: {need}")
    info(f"mapper.csv ok: {MAPPER}")
except Exception as e:
    fail(f"Cannot read mapper.csv: {e}")

# 5) FiftyOne dataset must exist: AIC-Full-Prepared
try:
    import fiftyone as fo
    DS_NAME = "AIC-Full-Prepared"
    names = set(fo.list_datasets())
    if DS_NAME not in names:
        fail(f"FiftyOne dataset '{DS_NAME}' not found. Please run the dataset-build step once.")
    else:
        info(f"Found FiftyOne dataset: {DS_NAME}")
except Exception as e:
    fail(f"FiftyOne error: {e}")

# 6) Optional: check HF cache dir
hf_home = os.environ.get("HF_HOME", None)
if hf_home:
    info(f"HF_HOME set to: {hf_home}")

print("[OK] Preflight passed.")
sys.exit(0)
