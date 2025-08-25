LƯU Ý: GPT ghi sao tao copy lại vậy nhé


CÁCH 1:
Nếu macOS chặn mở (Gatekeeper), vào System Settings → Privacy & Security → Security và Allow Anyway, sau đó mở lại file.
    Mẹo: có thể kéo file .command vào Dock để click cho tiện.
Chạy lệnh này để cho phép chạy file:
    chmod +x ~/AIC/z1/start_aic_macos.command
Chạy file start_aic_macos.command

CÁCH 2:
Chạy lệnh:
    chmod +x ~/AIC/z1/start_aic_macos.sh
    bash ~/AIC/z1/start_aic_macos.sh







Ghi chú cho macOS (quan trọng)

Apple Silicon (M1/M2/M3):

PyTorch CUDA không áp dụng; nếu muốn tăng tốc có thể thử MPS (Metal). Nếu torch.cuda.is_available() là False thì encoder sẽ chạy CPU/MPS tuỳ build.

Tốc độ encode CLIP vẫn ổn cho use‑case truy vấn (đặc biệt sau khi warm‑up).

Trình duyệt: Script sẽ tự mở app ở http://127.0.0.1:5151. Nếu không thấy tab bật lên, copy URL in ra vào Safari/Chrome.

Headless/remote Mac (ít gặp): dùng ssh -L 5151:127.0.0.1:5151 user@host rồi mở http://127.0.0.1:5151 trên máy local.
