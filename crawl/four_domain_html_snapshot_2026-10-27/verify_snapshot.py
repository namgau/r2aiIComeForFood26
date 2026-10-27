"""Verify every referenced HTML body in the 927-ID export. Read-only."""
from pathlib import Path
import base64,collections,csv,hashlib,io,json
import zstandard

def read_csv(path):
    with path.open(encoding='utf-8-sig',newline='') as f:return list(csv.DictReader(f))

def require(condition,message):
    if not condition:raise ValueError(message)

def verify():
    folder=Path(__file__).resolve().parent;repo=folder.parents[1]
    summary=json.loads((folder/'summary.json').read_text(encoding='utf8'))
    rows=read_csv(folder/'manifest.csv');new_shards=read_csv(folder/'shards.csv')
    require(len(rows)==summary['verified_ids']==927,'Expected 927 manifest rows')
    require(len({r['id'] for r in rows})==927,'Duplicate manifest IDs')
    grouped=collections.defaultdict(dict)
    for row in rows:
        require(row['status']=='ok' and row['http_code']=='200','Unexpected manifest status')
        require(int(row['line']) not in grouped[row['shard_path']],'Duplicate shard line')
        grouped[row['shard_path']][int(row['line'])]=row
    for shard in new_shards:
        path=folder/shard['shard'];data=path.read_bytes()
        require(len(data)==int(shard['compressed_bytes']),f'Shard size mismatch: {path}')
        require(hashlib.sha256(data).hexdigest()==shard['sha256'],f'Shard hash mismatch: {path}')
    verified=[];all_new_ids=[]
    new_paths={str((folder/s['shard']).relative_to(repo).as_posix()):s for s in new_shards}
    for relative,expected in grouped.items():
        path=repo/relative;found=set();record_count=0
        with path.open('rb') as f,zstandard.ZstdDecompressor().stream_reader(f) as stream,io.TextIOWrapper(stream,encoding='utf8') as lines:
            for n,line in enumerate(lines,1):
                record_count+=1
                if relative in new_paths:
                    record=json.loads(line);all_new_ids.append(str(record['id']))
                elif n in expected:record=json.loads(line)
                else:continue
                if n not in expected:continue
                row=expected[n];body=base64.b64decode(record['body_b64'],validate=True)
                require(str(record['id'])==row['id'],f'ID mismatch: {relative}:{n}')
                require(record['http_code']==200 and bool(body),f'Missing HTTP 200 body: {row["id"]}')
                require(len(body)==int(row['n_bytes']),f'Body length mismatch: {row["id"]}')
                require(hashlib.sha1(body).hexdigest()==row['sha1_raw'],f'Body SHA-1 mismatch: {row["id"]}')
                require('html' in str(record.get('content_type','')).lower() or b'<html' in body[:8192].lower(),f'Non-HTML body: {row["id"]}')
                found.add(n);verified.append(row['id'])
        require(found==set(expected),f'Missing referenced lines: {relative}')
        if relative in new_paths:require(record_count==int(new_paths[relative]['records']),f'Wrong record count: {relative}')
    require(len(verified)==len(set(verified))==927,'Missing or duplicated verified ID')
    require(len(all_new_ids)==len(set(all_new_ids))==summary['new_raw_records']==677,'New shard IDs duplicated or incomplete')
    require(set(all_new_ids)=={r['id'] for r in rows if r['storage']=='added_in_this_snapshot'},'New shard ID set does not match manifest')
    require(sum(r['storage']=='existing_main' for r in rows)==summary['existing_main_records']==250,'Expected 250 existing records')
    for domain,counts in summary['domains'].items():
        domain_rows=[r for r in rows if r['domain']==domain]
        require(len(domain_rows)==counts['verified_ids'],f'Wrong domain total: {domain}')
        require(sum(r['storage']=='added_in_this_snapshot' for r in domain_rows)==counts['new_raw_records'],f'Wrong domain additions: {domain}')
    print('Verified 927 unique HTML IDs: 677 added + 250 existing; body hashes and all 4 new shard hashes match.')

if __name__=='__main__':verify()
