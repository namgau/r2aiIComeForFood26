# R2AI 2026 – ViBioMIR

Code của đội cho vòng 3 R2AI 2026: truy hồi tài liệu y sinh đa ngôn ngữ (truy vấn tiếng Việt; tài liệu tiếng Việt, Anh, Trung).

## Đọc trước
- `PHAN_CONG.md`: phân công, quy định bắt buộc, schema dữ liệu, deadline.
- `DAC_TA_LAM_SACH_v1.md`: đặc tả làm sạch và trích xuất (phiên bản ghi ở dòng đầu).
- `docs/data_sources.md`: nguồn dữ liệu ngoài (bắt buộc cập nhật khi dùng nguồn mới).

## Quy định
- Repo **private**. Không commit dữ liệu (HTML, parquet, zip…) hay secrets (token HF, khóa RunPod, cookie); secrets để trong `.env`.
- Không dùng LLM đóng ở bất kỳ bước nào. Chỉ mô hình mở ≤ 15B, phát hành trước 01/08/2026.
- Dữ liệu nằm ngoài repo, ví dụ `D:\r2ai_data\` (xem `PHAN_CONG.md` mục 2.1).

## Cài đặt
```
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

## Công cụ đánh giá (`eval/`)
| Script | Việc |
|---|---|
| `r2ai_eval.py` | Chuẩn hóa văn bản theo luật BTC, tách token, LCS |
| `score_extraction.py` | Chấm bộ trích trên bộ chuẩn (recall, tỉ lệ rác, khối bắt buộc, heading, cổng duyệt) |
| `score_submission.py` | Chấm file nộp offline (P/R/F2 mức doc và chunk) |
| `gold_tools.py` | Tải HTML, tách khối, ghi bộ chuẩn |
| `make_gold_manifest.py` | Chọn trang cho bộ chuẩn, thống kê domain |

Ví dụ:
```
python eval/score_extraction.py --gold D:/r2ai_data/gold --pred D:/r2ai_data/reports/extract_gold --out D:/r2ai_data/reports/extract_scores
```

## Git
Nhánh `main` luôn chạy được. Mỗi việc một nhánh `tv/<việc>` hoặc `nt/<việc>`, merge qua pull request, NT duyệt.
