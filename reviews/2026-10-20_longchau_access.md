# Long Châu: vì sao 403 và notebook 01 nên làm gì

> Kiểm ngày 20/10/2026 trên `status.duckdb` trong repo và 3 request thử trực tiếp từ IP nhà.
> Kết luận: **403 ở đây là chặn theo dấu vết client + IP, không phải User-Agent và không phải tốc độ.**
> Hạ rate, đổi UA, đổi header trong notebook 01 đều không sửa được; sửa đúng là đừng xếp hàng 79K URL vào domain đã bị chặn.

## 1. Hiện trạng trong `status.duckdb`

| Domain | Tổng URL | ok | blocked (403) | pending |
|---|---:|---:|---:|---:|
| nhathuoclongchau.com.vn | 79.598 | **0** | **4.000** | **75.598** |
| tiemchunglongchau.com.vn | 13.281 | 13.276 | 0 | 5 |
| tamanhhospital.vn | 4.271 | 438 | 3.811 (`http_error`) + 12 `timeout` | 10 |

- 4.000 dòng `blocked` của nhathuoclongchau đều `attempts=1`, `error_msg='HTTP 403'`, rải từ 11:11 tới 12:15 → **đúng 60 request/phút, đều 403**, tức một vòng lặp 1 req/s chạy liên tục 65 phút mà không có trang nào thành công.
- Giây 11:11:21 có **129 request** cùng lúc: một đợt burst (nhiều worker cùng bắn) ngay đầu run. Đợt burst này là lý do xấu nhất: nó vừa vô ích, vừa nâng điểm xấu cho IP nhà.
- `tiemchunglongchau.com.vn` cùng công ty, cùng crawler, cùng IP: 13.276 trang ok. Nên lỗi **không** phải do "Long Châu chặn crawler nghiên cứu", mà do cấu hình WAF riêng của `nhathuoclongchau`.

## 2. Bằng chứng trực tiếp (3 request, 20/10)

URL thử: `https://nhathuoclongchau.com.vn/bai-viet/co-nhung-loai-thuoc-cam-cum-cho-ba-bau-nao-tot-41270.html`

| Client | Kết quả |
|---|---|
| `httpx` + `R2AIResearchCrawler/1.0` (notebook 01) | **403**, 5.857 byte, `server: cloudflare`, có `challenge-platform`, `captcha` |
| `httpx` + UA Chrome 129 + `Sec-Ch-Ua`/`Sec-Fetch-*` đầy đủ (`crawl/crawl_home.py`) | **403**, đúng 5.857 byte, cùng nội dung challenge |
| Chrome thật, `--headless=new`, profile riêng, 15 s | **403**, trang challenge 5.917 byte |

- `cf-mitigated` **không** có trong response → đây là *managed challenge* phát theo JS, không phải header. Vì thế `crawl_challenge_reason()` trong notebook chỉ bắt được nhánh `cf-mitigated`/marker body, còn lý do thật là điểm bot của client.
- `robots.txt` trả 200 và **cho phép** đường dẫn `/bai-viet/...`; không có vi phạm robots.
- Kết luận kỹ thuật: bất kể UA/header/rate, một client script thuần Python và cả Chrome headless đều bị chặn. Chỉ một phiên trình duyệt thật (không headless) trên IP nhà, đã qua bước xác minh, mới thấy nội dung.

## 3. Vì sao thiết kế cũ của notebook 01 không cứu được

1. `REQUEST_HEADERS` ghi UA crawler trung thực — đúng về nguyên tắc, nhưng với domain này thì UA không phải biến số: UA Chrome cũng 403.
2. `DomainLimiter` giảm tốc độ và `halt` sau 403 — nhưng 403 xảy ra ở **request đầu tiên**, nên "chậm hơn" không bao giờ tới lượt.
3. Khi domain bị `halt`, `fetch_with_retry` ghi `status='blocked'` cho từng URL còn lại **dù không gửi request nào**. Sai ở hai mặt: (a) `status` nói dối rằng URL đã bị server từ chối, (b) ngân sách `attempts` bị đốt, nên lần sau không retry được. Đây là nguồn của hàng nghìn dòng `blocked` giả trong các run trước.
4. Run 1 req/s liên tục 65 phút vào một domain đang challenge là cách nhanh nhất để IP bị gắn cờ; sau đợt đó, kiểm lại thì cả Chrome headless cũng bị chặn.

## 4. Đã sửa trong `notebooks/01_data_pipeline.ipynb`

1. **Cổng kiểm tra domain** (2 cell mới, chạy ngay trước cell chọn URL): mỗi domain thử **đúng 1 URL**, cách nhau 3 giây, phân loại `ok | challenge | blocked | http_error | unreachable`, lưu vào bảng `domain_gate` (domain, thời điểm, HTTP code, chi tiết, URL đã thử). 43 domain còn lỗi → khoảng 2 phút.
2. **Lọc theo cổng** trong cell chọn URL: domain có verdict khác `ok` bị bỏ khỏi hàng đợi, URL vẫn `pending`, log rõ số URL bị giữ lại.
3. **`DOMAIN_GATE_ONLY = {nhathuoclongchau.com.vn, tamanhhospital.vn}`**: notebook không xếp 79.598 + 4.271 URL vào hai domain đã chặn (khớp kết luận review 20/10).
4. **Sửa đường `halt`**: domain bị halt thì URL giữ `status='pending'`, `http_code=None`, `error_msg='domain_halted: ...'`, **không tăng `attempts`** — không còn `blocked` giả.
5. Cập nhật mô tả kiến trúc (mục 10) và ghi chú vận hành; bỏ câu "Long Châu chạy 0,5 req/s" vì nó không còn là cơ chế bảo vệ thật.

Kiểm chứng đã chạy: 40 cell parse sạch (`ast.parse`); DDL `domain_gate` tạo được trên bản sao `status.duckdb`; `probe_domain` trả `ok` với trang 200 và `challenge` với trang 403 có `challenge-platform` (server local); bộ lọc cổng bỏ đúng 75.598 URL longchau; đoạn `halt` mới giữ `pending` và không tăng `attempts`.

## 5. 75.598 URL còn lại: chọn một trong ba

| Cách | Việc phải làm | Thời gian | Rủi ro |
|---|---|---|---|
| **A. Trình duyệt thật trên máy nhà** | Mở Chrome (không headless) bằng profile riêng, vào 1 URL; nếu trang hiện nội dung thì chạy bộ thu bằng CDP/Playwright có cửa sổ, 1 trang mỗi 2–2,5 giây, cùng format shard của `crawl/crawl_home.py`, resume theo `status.csv` | ~44–55 giờ, chia 2–3 đêm | IP nhà đã bị gắn cờ; nếu bắn nhanh sẽ bị chặn lại và mất luôn đường này |
| **B. Ghi nhận khoảng trống** | Thử đúng 1 lần/URL (cần ~21 giờ ở 1 req/s) rồi ghi `blocked` + lý do, đưa vào báo cáo chất lượng | ~1 ngày | Mất 6,2% corpus; nếu quy định "đã thử" tính theo request đã gửi thì vẫn phải thử đủ |
| **C. Xin nguồn** | Hỏi BTC/đối tác có đầu mối dữ liệu hoặc quyền truy cập cho domain này | không kiểm soát được | Không phụ thuộc kỹ thuật, nhưng có thể không kịp DL |

Không nên: xoay proxy, giải captcha, mua dịch vụ vượt chặn — trái kết luận review 19–20/10 và dễ mất luôn IP nhà.

## 6. 4.000 dòng `blocked` đang có

Chúng là false negative (URL chưa từng được server trả nội dung, chỉ bị challenge), nên khi có đường lấy dữ liệu thì đưa về `pending` để crawl lại. Chạy có chủ ý, sau khi đã sao lưu `status.duckdb`:

```sql
UPDATE crawl_status
SET status='pending', http_code=NULL, content_type=NULL, n_bytes=NULL,
    attempts=0, fetched_at=NULL, shard=NULL, sha1_raw=NULL,
    error_msg='requeue: 403 challenge 20/10, chưa lấy được nội dung'
WHERE lower(url) LIKE '%nhathuoclongchau.com.vn%' AND status='blocked';
```

Cell reset hiện tại (cell 21) **không** đụng tới `blocked`, nên 4.000 dòng này sẽ nằm nguyên cho tới khi chạy câu trên.
