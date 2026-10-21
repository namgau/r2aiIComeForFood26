# Duyệt PubMed, trạng thái crawl và shard Long Châu thử (21/10)

> NT duyệt ngày 21/10/2026 trên Drive:
> - `crawl/pubmed/`: 242 file, file mới nhất 11:27 giờ VN ngày 21/10;
> - `crawl/status.duckdb`: bản 11:28 giờ VN ngày 21/10, dòng mới nhất 09:51 giờ VN;
> - `tv_shard_00000.jsonl.zst`: 20 trang Long Châu lấy bằng crawl4ai.
>
> **PubMed đã lấy được 99,9%, nhưng DB chưa ghi** (mục 1). **Long Châu: lưu HTML gốc, và sửa bộ trích cho trang `/benh/`** (mục 3, 4).

## 1. PubMed

| Mục | Số |
|---|---|
| File trên Drive | 242 (15 file ngày 16/10, 227 file ngày 21/10) |
| Bản ghi | 239.772 |
| PMID khác nhau | 239.771 (1 bản ghi trùng) |
| Khớp danh sách 240.000 PMID của corpus | **239.771 (99,90%)**, không có PMID thừa |
| Còn thiếu | **229** |
| Có tóm tắt | 239.358; 413 bài chỉ có tiêu đề, gắn cờ `no_abstract` |
| Có từ khóa | 114.895 |

- Con số "khoảng 270.000" là sai: tổng chỉ có 239.772 bản ghi.
- **229 PMID còn thiếu không có trong Europe PMC.** Tao tra lại ngày 21/10: ra 0 kết quả, trong khi cùng câu truy vấn đó vẫn tìm thấy một PMID có sẵn. Danh sách ở `reviews/2026-10-21_pubmed_missing_229.csv`.
  - Mày lấy qua NCBI EFetch từ Colab: mỗi request GET tối đa 200 PMID, tức 2 request. NCBI chỉ chặn IP nhà tao.
  - NCBI cũng không có thì ghi `http_error`, kèm lý do vào `error_msg`.
- **`status.duckdb` vẫn ghi cả 240.000 URL PubMed là `pending`.** Ghi lại thành 239.771 `ok` (có `fetched_at` và tên file batch), 229 còn lại ghi theo kết quả bước trên. Chưa ghi DB thì bảng trạng thái vẫn báo PubMed 0%.
- **Dọn file trùng tên:**
  - `batch_00000_35989dc717.json.zst` rỗng (0 bản ghi);
  - `batch_00000_89dc884d80.json.zst` chỉ có 8 bản ghi (bản thử ngày 19/10);
  - batch số 0 và 15–21 mỗi số có hai file.

  Không mất bài nào, vì tao gộp theo PMID. Nhưng bước trích phải đọc **mọi** file rồi gộp theo PMID, không dựa vào số batch.
- **Bước tiếp:** trích PubMed sang `docs/` theo đặc tả mục 5.1 (hàm `extract_pubmed_doc` trong notebook 03), rồi gửi tao file docs để duyệt.

## 2. Trạng thái crawl theo domain (DB 21/10)

812.509/1.220.598 URL `ok` (66,6%), tăng 9.276 so với 20/10.

- **39.net xong:** 9.027 id được crawl lại sau 19:35 ngày 20/10, đều `ok`. Không còn trang `verify.html` nào, trang trung vị 41KB.
- suckhoedoisong.vn hết lỗi `StreamReset`; thanhnien.vn còn 1 URL.
- **Còn lại:**
  - PubMed: chỉ cần ghi DB (mục 1);
  - 120ask: 61.932 `pending`, chưa đồng bộ từ VPS;
  - vov.vn: 9.784 `blocked` 403, chưa thử Playwright;
  - Long Châu, tamanhhospital: chờ gộp shard crawl ở nhà;
  - zysjonline: không crawl.

## 3. Long Châu: shard thử lấy bằng crawl4ai

`tv_shard_00000.jsonl.zst` có 20 trang: đúng 6 trường, 20 id đều nằm trong `crawl/longchau_ranked_tv.csv`, đúng 20 vị trí đầu. Tao chạy build v26 (notebook 03 commit dbee143, postfilter v1.12, hints `405ecc30`) trên 20 trang này:

| Rác lọt vào `text` | Số trang |
|---|---|
| Ô "Đánh giá độ hữu ích của bài viết / Thất vọng / … / Rất hữu ích" | 19/20 |
| Banner cookie ("Chúng tôi dùng cookie…", "Thông báo sản phẩm, dịch vụ mới…", "Nâng cao trải nghiệm…") | 17/20 |
| Thẻ sản phẩm "Có thể bạn quan tâm … Chọn mua" | 0/20 (postfilter đã bỏ) |

Hai loại rác đầu chỉ có trong HTML sau khi trình duyệt chạy JS. Tao quét 6.178 trang HTML gốc của Long Châu: 0 trang có. Vì vậy:

1. **Lưu body gốc của response, không lưu `result.html`.** Với crawl4ai: dùng hook `after_goto`, `await response.body()`. Hoặc chạy `crawl/crawl_home.py` nếu `curl` từ nhà mày ra 200.
2. Trang đã lấy bằng crawl4ai thì giữ, **không crawl lại**. Postfilter v1.13 bỏ đúng các khối rác này (mục 5).
3. **Không cắt "từ ô đánh giá trở đi".** Ở trang có FAQ, câu trả lời nằm ngay sau ô đánh giá (282443, 230879); cắt như vậy là mất nội dung.

## 4. Long Châu: lỗi của build v26 trên HTML gốc

Tao chạy v26 trên shard HTML gốc của tao (`home_shard_*`). Ba lỗi dưới đây không liên quan tới crawl4ai.

1. **Trang `/benh/` mất câu hỏi trong khối FAQ dạng accordion.**
   - Khối "Câu hỏi thường gặp về bệnh …": câu hỏi là `h3` nằm trong `div.hover:cursor-pointer`, câu trả lời nằm trong `div.Collapse_collapse-inner…`.
   - v26 giữ câu trả lời nhưng bỏ câu hỏi: **39/40 câu hỏi bị mất** trên 8 trang `/benh/` (283782, 283611, 283868, 283099, 283377, 283156, 282857, 282585). Ví dụ 283156 mất "Sa tử cung sau sinh có thường gặp không?".
   - 96/97 trang `/benh/` tao có đều có khối này; corpus có 1.523 URL `/benh/`.
   - Đúng theo đặc tả mục 5.4: câu hỏi là `qa_q`, câu trả lời là `qa_a`, cả hai `role=faq`.
   - FAQ viết bằng `h2`/`h3` thường trong `/bai-viet/` (ví dụ 204610, 204649) thì v26 đang giữ đủ, đừng làm hỏng phần này.
2. **Tiêu đề bài liên quan sót ở cuối trang `/benh/`:** 6/8 trang. Ví dụ 283782 kết thúc bằng "Cấu tạo tai và cách chúng ta nghe âm thanh", "6 cách bảo vệ tai và thính giác mỗi ngày".
3. **Hộp giới thiệu người duyệt bài sót ở cuối:** 2/20 trang. Ví dụ 228121 ("Bác sĩLê Thị Huyền", "Trên 16 năm công tác…"), 252571 ("Tốt nghiệp Đại học Dược Hà Nội…").

Trang `/benh/` không có `div.max-w-[597px]` (hint hiện tại của Long Châu), nên đang rơi về bộ chọn chung. Mày sửa bộ trích cho mẫu trang này, chạy lại trên 8 trang `/benh/` ở trên cộng 20 trang thử, rồi gửi tao kết quả. 8 trang đó nằm trong các shard `home_shard_*` tao đưa lên `crawl/html_home_nt/`.

## 5. Build v27

- **Postfilter v1.13** (tao làm, sha1 `078d85681a9217058292e1a2d48b533db6e784e1`). Chỉ áp cho nhathuoclongchau.com.vn, bỏ đúng:
  - khối "Đánh giá độ hữu ích của bài viết" và các nhãn "Thất vọng / Không hữu ích / Bình thường / Hữu ích / Rất hữu ích" đi liền sau nó;
  - 4 dòng banner cookie.

  Kết quả: rác còn 0/20 trang crawl4ai, các khối khác giữ nguyên. Riêng tên tác giả cuối bài, sau khi bỏ banner cookie, bị luật tác giả sẵn có bỏ đi, giống hệt bản trích từ HTML gốc. Trên HTML gốc, v1.13 cho ra y hệt v1.12: 25 trang Long Châu, 95 trang HTML của bộ chuẩn.
- **Mày:** nhúng postfilter v1.13 cùng bản sửa mục 4 thành build v27, chạy lại bộ chuẩn và `check_gate`. Tao chấm lại rồi cập nhật `reviews/gold_gate.json`.
- **Việc chạy toàn bộ shard bằng v26 cho các domain khác vẫn làm như cũ.** Long Châu chưa có trong shard của mày; shard Long Châu sẽ trích bằng v27.

## 6. Nhánh `Huyprime1`

Commit `3e752e6` thêm 2 dòng vào `crawl/crawl_home.py`: script báo lỗi và dừng khi có `--rate nhathuoclongchau.com.vn=…`. Vào `main` thì máy tao không crawl Long Châu được nữa. Bỏ 2 dòng đó khỏi nhánh trước khi mở PR. Phần chia id lẻ đã nằm sẵn trong file `crawl/longchau_ranked_tv.csv` mày đang dùng.

## 7. Việc mày làm, theo thứ tự

1. PubMed: ghi `status.duckdb`, lấy 229 PMID qua NCBI, dọn file trùng tên, trích sang `docs/` (mục 1).
2. Long Châu: chuyển sang lưu body gốc (mục 3).
3. Sửa bộ trích cho trang `/benh/`, ra build v27 (mục 4, 5).
4. Bỏ 2 dòng trong `crawl_home.py` ở nhánh của mày (mục 6).
5. Các việc cũ vẫn giữ: chạy toàn bộ shard bằng v26, đồng bộ 120ask, vov.vn bằng Playwright, `textproc/`.
