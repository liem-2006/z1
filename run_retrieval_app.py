# -*- coding: utf-8 -*-
"""
Run interactive retrieval (English only) with live FiftyOne updates (browser popup).
- Loads existing FiftyOne dataset: "AIC-Full-Prepared"
- Uses FAISS index + CLIP encoder from your project
- After each query, updates the FiftyOne view to show top results
"""

import os
import sys
import re
import pandas as pd

import fiftyone as fo
import fiftyone.core.dataset as fod
from fiftyone import ViewField as F
import webbrowser

# --- your project modules ---
from src.config import load_config
from src.index.faiss_index import load_index
from src.encoders.clip_en import ClipTextEncoder
from src.retrieval.search import search

# ================== Tunables ==================
DATASET_NAME = "AIC-Full-Prepared"  # dataset bạn đã build sẵn
ADDRESS      = "127.0.0.1"
PORT         = 5151
TOPK_SINGLE  = 20   # số kết quả khi 1 ý
TOPK_FIRST   = 120  # số seed bước 1 (event-chain)
WINDOW       = 80   # cửa sổ frame ±WINDOW trong cùng video
TOPN_CHAIN   = 20   # số kết quả khi event-chain
# ==============================================


def _split_events_en(text: str):
    """Tách chuỗi sự kiện: '.', 'then', 'after that', 'and then', 'next', ';', ','"""
    seps = r"(?:\bthen\b|\bafter that\b|\band then\b|\bnext\b|\.|;|,)"
    pieces = [p.strip() for p in re.split(seps, text, flags=re.IGNORECASE) if p and p.strip()]
    return pieces


def prepare_search():
    """Preload config, index, mapper, encoder (1 lần)"""
    cfg = load_config("config.yaml")
    index = load_index(cfg["index"]["save_path"])
    mapper = pd.read_csv(os.path.join(cfg["cache_dir"], "mapper.csv"))
    enc = ClipTextEncoder(cfg["encoder"]["model_name"])
    return cfg, index, mapper, enc


def _encode(enc: ClipTextEncoder, text_en: str):
    return enc.encode(text_en)


def _neighbors_in_video(index, mapper, video_id: str, center_frame: int, vec, window: int, topk: int = 5):
    """Chỉ xét frames cùng video trong cửa sổ thời gian quanh center_frame"""
    sub = mapper[mapper["video_id"] == video_id]
    lo, hi = max(1, center_frame - window), center_frame + window
    idxs = set(sub[(sub["frame_id"] >= lo) & (sub["frame_id"] <= hi)].index.tolist())

    # overfetch toàn cục rồi lọc
    Ii, Di = search(index, vec, topk=max(topk * 10, 200))
    pairs = [(i, d) for i, d in zip(Ii, Di) if i in idxs]
    pairs.sort(key=lambda x: x[1], reverse=True)
    return pairs[:topk]


def search_en_single(index, mapper, enc: ClipTextEncoder, query_en: str, topk: int = TOPK_SINGLE) -> pd.DataFrame:
    vec = _encode(enc, query_en)
    I, D = search(index, vec, topk=topk)
    rows = []
    for rank, (i, score) in enumerate(zip(I, D), start=1):
        r = mapper.iloc[i]
        rows.append({
            "rank": rank,
            "video_id": r["video_id"],
            "frame_id": int(r["frame_id"]),
            "score": float(score),
        })
    return pd.DataFrame(rows)


def search_en_event_chain(index, mapper, enc: ClipTextEncoder,
                          query_en: str,
                          topk_first: int = TOPK_FIRST,
                          window: int = WINDOW,
                          topn_return: int = TOPN_CHAIN) -> pd.DataFrame:
    steps = _split_events_en(query_en)
    if len(steps) <= 1:
        return search_en_single(index, mapper, enc, query_en, topk=topn_return)

    vecs = [_encode(enc, s) for s in steps]
    I0, D0 = search(index, vecs[0], topk=topk_first)
    seeds = list(zip(I0, D0))

    scored = []
    for i0, s0 in seeds:
        r0 = mapper.iloc[i0]
        vid, f0 = r0["video_id"], int(r0["frame_id"])
        total = float(s0)
        path = [(i0, float(s0))]
        cur_f = f0
        ok = True
        # mở rộng các bước kế tiếp trong cùng video, gần theo thời gian
        for v in vecs[1:]:
            nbrs = _neighbors_in_video(index, mapper, vid, cur_f, v, window=window, topk=5)
            if not nbrs:
                ok = False
                break
            i_best, s_best = nbrs[0]
            total += float(s_best)
            path.append((i_best, float(s_best)))
            cur_f = int(mapper.iloc[i_best]["frame_id"])
        if ok:
            scored.append((total / len(vecs), path))

    scored.sort(key=lambda x: x[0], reverse=True)

    rows = []
    for rank, (avg, path) in enumerate(scored[:topn_return], start=1):
        i_first = path[0][0]
        r = mapper.iloc[i_first]
        rows.append({
            "rank": rank,
            "video_id": r["video_id"],
            "frame_id": int(r["frame_id"]),
            "score": float(avg),  # dùng 'score' để sort trong FO
            # nếu muốn, có thể thêm 'steps' để debug timeline
            # "steps": [{"frame_id": int(mapper.iloc[i]["frame_id"]), "score": float(s)} for i, s in path]
        })
    return pd.DataFrame(rows)


def update_fo_view_with_results(df: pd.DataFrame, session: fo.Session, dataset: fo.Dataset):
    """
    Cập nhật grid theo kết quả:
    - Set field tạm 'last_score' cho các sample kết quả để sort
    - View = subset theo (video_id, frame_id)
    """
    if df.empty:
        print("No results.")
        session.view = dataset.limit(0)
        return

    # match subset theo cặp (video_id, frame_id)
    vids = [str(v) for v in df["video_id"].tolist()]
    view = dataset.match(F("video_id").is_in(vids))

    # map (video_id, frame_id) -> score
    score_map = {(str(v), int(f)): float(s) for v, f, s in zip(df["video_id"], df["frame_id"], df["score"])}

    # cập nhật last_score cho sample trùng cặp (video_id, frame_id)
    # để tránh quét toàn dataset, chỉ áp cho subset đã match theo video_id
    updated = 0
    for s in view:
        key = (s["video_id"], int(s["frame_id"]))
        if key in score_map:
            s["last_score"] = score_map[key]
            s.save()
            updated += 1

    # view cuối: chỉ lấy đúng các cặp có trong df, sort theo last_score
    # tạo danh sách chính xác cần hiển thị:
    want_pairs = set(score_map.keys())
    view_exact = view.match(F("frame_id").is_in([int(f) for f in df["frame_id"].tolist()]))
    # sort
    session.view = view_exact.sort_by("last_score", reverse=True)
    print(f"Updated view with {updated} samples")


def main():
    # 1) Lấy dataset đã build sẵn
    if DATASET_NAME not in fo.list_datasets():
        print(f"[ERROR] FiftyOne dataset '{DATASET_NAME}' not found. Please build it first.")
        sys.exit(1)
    ds = fod.load_dataset(DATASET_NAME)

    # 2) Mở App (popup browser). Nếu không tự mở, in URL để copy
    sess = fo.launch_app(ds, address=ADDRESS, port=PORT, auto=True)
    try:
        webbrowser.open(sess.url, new=2)  # cố mở tab mới nếu auto không bật
    except Exception:
        pass
    print(f"FiftyOne URL: {sess.url}")

    # 3) Preload cho tìm kiếm
    cfg, index, mapper, enc = prepare_search()
    print("Search is ready. Type English query; multi-event: '.', 'then', 'after that', 'and then', 'next'.")
    print("Type 'end' to quit.")

    # 4) Loop input
    try:
        while True:
            q = input("\nEnter English query (or 'end'): ").strip()
            if q.lower() == "end":
                print("Bye.")
                break

            parts = _split_events_en(q)
            if len(parts) <= 1:
                df = search_en_single(index, mapper, enc, q, TOPK_SINGLE)
            else:
                df = search_en_event_chain(index, mapper, enc, q, TOPK_FIRST, WINDOW, TOPN_CHAIN)

            if not df.empty:
                print("FOUND!!!!")
                # Nếu muốn in ra các thông số khác: print(df.head(min(10, len(df)))[["rank","video_id","frame_id","score"]].to_string(index=False))
            else:
                print("No results")

            update_fo_view_with_results(df, sess, ds)

    except KeyboardInterrupt:
        print("\nInterrupted.")
    finally:
        try:
            sess.close()
        except Exception:
            pass


if __name__ == "__main__":
    main()
