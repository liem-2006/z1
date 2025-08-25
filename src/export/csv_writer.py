import csv
from pathlib import Path
def write_kis_csv(rows, out_path: str):
    p = Path(out_path); p.parent.mkdir(parents=True, exist_ok=True)
    with p.open("w",newline="",encoding="utf-8") as f:
        w = csv.writer(f)
        for video_id, frame_id in rows:
            w.writerow([video_id, frame_id])
