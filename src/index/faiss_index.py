import numpy as np, faiss
from pathlib import Path
def build_index(features: np.ndarray):
    x = features.astype("float32")
    faiss.normalize_L2(x)
    index = faiss.IndexFlatIP(x.shape[1])
    index.add(x)
    return index
def save_index(index, path: str):
    p = Path(path); p.parent.mkdir(parents=True, exist_ok=True)
    faiss.write_index(index, str(p))
def load_index(path: str):
    return faiss.read_index(str(path))
