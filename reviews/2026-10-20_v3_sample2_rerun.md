# Duyệt mẫu thử 2 chạy lại (40K, bản sáng 20/10)

> NT duyệt ngày 20/10/2026 trên Drive `docs/docs_sample2.parquet` và `reports/sample2_*.csv`.
> - Build `2026-10-20-v25-gold-inheritance-audit-postfilter-v1.12`; `postfilter` và hints đúng sha1.
> - Cổng gold qua: `gold_review_gate.json` không báo lỗi; bản `_embedded_gold_gate.json` trùng với `reviews/gold_gate.json`.
>
> **Bộ trích đã sửa đúng cả 4 lỗi của lần trước.** Còn **một lỗi ở bước chọn bản HTML**: 1.168 id có HTML tốt trong shard nhưng bị bỏ (mục 2). Sửa xong thì chạy lại 40K, rồi mới chạy 64 shard.

## 1. Kết quả

So với bản 19/10 (`reviews/2026-10-19_v3_sample2.md`):

| Mục | 19/10 | 20/10 |
|---|---|---|
| Doc chỉ có `39健康` | 4.691 | **0**: 4.222 trang chống bot thành `blocked` + `crawl_challenge`, text rỗng |
| 120ask, trung vị độ dài | 14 ký tự (chỉ có tiêu đề) | **258 ký tự**, 336 doc; cả 336 có `qa_q`, 315 có `qa_a` |
| jb39.com, trung vị độ dài | 10 ký tự | **716 ký tự**, 316 doc, không còn menu và chữ `显示全部` |
| Doc `soft_404` còn chữ | 172 | **0**: cả 179 doc `soft_404` đều text rỗng |
| Lệch vị trí khối (`char_start`/`char_end`) | 0 | 0 |
| Các domain khác | | trung vị độ dài không đổi (tỉ lệ 1,00) |

- Khối hỏi đáp: 4.700 khối `qa_q` và 3.316 khối `qa_a` (ask.39 và 120ask).
- `shard_gold_parity.csv`: 95/95 trang gold trích từ shard ra giống hệt khi trích từ zip.
- Văn bản trùng: 56 nhóm, 114 doc. Trong đó 102 doc thuộc vietnamnet: cùng một bài có 2 id trong kho, một id có thêm đuôi `#comment` ở URL. Đây là chuyện của kho dữ liệu, **giữ nguyên cả hai doc**; phần khử trùng NT lo.
- Doc ngắn dưới 200 ký tự: 733, phần lớn là trang hỏi đáp (ask.39: 338, 120ask: 130). Câu hỏi đáp vốn ngắn, **không phải lỗi**.

## 2. Lỗi: 1.168 id có HTML trong shard mà vẫn bị bỏ

Theo bảng tiền xử lý hôm qua (`pilot2_preclean_reconciliation.csv`), 30.408 id có HTML sẵn sàng để làm sạch. Lần này chỉ ra **29.056** doc có nội dung:

| Lý do trong `sample2_missing.csv` | Domain | Số id | Bản 19/10 có trích được không |
|---|---|---|---|
| `pending` | 120ask | **917** | có, khi đó còn thiếu hint; HTML này trích bằng hint mới ra bài đầy đủ |
| `status_ok_sha1_not_found` | tiemchunglongchau 140, khác 13 | **153** | có, trung vị 7.495 ký tự |
| `http_403` | tamanhhospital | **98** | có, trung vị 4.804 ký tự |
| `soft_404` | thaythuocvietnam 172, khác 7 | 179 | đúng, text rỗng |
| `empty_extraction` | benhvienvietduc 3, laodong 1 | 4 | xem tay sau |

Nguyên nhân: notebook chỉ lấy HTML khi **trạng thái mới nhất trong DB** là `ok` và sha1 khớp. Ba nhóm đầu không thỏa:
- **120ask:** DB ghi `pending` (attempts = 0), có lẽ do đặt lại để crawl trên VPS. Nhưng shard đã có HTML của lần lấy trước.
- **tiemchunglongchau:** DB có một lần lấy mới (ghi `ok`), sha1 khác với bản trong shard. Bản mới đó không nằm trong 4 shard.
- **tamanhhospital:** lần crawl lại bị 403, nhưng shard vẫn giữ bản `ok` từ trước.

**Sửa:**
- Id nào có bản HTML 200 trong shard thì **trích bản mới nhất trong shard**, dù DB hiện ghi gì. Thêm cờ `db_status_mismatch` để còn biết.
- Chỉ bỏ id khi trong shard thật sự không có HTML.
- Dữ liệu đã lấy được thì không được mất chỉ vì DB bị đặt lại hoặc lần crawl sau bị chặn.
- Khi 120ask trên VPS đồng bộ về, bản mới sẽ thay bản cũ theo đúng luật "mới nhất".

Chạy lại xong phải ra khoảng **30.224** doc có nội dung (29.056 + 1.168).

## 3. Việc TV làm

1. Sửa luật chọn HTML như mục 2, rồi chạy lại 40K. Vẫn qua cổng `check_gate`, vẫn dùng 4 shard cũ, `REGROUP_WITH_120ASK = False`.
2. Đối chiếu số: khoảng 30.224 doc có nội dung. 4.222 `blocked`, 179 `soft_404` và các id không có trong shard giữ như cũ.
3. Đẩy code lên PR #7, ghi rõ trong commit đã sửa gì. PR có cả hàm regroup, phần sửa cổng và phần sửa mục 2.
4. Làm song song, không chặn bước 1:
   - đồng bộ shard 120ask và `status.duckdb` từ VPS lên Drive;
   - crawler bắt `verify.html` thành `blocked`, đặt lại 9.027 id 39.net, crawl lại chậm (`reviews/2026-10-19_v3_sample2.md` mục 3.1);
   - Long Châu không được chặn 120ask;
   - xóa các thư mục gold trùng tên trên Drive;
   - logger đang in mỗi dòng 2 lần.
5. NT duyệt lại số ở bước 2. Đạt thì **chạy 64 shard** bằng cùng build.

## 4. Thứ tự ưu tiên đến 24/10

Gộp mục 3 với giai đoạn 2 trong `PHAN_CONG.md`:

| Thứ tự | Việc | Hạn |
|---|---|---|
| 1 | Mục 3 bước 1–3: sửa luật chọn HTML, chạy lại 40K, đẩy PR #7 | 20/10 |
| 2 | Crawler: `verify.html` thành `blocked`, crawl lại 39.net; đồng bộ 120ask từ VPS | ≥ 95% URL đã thử: 22/10 |
| 3 | T2.2 `textproc/` (tách từ VI/ZH/EN, `normalize_for_eval()`, unit test) | 21/10 |
| 4 | Chạy 64 shard sau khi NT duyệt 40K | 23/10 |
| 5 | T2.3 đẩy `docs/` lên HF private: bản 40K ngay khi NT duyệt, bản toàn bộ sau 64 shard | 24/10 |

Việc 2 và 3 không cần chờ NT duyệt; làm trong lúc chờ.
