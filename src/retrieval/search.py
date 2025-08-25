def search(index, query_vec, topk: int=100):
    import numpy as np
    D,I = index.search(query_vec.astype("float32"), topk)
    return I[0].tolist(), D[0].tolist()
