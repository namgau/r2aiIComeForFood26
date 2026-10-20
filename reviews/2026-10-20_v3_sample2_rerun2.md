# Duyệt mẫu thử 2 lần 3 (40K, bản tối 20/10, build v26)

> NT duyệt ngày 20/10/2026 trên Drive `docs/docs_sample2.parquet` và `reports/sample2_*.csv` (bản 19:13).
> - Build `2026-10-20-v26-shard-html-selection-postfilter-v1.12`, luật chọn HTML `latest-shard-http200-v1`; `postfilter` và hints đúng sha1.
> - Cổng gold qua (`problems: []`); `shard_gold_parity.csv` 95/95; lệch vị trí khối 0.
>
> **Đạt. Chạy toàn bộ shard bằng build v26** (mục 3). Trước đó đẩy notebook v26 lên PR #7 và dọn thư mục gold trùng tên (mục 2).

## 1. Kết quả

So với bản sáng 20/10 (`reviews/2026-10-20_v3_sample2_rerun.md`):

| Mục | Sáng 20/10 | Tối 20/10 |
|---|---|---|
| Doc có nội dung | 29.056 | **30.225** |
| 29.056 doc cũ | | giữ nguyên từng chữ (`sha1_text` trùng 100%), không mất doc nào |
| Doc mới, cờ `db_status_mismatch` | | **1.169**: 120ask 917, tiemchunglongchau 140, tamanhhospital 98, các domain khác 14 |

- 30.225 = 30.224 dự kiến + 1 id lần trước chưa giải thích được. Khớp.
- 120ask: cả 917 doc mới có `qa_q`, 828 có `qa_a`, trung vị 261 ký tự. 89 doc không có `qa_a` là đúng: HTML gốc chỉ có câu hỏi (câu hỏi năm 2005–2006 chưa ai trả lời).
- tiemchunglongchau trung vị 7.495 ký tự, tamanhhospital 4.804: đúng bằng bản 19/10.
- Crawler (notebook 01): trang `verify.html` thành `blocked`; mọi subdomain 39.net chung ngân sách 1 request/giây; đặt lại 9.027 id một lần, có file đối chiếu (`39net_verify_reset_*.csv`: đúng 9.027 trang, cùng sha1, cùng 2.287 byte). Đúng như yêu cầu.

## 2. Sửa trước khi chạy toàn bộ

1. **PR #7 chưa có code v26.** `notebooks/03_gold_review_and_sample2.ipynb` trên nhánh vẫn là build v25: chưa có `html_selection_policy` và `db_status_mismatch`. Đẩy đúng notebook đã sinh ra bản này, commit ghi rõ đã sửa gì.
2. **Thư mục trùng tên trên Drive.** `reports/` đang có:
   - 3 thư mục `extract_gold1_latest`, 2 `extract_gold2_latest`, 2 `extract_gold3_latest`, 3 `gold_comparison_latest`;
   - 2 file `_embedded_gold_gate.json`, `gold_review_gate.json`, `gold_review_gate.csv`, `shard_gold_parity.csv`.

   Colab chỉ thấy một trong các bản trùng tên, không biết là bản nào, nên cổng có thể kiểm nhầm thư mục. Giữ bản mới nhất, xóa các bản còn lại, hoặc đặt tên thư mục theo mã lần chạy.
3. Không cần sửa: id 661954 (thaythuocvietnam, trang `thuvien`) chỉ có tiêu đề, vì nội dung là file đính kèm.

## 3. Việc TV làm

1. Mục 2.1 và 2.2: hôm nay.
2. **Chạy toàn bộ shard bằng build v26**, vẫn qua `check_gate`. Báo cáo các file như bản 40K: `extraction_summary`, `missing`, `db_status_mismatch`, `domain_quality`, `duplicate_text_groups`, `offset_errors`.
3. Crawl:
   - **Bỏ nhathuoclongchau.com.vn và tamanhhospital.vn khỏi crawler.** Hai domain này chặn IP Colab/VPS, còn IP nhà NT vào được với đúng client `httpx` và header của mày. NT đang crawl ở nhà (mục 4).
   - 39.net: crawl lại 9.027 id với 1 request/giây.
   - 120ask: đồng bộ shard và `status.duckdb` từ VPS lên Drive.
   - `pmc-ecm-healthblog.beta.pharmacity.io` (5.333): trình duyệt thật cũng bị 403 → ghi `blocked`, thôi crawl.
   - `article.iiyi.com`: 521 (máy chủ gốc chết) → mỗi ngày thử lại một lần, không cần hơn.
   - `vov.vn` (9.784): 403 với `httpx` cả từ IP nhà; cần Chrome headless. NT làm sau Long Châu.
4. T2.2 `textproc/`: hạn 21/10 (`PHAN_CONG.md`).

## 4. Shard NT crawl ở nhà

NT chạy `crawl/crawl_home.py` cho 79.598 URL nhathuoclongchau và 3.823 URL tamanhhospital (các id chưa `ok` trong DB ngày 19/10). Ước tính xong trong khoảng một ngày. Xong NT đưa lên Drive `crawl/html_home/`:

- `home_shard_NNNNN.jsonl.zst`: mỗi file 2.000 bản ghi, **đúng 6 trường như crawler của mày** (`id`, `final_url`, `http_code`, `content_type`, `encoding`, `body_b64`). NT đã thử đọc bằng đúng cách notebook đọc.
- `status.csv`: các cột của `crawl_status` cộng thêm `shard_file`. Một id có thể có nhiều dòng; **lấy dòng cuối**. Dòng thiếu `status` là dòng bị cắt khi mất điện, bỏ qua.

Mày gộp:
- chép shard vào `crawl/html/`, đổi tên theo số shard tiếp theo của mày;
- cập nhật `status.duckdb` bằng dòng cuối của mỗi id, cột `shard` lấy số shard mới;
- trích bằng build v26 như mọi shard khác. Hints của hai domain đã có trong `crawl/container_hints.csv`.
