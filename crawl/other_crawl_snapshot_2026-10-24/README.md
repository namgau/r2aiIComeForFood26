# Canonical crawl snapshot

Snapshot updated: 2026-10-23T18:31:29.440040+00:00

This is the local canonical crawl store at `D:/r2ai_data/crawl`, including domains other than Nhà thuốc Long Châu. It contains 301 completed HTML shards (15,659 raw records; 632,409,568 compressed bytes) and a compressed DuckDB status snapshot (1,220,598 status rows, 821,808 marked ok).

Decompress `status.duckdb.zst` to `status.duckdb` beside `html/`; for example, `python -c "import zstandard as z; z.ZstdDecompressor().copy_stream(open('status.duckdb.zst','rb'), open('status.duckdb','wb'))"`. `manifest.csv` lists every local shard, size, SHA-256 and record count.

The DB also references 85 `ok` shards absent from this machine; see `missing_shards.csv`. Many older shards are in the [team Drive crawl/html folder](https://drive.google.com/drive/folders/1ojdGNBjw2ZC0euoX4qs2EDyN6ozSxv_k). This snapshot does not claim those absent files. The local crawler can add more shards after this snapshot.

DuckDB SHA-256 after decompression: `df16bfd539d04d344a1313c76252c485920aee5180b13a5e9faec16a8034d307`.
