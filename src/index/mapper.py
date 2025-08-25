from pathlib import Path
def build_mapper_from_keyframes(keyframes_dir: str):
    keyframes_dir = Path(keyframes_dir)
    rows = []
    for vdir in sorted([p for p in keyframes_dir.iterdir() if p.is_dir()]):
        video_id = vdir.name
        imgs = sorted([p for p in vdir.iterdir() if p.suffix.lower() in [".jpg",".jpeg",".png"]])
        for img in imgs:
            try:
                frame_id = int(img.stem)
            except ValueError:
                continue
            rows.append((video_id, frame_id, str(img)))
    return rows
def save_mapper_csv(rows, out_csv: str):
    from pandas import DataFrame
    p = Path(out_csv)
    p.parent.mkdir(parents=True, exist_ok=True)
    DataFrame(rows, columns=["video_id","frame_id","filepath"]).to_csv(p,index=False,encoding="utf-8")
