#!/bin/bash
# Private all-in: bge + PRF + Qwen3-Embedding-8B cosine + Qwen3-Reranker-8B, docs cut at score -2.5, chunks +-1400 chars
# for the top 185 docs, LZMA 256MB dictionary.
set -e
SP=$(dirname "$0"); P=C:/Users/Admin/miniconda3/envs/r2ai/python.exe; D=D:/r2ai_data/runs/sub3; O=$D/private/${TAG:-p2}
R=/home/iec/sontung_veryIMPORTANT/r2ai_tmp_sub2
cd "$SP"
[ -f $D/q8rr300.pkl ] || MSYS_NO_PATHCONV=1 python -I lab.py get $R/runs/sub3/q8rr300.pkl $D/q8rr300.pkl
$P rr2aux.py $D/q8rr300.pkl $D/q8rr_aux.pkl
$P combine_aux2.py $D/aux_${TAG:-p2}.pkl $D/prf400q.pkl:20:1 $D/q8cos_all.pkl:0:2 $D/q8rr_aux.pkl:0:${W_RR:-1}
$P make_sub3.py --run $D --extra $D/rerank_more.pkl $D/rerank_qemb.pkl $D/rerank_new.pkl $D/rerank_qemb8.pkl \
  --chunks D:/r2ai_data/chunks_sub2/s400 D:/r2ai_data/chunks_sub3add/s400 D:/r2ai_data/chunks_sub4add/s400 D:/r2ai_data/chunks_sub5add/s400 \
  --docs D:/r2ai_data/docs_sub2 D:/r2ai_data/docs_sub3add D:/r2ai_data/docs_sub4add D:/r2ai_data/docs_sub5add \
  --bz2 --pen 3 --n-docs 400 --thr ${THR:--2.5} --prf $D/aux_${TAG:-p2}.pkl --prf-k 0 --prf-w 1 --chunk-docs 185 --pad 1400 --out $O
ORDER=1 $P lzbig.py $O/s3_p3_f0_prf0w1_d400_k185_w1_pad1400_t${THR:--2.5}_bz.zip $O/${NAME:-P2_allin_k185_LZMA}.zip 256
ls -la $O
