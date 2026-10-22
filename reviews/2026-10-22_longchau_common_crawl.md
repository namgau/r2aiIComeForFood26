# Long Châu lấy từ Common Crawl, danh sách crawl mới của TV (22/10)

> **Mày chỉ còn crawl 5.890 trang Long Châu thay vì 35.754** (mục 2). Danh sách nằm ở `crawl/longchau_tv_crawl_odd.csv`. Phần còn lại tao lấy từ Common Crawl, BTC đã cho phép. Các việc 120ask, PubMed và trích v26 trong báo cáo 21/10 vẫn giữ nguyên (mục 3).

## 1. BTC trả lời ở Mentor Day 3 (22/10)

- **Hạn nộp public: 23:59 ngày 31/10.** Codabench đang ghi 07:00, BTC nói là lệch múi giờ và sẽ sửa. Đội vẫn coi tối 30/10 là hạn.
- **Được dùng bản lưu trong Common Crawl** cho các trang chặn crawl. Lấy được một phần nội dung trang cũng được chấp nhận, vì chunk chỉ cần khớp LCS 40%.
- **Được dùng mô hình chạy trên cloud hoặc gọi qua API**, miễn là ≤15B và phát hành trước ngày quy định.
- BTC không công bố tokenizer dùng để chấm và số doc liên quan trung bình mỗi câu.

## 2. Long Châu

Tao tải từ Common Crawl các trang Long Châu chưa crawl được, cho cả id chẵn lẫn id lẻ. Mày không cần tải phần này.

- **Độ phủ:** Common Crawl có 34.441/35.754 id lẻ (96%), tính trên 24 bản chụp từ 2025 đến 10/2026.
- **Luật lấy:**
  - mỗi URL lấy bản chụp status 200 mới nhất;
  - chỉ dùng bản chụp từ **01/01/2026** trở đi;
  - bản cũ hơn coi như chưa có.
- **Đã kiểm trên 300 trang có cả bản crawl ở nhà**, qua v26 cộng postfilter v1.13 và chunk s400: 98,3% chunk của bản crawl ở nhà khớp ≥40% với một chunk của bản Common Crawl.
  - Bản chụp trước 04/2026 dùng giao diện Next.js cũ: nội dung bài nằm trong `<script id="__NEXT_DATA__">` (`props.pageProps.detail.data.description`), không nằm trong HTML. Tao đã dựng lại các trang này trước khi trích, các record có trường `cc_rebuilt = "next_data"`.
  - Trang mày crawl trực tiếp từ site là giao diện mới, không cần xử lý gì.

**Phần mày crawl:** `crawl/longchau_tv_crawl_odd.csv` có 5.890 id, xếp theo thứ tự ưu tiên:
- 1.313 id không có trong Common Crawl;
- 4.577 id chỉ có bản chụp năm 2025 hoặc 2024.

Chạy như hướng dẫn ngày 20/10, chỉ đổi file đầu vào:

```
python crawl/crawl_home.py --corpus crawl/longchau_tv_crawl_odd.csv --out crawl_home_tv --rate nhathuoclongchau.com.vn=0.25 --ramp 0.05 0.025 20 --workers 1 --pauses --shard-prefix tv
```

- Chỉ chạy từ mạng nhà mày. Bị chặn lần đầu thì dừng, không đổi mạng, không dùng VPN, Colab hay VPS.
- Xong thì đưa `crawl_home_tv` lên Drive `crawl/html_home_tv/`.
- Nếu đã crawl được id nào trong `longchau_ranked_tv.csv` thì cứ đưa lên. Trang crawl trực tiếp được ưu tiên hơn bản Common Crawl.

## 3. Việc khác, giữ thứ tự của báo cáo 21/10

1. **120ask:** 61.926 URL vẫn `pending`. Đồng bộ shard và `status.duckdb` từ VPS lên Drive, rồi crawl tiếp phần còn lại.
2. **PubMed:** ghi DB (239.771 `ok`) và lấy 229 PMID thiếu qua NCBI EFetch, như mục 1 báo cáo 21/10.
3. **Trích toàn bộ shard bằng v26**, rồi gửi docs kèm báo cáo. Phải có cái này thì mới nộp bài đầu tiên được.
4. **vov.vn:** Common Crawl chỉ có một phần nhỏ (tao đang tra tiếp), nên vẫn thử Playwright, 1 trang mỗi 2 giây, dính 403 là dừng.
