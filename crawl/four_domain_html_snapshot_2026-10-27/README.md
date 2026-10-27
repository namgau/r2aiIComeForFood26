# HTML đã xác minh của 4 domain — 27/10/2026

Đã lưu bổ sung **677 HTML** chưa có trong snapshot GitHub trước đó. `manifest.csv` liệt kê đủ **927 ID có HTML**: 677 bản mới trong thư mục này và 250 bản đã có ở `crawl/other_crawl_snapshot_2026-10-24/html`.

| Domain | HTML bổ sung | Đã có trong snapshot cũ | Tổng ID có HTML |
|---|---:|---:|---:|
| suckhoecongdongonline.vn | 215 | 0 | 215 |
| thanhnien.vn | 183 | 113 | 296 |
| suckhoedoisong.vn | 182 | 137 | 319 |
| ask.39.net | 97 | 0 | 97 |
| **Tổng** | **677** | **250** | **927** |

Mỗi domain có một shard `.jsonl.zst` trong `html/`, giữ nguyên body bytes dưới dạng `body_b64`. Schema: `id`, `final_url`, `http_code`, `content_type`, `encoding`, `body_b64`. Không chép lại 250 HTML đã có sẵn. 664 bản mới lấy từ shard local đọc được, 13 bản từ các ZIP HTML mẫu. File Downloads bị lỗi nén không được dùng để tạo bản xuất này.

## Đọc và kiểm tra

Đường dẫn `shard_path` trong manifest tính từ gốc repository; `line` bắt đầu từ 1. `storage=existing_main` trỏ tới HTML đã có, `storage=added_in_this_snapshot` trỏ tới một trong bốn shard mới. `shards.csv` ghi số bản ghi, kích thước nén và SHA-256 cho bốn file mới. `summary.json` ghi tổng theo domain và commit làm mốc.

Từ gốc repo, chạy với Python có `zstandard`:

```text
python crawl/four_domain_html_snapshot_2026-10-27/verify_snapshot.py
```

Lệnh giải nén các shard được tham chiếu, kiểm tra đủ 927 ID, HTTP 200, body không rỗng, số byte, SHA-1 từng body, SHA-256 của shard và không có ID trùng trong bốn file mới. Chỉ mục và shard phải được giữ đúng vị trí trong repo để đọc được 250 bản cũ.

## Phạm vi trạng thái

`status=ok` trong manifest được xác nhận bằng HTML đi kèm, không chỉ sao chép từ DB. `root_db_status`, `root_db_sha1_raw` và `root_db_fetched_at` là thông tin đối chiếu với bản `status.duckdb` cũ ở gốc repo. `root_db_fetched_at` không được coi là thời điểm tải của body khi SHA-1 khác nhau. Body khác SHA-1 có thể là một phiên bản lưu khác của cùng URL; không thay body để khớp DB.

Đợt xuất này không sửa DB trạng thái cũ. Có 250 ID đã có HTML nhưng bản DB gốc vẫn ghi `http_error`. Nó cũng không xác định đã bù được bao nhiêu URL trong danh sách khoảng 25 nghìn trang thiếu trước đó: 927 ID ở đây là các HTML local đã tìm được, cần so ID với danh sách thiếu riêng.
