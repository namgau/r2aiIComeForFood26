# Canonical crawl snapshot

Snapshot updated: 2026-10-26 (Asia/Bangkok).

This is the canonical crawl store from `D:/r2ai_data/crawl`: 374 completed HTML shards, 22,446 raw records, and 862,490,180 compressed HTML bytes. The compressed DuckDB contains 1,220,598 status rows, including 825,575 marked `ok`.

To read the snapshot, decompress `status.duckdb.zst` to `status.duckdb` beside `html/`. For example:

```bash
python -c "import zstandard as z; z.ZstdDecompressor().copy_stream(open('status.duckdb.zst','rb'), open('status.duckdb','wb'))"
```

`manifest.csv` lists every included shard, compressed size, SHA-256, and raw record count.

## Long Châu odd-ID crawl

`longchau_status.csv` covers all 5,890 selected IDs. **5,879 are `ok` (HTTP 200)** and each has a raw HTML record in a shard included here. **11 returned HTTP 404** on the latest retry and have no recovered raw HTML. The 2,790 newly synchronized records are in `html/shard_00449.jsonl.zst` through `html/shard_00476.jsonl.zst`. We verified every successful Long Châu ID against its shard and raw-body SHA-1: no missing, duplicated, or mismatched records.

`local_html_file_state=present` means the referenced shard is included in this snapshot. For the 11 HTTP 404 rows, 9 retain an old reference to a missing historical shard and 2 have no shard; none is counted as a successful page.

## Other crawl data

`pharmacity_status.csv` retains the 5,402-URL Pharmacity export: 5,373 `ok` rows, including 5,308 beta-host pages with local HTML and 65 public-host rows whose historical shard is absent.

`missing_shards.csv` lists 83 historical shard references elsewhere in the DB that remain absent locally. They do not affect the 5,879 successful Long Châu pages in this snapshot. The earlier `crawl/longchau_tv_snapshot_2026-10-23` is a historical export.

DuckDB SHA-256 after decompression: `c2d7cbe0f88f4d8d6548c8ed7c98ff3f859d2dd5f952a50c90586830c3d05e4b`.

## Four-domain HTML supplement (2026-10-27)

[`../four_domain_html_snapshot_2026-10-27/`](../four_domain_html_snapshot_2026-10-27/) adds 677 raw HTML records for suckhoecongdongonline.vn, thanhnien.vn, suckhoedoisong.vn, and ask.39.net. Its manifest covers 927 IDs, including 250 already stored here. The supplement preserves raw bodies and includes per-record hashes and a verification script; it does not replace this historical DB snapshot.
