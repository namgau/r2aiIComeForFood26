# Canonical crawl snapshot

Snapshot updated: 2026-10-24T06:07:46.458554+00:00

This is the local canonical crawl store at `D:/r2ai_data/crawl`. It contains 346 completed HTML shards (19,656 raw records; 790,617,809 compressed bytes) and a compressed DuckDB status snapshot (1,220,598 status rows, 822,785 marked ok). The latest sync repaired 3,579 staged raw records by adding 36 canonical shards and updating their DuckDB shard references.

Decompress `status.duckdb.zst` to `status.duckdb` beside `html/`; for example, `python -c "import zstandard as z; z.ZstdDecompressor().copy_stream(open('status.duckdb.zst','rb'), open('status.duckdb','wb'))"`. `manifest.csv` lists every local shard, size, SHA-256 and record count.

## Status exports

`longchau_status.csv` contains all 5,890 reviewed Long Châu odd IDs with their DuckDB status and `local_html_file_state` (`present`, `missing`, or `no_shard`). At this capture, 3,089 of these IDs were `ok` with a local canonical HTML shard; 2,801 were not. The earlier `crawl/longchau_tv_snapshot_2026-10-23` is a dated historical export; the current raw pages are in this canonical snapshot.

`pharmacity_status.csv` contains all 5,402 Pharmacity source URLs: 5,308 beta-host `ok` and 65 public-host `ok`. It includes the original URL, final URL, status, HTTP code, attempts, timestamp, shard and local file state. The 65 public-host `ok` rows whose old shard is absent have status metadata here but no local HTML body.

The DB still references 83 `ok` or `non_html` shards absent from this machine; see `missing_shards.csv`. Some older shards may be in the [team Drive crawl/html folder](https://drive.google.com/drive/folders/1ojdGNBjw2ZC0euoX4qs2EDyN6ozSxv_k). The local crawler may add more records after this point-in-time snapshot.

DuckDB SHA-256 after decompression: `b850390c22baa1c49d587a1ff22bc24ec1102ecb14aa49e920f68c75ce22f0a1`.
