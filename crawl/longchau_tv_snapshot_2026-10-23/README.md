# Long Châu TV crawl snapshot

Snapshot started: 2026-10-23T16:54:38.274862+00:00

Corpus: `crawl/longchau_tv_crawl_odd.csv` (5,890 odd IDs, SHA-256 `5c425a05cd7f4723f78c6c1c3d06bedb91e5e67c8301f340715383b5401c427e`).

Saved raw HTML: **2,501/5,890 IDs** in 26 Zstandard JSONL parts (59,426,641 compressed bytes). Remaining IDs had no saved raw page at snapshot time.

`raw/` contains the original crawler records (including base64 HTML bytes), filtered to the corpus and deduplicated by ID. Source priority: longchau_odd_fast, longchau_odd, longchau_odd_raw, crawl_home_tv. `manifest.csv` maps each exported ID to its source and part and gives the SHA-256 of the decoded HTML bytes. `status_history.csv` contains 2,534 attempt/status rows for corpus IDs from the same source directories; it is not a count of distinct pages.

Rebuild with `python scripts/export_longchau_tv_snapshot.py --corpus crawl/longchau_tv_crawl_odd.csv --data D:/r2ai_data/crawl --out NEW_OUTPUT_DIR`.
