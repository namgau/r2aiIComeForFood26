"""Shared junk filter applied AFTER extraction (DAC_TA section 4, "loại bỏ hoàn toàn").

Drops blocks that are template junk on every page of a site: author/source lines,
"related" link lists, UI button labels, footers, image credits, copyright notices,
asker/doctor profile lines on Q&A sites. It never edits a kept block, so kept text stays
verbatim, and it rebuilds `text` and char offsets.

Validated on the gold set (eval/score_extraction.py): it must not lower recall on any page.

Usage:
    from extract.postfilter import filter_doc
    doc = filter_doc(doc)              # doc = {"text", "blocks", ...} in schema v2
    python -I extract/postfilter.py <in_dir> <out_dir>   # filter a folder of <id>.json
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

# exact UI labels / section titles that are never content
UI_LABELS = {
    # vi
    "Xem tất cả", "Kích thước chữ", "Mặc định", "Lớn hơn", "Có thể bạn quan tâm", "Chia sẻ", "Đã kiểm duyệt",
    "Không có từ khóa theo chữ cái đã chọn", "☰ Mục lục", "Tham vấn y khoa:", "Bình luận", "Gửi bình luận",
    "Xem thêm:", "Xem thêm", "Đọc thêm", "Tin liên quan", "TIN LIÊN QUAN", "Bài viết liên quan", "Các bài viết liên quan", "Cùng chuyên mục",
    # zh
    "隐藏详情", "我要咨询", "找医生", "举报", "举报/反馈", "搜索", "文", "没有更多了", "更多", "相关推荐", "医生作品",
    "推荐搜索", "优惠推荐", "您最近浏览的手术", "精彩推荐", "手术图文", "最受欢迎育儿热文", "其他人还在看",
    "相关问题", "相关文章推荐", "向医生提问", "栏目关注：", "分享到：",
    # en
    "Test your KnowledgeTake a Quiz!",
}
# a label that also takes the next block with it (label + value)
PAIR_LABELS = {"作者": 1, "评论": 1}
# after these markers, following short blocks are a link list until a long block appears
LIST_MARKERS = {"最受欢迎育儿热文", "其他人还在看", "Có thể bạn quan tâm", "Xem thêm:", "Xem thêm", "Tin liên quan",
                "TIN LIÊN QUAN", "Bài viết liên quan", "Các bài viết liên quan", "Cùng chuyên mục", "相关推荐", "推荐搜索", "精彩推荐", "相关文章推荐"}

# Source / author lines: only checked in the last TAIL_BLOCKS blocks of a document, because
# "Theo dõi ...", "Theo y học ..." are ordinary Vietnamese content (checked on 32K real docs).
TAIL_BLOCKS = 4
NOT_SOURCE = re.compile(r"^\(?Theo\s+(dõi|chân|đó|như|y học|Y học|Đông y|quan niệm|nghiên cứu|thống kê|khuyến cáo|"
                        r"hướng dẫn|các|một|nhiều|ý kiến)\b|[:：]$")
TAIL_PATTERNS = [re.compile(p) for p in (
    r"^\(?Theo\s[^.!?]{1,90}\)?$",
    r"^[^\s.!?]{1,20}(\s[^\s.!?]{1,20}){0,4}\s\(Theo [^)]{1,60}\)$",
    r"^(CTV|PV|BTV)\b[^.!?]{0,60}$",
)]
AUTHOR = re.compile(
    r"^([A-ZĐ][A-ZĐ.]{0,5}"                                   # PV, A.T, TTXVN
    r"|[A-ZĐÀ-Ỹ][\wÀ-ỹ.]*(\s[A-ZĐÀ-Ỹ][\wÀ-ỹ.]*){1,3}"         # Doãn Phong, Ngọc Lam, Trần Thị Thu
    r"|[\w.-]+\.(vn|com|net|org)"                               # Baoquangbinh.vn
    r"|Ảnh:\s.{1,30})$")

PATTERNS = [re.compile(p) for p in (
    r"^-?>{1,2}\s",                         # "-> ..." / ">> ..." inline related links
    r"^→\s",
    # dates / bylines glued to dates
    r"^•?\s*\d{1,2}/\d{1,2}/\d{4}(\s+\d{1,2}:\d{2})?$",
    r"^Cập nhật:\s*\d",
    r"^[^\d\s][^\d]{1,30}\d{1,2}/\d{1,2}/\d{4}$",
    r"^\d{4}-\d{2}-\d{2}( \d{2}:\d{2}(:\d{2})?)?$",
    r"^\w?\*{3,}\w?\s+\d{4}-\d{2}-\d{2}",       # ask.39 asker "a******5 2014-03-11 14:16"
    r"^(www\.)?[\w-]+(\.[\w-]+)+\s+\d{4}-\d{1,2}-\d{1,2}",  # "www.cnkang.com 2015-8-8 互联网"
    # VN footer / booking / reviewer boxes
    r"^(Cơ quan chủ quản|Giám đốc|Tổng [Bb]iên tập|Phó [Tt]ổng [Bb]iên tập|Giấy phép|@ Bản quyền|© |Bản quyền|"
    r"Đường dây nóng|Thông tin tòa soạn|Liên hệ quảng cáo|Trụ sở)",
    r"(Để đặt lịch khám|vui lòng bấm số HOTLINE|Liên hệ hotline \d)",
    r"^(Bác sĩ duyệt bài|Dược sĩ Đại học|Nội dung được kiểm duyệt)",
    r"^Chủ đề\s*:",
    # zh doctor profile, credits, copyright, wiki chrome
    r"^\S{2,4}\s+(主任医师|副主任医师|主治医师|医师|住院医师)(\s|$)",
    r"^擅长：",
    r"^图片由.{1,40}提供。?$",
    r"^39健康网\(www\.39\.net\)专稿",
    r"^（以上内容仅授权.{0,40}）$",
    r"^39健康网专业医疗保健信息平台",
    r"^中国领先的健康门户网站",
    r"未经(书面)?授权请勿转载。?$",
    r"^跳转到：",
    r"^\d+个分类:",
    r"^出自A\+医学百科",
    r"^关于“.{1,60}”的留言",
    r"^如您发现信息有误",
)]
TERMINAL = re.compile(r"[.。!！;；:：]$")


def is_junk(text: str) -> bool:
    t = text.strip()
    if t in UI_LABELS:
        return True
    if len(t) <= 200 and any(p.search(t) for p in PATTERNS):
        return True
    return False


def _is_author_tail(blocks: list[dict], i: int) -> bool:
    """Source or author line near the end: 'Theo GDTĐ', 'PV', 'A.T', 'Doãn Phong', 'Baoquangbinh.vn'."""
    b = blocks[i]
    if b.get("type") != "paragraph" or i < len(blocks) - TAIL_BLOCKS:
        return False
    t = b["text"].strip()
    if len(t) > 120 or NOT_SOURCE.search(t):
        return False
    if any(p.search(t) for p in TAIL_PATTERNS):
        return True
    return len(t) <= 30 and not re.search(r"[一-鿿\d()]", t) and bool(AUTHOR.match(t))


def filter_blocks(blocks: list[dict]) -> list[dict]:
    keep, skip_next, in_list = [], 0, False
    for i, b in enumerate(blocks):
        t = b.get("text", "").strip()
        if skip_next:
            skip_next -= 1
            continue
        if b.get("type") == "heading" and i == 0:          # never drop the title
            keep.append(b)
            continue
        if t in PAIR_LABELS:
            skip_next = PAIR_LABELS[t]
            continue
        if t in LIST_MARKERS:
            in_list = True
            continue
        if in_list:
            # a heading ends the link list (e.g. "NGUỒN THAM KHẢO" after "Có thể bạn quan tâm")
            if b.get("type") != "heading" and len(t) <= 100 and not re.search(r"[.。]$", t):
                continue                                   # still inside the link list
            in_list = False
        if is_junk(t) or _is_author_tail(blocks, i):
            continue
        keep.append(b)
    return keep


def rebuild(blocks: list[dict]) -> tuple[str, list[dict]]:
    text, out, pos = "", [], 0
    for b in blocks:
        if out:
            text += "\n\n"
            pos += 2
        nb = dict(b, char_start=pos, char_end=pos + len(b["text"]))
        out.append(nb)
        text += b["text"]
        pos += len(b["text"])
    return text, out


def filter_doc(doc: dict) -> dict:
    blocks = filter_blocks(list(doc.get("blocks", [])))
    text, blocks = rebuild(blocks)
    out = dict(doc, text=text, blocks=blocks)
    if "n_chars" in doc:
        out["n_chars"] = len(text)
    return out


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    src, dst = Path(sys.argv[1]), Path(sys.argv[2])
    dst.mkdir(parents=True, exist_ok=True)
    for f in sorted(src.glob("*.json")):
        doc = json.loads(f.read_text(encoding="utf-8"))
        (dst / f.name).write_text(json.dumps(filter_doc(doc), ensure_ascii=False), encoding="utf-8")


if __name__ == "__main__":
    main()
