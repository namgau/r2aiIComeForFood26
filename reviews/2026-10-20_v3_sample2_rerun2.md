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
3. Crawl. **Chưa xong 1,2 triệu URL**: `status.duckdb` lúc 19:35 ngày 20/10 có 803.233/1.220.598 `ok` (65,8%). Crawler báo "xong" chỉ là hết hàng đợi của lần chạy đó. Mỗi lần chạy xong, xem trạng thái theo domain bằng đoạn code ở mục 5. Việc còn lại, theo thứ tự:

   | Domain | Còn thiếu | Việc |
   |---|---|---|
   | **PubMed** | **khoảng 225.000** | Drive `crawl/pubmed/` mới có 15 batch × 1.000 bài (16/10). Đây là 20% corpus và là toàn bộ phần tiếng Anh. Europe PMC `searchPOST` 1.000 PMID mỗi request, khoảng 225 request. Có rồi mà chưa đẩy thì đẩy lên, chưa có thì chạy ngay |
   | 120ask | 61.932 `pending` | Đồng bộ shard và `status.duckdb` từ VPS lên Drive |
   | 39.net (20 subdomain) | khoảng 9.000 | Crawl lại 9.027 id đã đặt lại, 1 request/giây |
   | vov.vn | 9.784 | `httpx` bị 403 ở mọi IP. Thử Playwright Chrome headless, khoảng 1 trang mỗi 2 giây. Không được thì báo NT |
   | suckhoedoisong.vn, thanhnien.vn | 250 | Lỗi HTTP/2 `StreamReset`: chạy lại với `http2=False` |
   | pmc-ecm-healthblog.beta.pharmacity.io | 5.333 | Bỏ: trình duyệt thật cũng bị 403 |
   | article.iiyi.com, bingli.iiyi.com | 734 | 521, máy chủ gốc chết: mỗi ngày thử lại một lần |
   | nhathuoclongchau.com.vn, tamanhhospital.vn | | **Bỏ khỏi crawler**, NT crawl ở nhà (mục 4). 4.000 `blocked` 403 trong DB của mày là nhathuoclongchau, lần chạy 18:11–19:15 ngày 20/10 |
   | zysjonline.com | 6.591 | Không crawl: NT có bản dump chính thức |

   Lỗi 404 rải rác (khoảng 200) và 102 URL thaythuocvietnam trỏ thẳng tới file ảnh: không cần làm gì.
4. T2.2 `textproc/`: hạn 21/10 (`PHAN_CONG.md`).

## 4. Shard NT crawl ở nhà

NT chạy `crawl/crawl_home.py` cho 79.598 URL nhathuoclongchau và 3.823 URL tamanhhospital (các id chưa `ok` trong DB ngày 19/10).
- tamanhhospital: xong 20/10, 3.821 trang `ok`, 2 trang 404.
- nhathuoclongchau: mới có 3.472 trang. Cloudflare chặn cả IP ("Sorry, you have been blocked", trang chủ cũng 403), và ngưỡng chặn tụt dần sau mỗi lần bị chặn:

  | Lúc (20/10) | Tốc độ | Bị chặn sau khoảng |
  |---|---|---|
  | 20:15 | 1,4 request/giây | 1.500 trang |
  | 20:46 | 0,5 request/giây | 300 trang |
  | 23:01 | 0,44 request/giây | 134 trang |
  | 23:50 | 0,2 request/giây | 120 trang |

  Một IP nhà chỉ lấy được vài nghìn trang mỗi ngày, nên **không lấy hết 79.598 trang trước 31/10**. NT để IP nghỉ qua đêm, rồi crawl chậm theo thứ tự ưu tiên: URL nào có tiêu đề khớp với truy vấn của đề thì lấy trước. Mày tính phần Long Châu chỉ có một phần.

### Mày crawl Long Châu cùng tao từ máy ở nhà

Danh sách URL Long Châu còn lại đã xếp theo độ khớp với truy vấn của đề. Chia theo id: **tao lấy id chẵn, mày lấy id lẻ**, cả hai đi theo thứ tự xếp hạng nên đều lấy bài liên quan trước. File của mày có sẵn trong repo: `crawl/longchau_ranked_tv.csv` (35.754 id lẻ, cập nhật 21/10 10:38). File đã bỏ hết id tao có, kể cả khoảng 1.300 id lẻ tao lấy đêm 21/10 mà `--skip-first-odd 2717` không bỏ được. **Chạy đúng thứ tự trong file, không theo thứ tự id, và chỉ lấy id có trong file.**

1. Chỉ chạy trên **máy ở nhà mày**, mạng gia đình. Không Colab, VPS, VPN.
2. Thử trước: `curl -s -o NUL -w "%{http_code}" -A "Mozilla/5.0" https://nhathuoclongchau.com.vn/`. Ra 200 mới chạy; ra 403 thì IP đó đang bị chặn.
3. Pull repo. `pip install httpx brotli zstandard charset-normalizer`.
4. Chạy từ thư mục gốc repo, giữ nguyên tham số:
   ```
   python crawl/crawl_home.py --corpus crawl/longchau_ranked_tv.csv --out crawl_home_tv --rate nhathuoclongchau.com.vn=0.25 --ramp 0.05 0.025 20 --workers 1 --pauses --shard-prefix tv
   ```
   Bắt đầu 0,05 request/giây, 20 phút không bị chặn thì tăng thêm 0,025, tối đa 0,25 (máy tao bị chặn sau 33 phút ở 0,3). Bị chặn lần đầu là tự dừng hẳn. Hôm sau chạy lại đúng lệnh đó, nó tự tiếp từ chỗ dừng.
5. Không sửa tốc độ, không chạy lại liên tục khi đang bị chặn. Xong đưa thư mục `crawl_home_tv` lên Drive `crawl/html_home_tv/`. Laptop thì để mở nắp và cắm sạc: script chỉ chặn máy tự ngủ khi để không, gập nắp là máy ngủ và crawl dừng.
6. Muốn dùng `crawl/longchau_odd.py` (crawl4ai) thay cho bước 4 thì phải: lấy hàng đợi từ `crawl/longchau_ranked_tv.csv` theo đúng thứ tự (không lấy từ DB); shard đặt tên `tv_shard_*`, không phải `home_shard_*` vì trùng tên shard của tao lúc gộp; giữ 30 giây mỗi URL và dừng khi gặp chặn như mày đã làm. crawl4ai trả HTML snapshot chứ không phải bytes gốc, nên gửi tao 20 trang đầu để chạy thử extractor trước khi chạy dài.
7. Commit `3e752e6` trên `Huyprime1` thêm 2 dòng vào `crawl/crawl_home.py` để chặn Long Châu ("odd-ID-only"). **Bỏ 2 dòng đó trước khi merge vào main**: máy tao chạy `crawl_home.py` cho phần id chẵn, có 2 dòng đó là không chạy được.

### Cảnh báo chặn, áp dụng mọi domain

- **Không gửi request nào tới nhathuoclongchau.com.vn từ Colab hay VPS.** Request bị 403 cũng bị tính, và mỗi lần chặn sau dễ dính hơn lần trước. Thêm `nhathuoclongchau.com.vn` vào `SKIP_DOMS` và **xóa cell đặt lại Long Châu về `pending`**. Cách duy nhất được phép là chạy `crawl/crawl_home.py` trên máy ở nhà mày như mục trên.
- **Domain nào bắt đầu trả 403/429 hàng loạt thì dừng domain đó ngay**, nghỉ vài tiếng rồi thử 1 request. Không retry liên tục, không tự đặt lại `blocked` về `pending` mỗi lần chạy.
- 39.net: giữ 1 request/giây chung cho mọi subdomain. Thấy `verify.html` quay lại là dừng.
- vov.vn (nếu thử Playwright): tối đa 1 trang mỗi 2 giây, dính 403 là dừng.
- **Không dùng VPN, proxy hay đổi IP để lách chặn.** Site đã chặn có chủ ý thì lách là vi phạm, và IP đang dùng sẽ bị chặn lâu hơn.

Xong NT đưa lên Drive `crawl/html_home_nt/`:

- `home_shard_NNNNN.jsonl.zst`: mỗi file 2.000 bản ghi, **đúng 6 trường như crawler của mày** (`id`, `final_url`, `http_code`, `content_type`, `encoding`, `body_b64`). NT đã thử đọc bằng đúng cách notebook đọc.
- `status.csv`: các cột của `crawl_status` cộng thêm `shard_file`. Một id có thể có nhiều dòng; **lấy dòng cuối**. Dòng thiếu `status` là dòng bị cắt khi mất điện, bỏ qua.

Mày gộp:
- chép shard vào `crawl/html/`, đổi tên theo số shard tiếp theo của mày;
- cập nhật `status.duckdb` bằng dòng cuối của mỗi id, cột `shard` lấy số shard mới;
- trích bằng build v26 như mọi shard khác. Hints của hai domain đã có trong `crawl/container_hints.csv`.

Shard `tv_shard_*` và `status.csv` trong `crawl_home_tv` của mày gộp y như vậy.

## 5. Xem trạng thái crawl theo domain

Chép file DB ra trước rồi mở chế độ chỉ đọc. Mở thẳng file đang được crawler giữ thì sẽ bị khóa. Có file `.wal` đi kèm thì chép luôn.

```python
import duckdb, shutil, os
src = '/content/drive/MyDrive/r2ai_data/crawl/status.duckdb'
shutil.copy(src, '/content/status_copy.duckdb')
if os.path.exists(src + '.wal'):
    shutil.copy(src + '.wal', '/content/status_copy.duckdb.wal')
con = duckdb.connect('/content/status_copy.duckdb', read_only=True)
con.sql("""
    SELECT regexp_replace(lower(split_part(url, '/', 3)), '^www[.]', '') AS domain,
           count(*) AS total,
           sum((status = 'ok')::int) AS ok,
           sum((status <> 'ok')::int) AS not_ok,
           string_agg(DISTINCT status || coalesce(':' || CAST(http_code AS INT), ''), ' ') AS statuses
    FROM crawl_status
    GROUP BY 1 HAVING not_ok > 0
    ORDER BY not_ok DESC
""").show(max_rows=80)
```
