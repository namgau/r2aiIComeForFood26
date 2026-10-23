# Canonical crawl snapshot

Snapshot updated: 2026-10-23T19:26:39.765821+00:00

This is the local canonical crawl store at `D:/r2ai_data/crawl`, including domains other than Nhà thuốc Long Châu. It contains 310 completed HTML shards (16,077 raw records; 681,989,852 compressed bytes) and a compressed DuckDB status snapshot (1,220,598 status rows, 822,433 marked ok).

Decompress `status.duckdb.zst` to `status.duckdb` beside `html/`; for example, `python -c "import zstandard as z; z.ZstdDecompressor().copy_stream(open('status.duckdb.zst','rb'), open('status.duckdb','wb'))"`. `manifest.csv` lists every local shard, size, SHA-256 and record count.

## Pharmacity status

`pharmacity_status.csv` exports every `crawl_status` row for source hosts `pmc-ecm-healthblog.beta.pharmacity.io` and `pharmacity.vn` at the snapshot time. It includes the original URL, final URL, status, HTTP code, attempts, timestamp, shard number, and `local_html_file_state` (`present`, `missing`, or `no_shard`). The beta host has 5,333 URLs: 5,308 `ok`, 12 `blocked`, 10 `http_error`, and 3 `non_html`. The public host has 69 URLs: 65 `ok` and 4 `http_error`.

All beta `ok` rows point to local HTML files at this snapshot. The 65 public-host `ok` rows point to an older shard absent from this machine; their statuses are exported, but their HTML bodies are not included here.

The DB also references 85 `ok` shards absent from this machine; see `missing_shards.csv`. Many older shards are in the [team Drive crawl/html folder](https://drive.google.com/drive/folders/1ojdGNBjw2ZC0euoX4qs2EDyN6ozSxv_k). This snapshot does not claim those absent files. The local crawler can add more shards after this snapshot.

DuckDB SHA-256 after decompression: `a879998854c93a3622f1162549f59e6142e2138117be10686a09bf3a375c2cab`.
