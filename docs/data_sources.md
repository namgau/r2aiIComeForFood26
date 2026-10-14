# Nguồn dữ liệu và dịch vụ ngoài

Mỗi nguồn ngoài dùng trong pipeline phải có một dòng ở đây (quy định 2 trong `PHAN_CONG.md`): tên, URL, license/điều khoản, ngày tải, dùng để làm gì.

| Nguồn | URL | License / điều khoản | Ngày tải / thử | Dùng để |
|---|---|---|---|---|
| ViBioMIR – danh sách URL và truy vấn của BTC | https://huggingface.co/datasets/AIGuruTinix/ViBioMIR | CC BY-NC 4.0 (theo README) | 14/10/2026 | Corpus `links_corpus_vi_en_zh.parquet` (1.220.598 URL), `query.parquet` |
| Europe PMC REST API | https://europepmc.org/RestfulWebService | Điều khoản Europe PMC; bản ghi PubMed | thử 14/10/2026 | Tiêu đề, tóm tắt, từ khóa của 240.000 bài PubMed trong corpus |
| Bản dữ liệu chính thức của zysjonline.com (中醫世家) | https://zysjonline.com/download/ (link "网站数据下载" ở chân trang) | Site cho tải công khai; chưa thấy ghi license, cần kiểm tra | tải 14/10/2026 (`zysj-data.zip`, 249MB) | Nội dung các trang zysjonline trong corpus, thay cho crawl (nếu ánh xạ được URL) |
| NCBI E-utilities (EFetch) | https://www.ncbi.nlm.nih.gov/books/NBK25497/ | Chính sách sử dụng của NCBI (≤ 3 request/giây, 10 nếu có API key) | thử 14/10/2026 | Nguồn PubMed thay thế, giữ đúng thứ tự từ khóa |
