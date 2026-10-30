# VOV: đủ 9.784 HTML gốc — chốt 30/10/2026

**9.784/9.784 ID `vov.vn` có HTML thô; không thiếu ID, không trùng ID.**
537 shard, 189.258.470 byte nén (~189 MB), chứa 2.490.690.345 byte HTML gốc.
Lần thu cuối: 21:32:05 ngày 29/10/2026 (UTC+7). Đã đóng luồng crawl bằng file
`STOP` ở output local. Snapshot được chia sẻ trong repo private theo yêu cầu
bàn giao dữ liệu ngày 30/10; không công khai dữ liệu này ra ngoài nhóm.

## Mở xem dữ liệu trực tiếp — không cần chạy code

**[Tải 10 ZIP chứa đủ 9.784 file HTML tại đây](html_downloads/README.md).**
Tải ZIP, giải nén rồi mở **index.html** bằng Chrome/Edge. Bấm tiêu đề để xem
trang HTML đã lưu. Mỗi ZIP có mục lục và 1.000 HTML (phần cuối có 784 HTML).
Đây là bản HTML đã giải nén sẵn; không cần Python hoặc script để đọc.

## Shard gốc và công cụ cho pipeline

```powershell
git pull origin main
python -m pip install zstandard

# Kiểm checksum các file và từng HTML sau giải mã:
python scripts/read_vov_snapshot.py --verify

# Xuất một trang HTML để mở xem (có thể thay ID bất kỳ trong manifest):
python scripts/read_vov_snapshot.py --id 703735 --out D:/r2ai_data/tmp/vov/703735.html
```

GitHub không hiển thị trực tiếp trang HTML nằm trong `.jsonl.zst`. Đây là
**dữ liệu đã crawl**, không phải danh sách link chờ tải. Lệnh xuất HTML phía
trên giải nén và ghi lại đúng bytes trang đã thu, không crawl lại website.

## File trong snapshot

- `html/home_shard_*.jsonl.zst`: 537 shard, mỗi dòng giữ sáu trường chuẩn
  `id`, `final_url`, `http_code`, `content_type`, `encoding`, `body_b64`.
  Giải mã Base64 của `body_b64` để lấy HTML gốc. Tiêu đề, nội dung, bảng,
  metadata, thẻ và link ảnh/video đều được giữ; không kèm file ảnh/video rời.
- `status.csv`: đúng 9.784 trạng thái cuối `ok`, ánh xạ tới tên shard.
- `manifest.csv`: đúng 9.784 ID, URL gốc/đích, tiêu đề, tên shard, số byte và
  SHA-1 của HTML sau giải mã.
- `checksums.json`: số byte và SHA-256 của từng tệp bàn giao.
- `summary.json`: số lượng, phạm vi và thời điểm chốt.

Đã đọc và giải nén mọi shard, kiểm Base64, số byte, SHA-1, ID và status.
Không có shard `.tmp` còn mở, không có ID ngoài danh sách nguồn. Phạm vi
chỉ `vov.vn`/`www.vov.vn`, không gộp 6.899 URL VOV2 từ lượt crawl khác.
`ok` xác nhận đã lưu HTML thô; chưa phải kiểm định chất lượng trích văn bản.

## Nhập vào pipeline chính nếu cần

Snapshot này độc lập; chưa sửa DB hay shard hiện có của nhóm trưởng. Đóng
writer của DB trước khi merge, chỉ định đúng thư mục dữ liệu trên máy nhận:

```powershell
python crawl/merge_browser_output.py --out crawl/vov_snapshot_2026-10-30 --html-dir D:/r2ai_data/crawl/html --status-db D:/r2ai_data/crawl/status.duckdb --dry-run
# Kiểm tra dry-run rồi bỏ --dry-run để thực hiện.
```

DB nguồn local của người crawl còn trạng thái VOV cũ vì kết quả đã được lưu
riêng. Dùng `status.csv` và HTML trong snapshot này để lấy kết quả mới.
