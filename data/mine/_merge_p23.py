# -*- coding: utf-8 -*-
"""Merge p23 paginated data into 601000 and 601225 dossiers (round 2)."""
import json, datetime
today = datetime.date.today().isoformat()

def merge(code, src_id, src_title, ents, rels):
    p = 'companies/%s/dossier.json' % code
    d = json.load(open(p, encoding='utf-8'))
    ids = {e['id'] for e in d['entities']}
    names = {e['name'] for e in d['entities']}
    id2name = {e['id']: e['name'] for e in d['entities']}
    rel_pairs = {(r['from'], r['to'], r['type']) for r in d['relationships']}
    if not any(s['id'] == src_id for s in d['sources']):
        d['sources'].append({"id": src_id, "title": src_title, "url": "open.kuaicha365.com", "kind": "registry", "observed_at": today})
    n_e = 0
    for e in ents:
        if e['name'] in names:
            continue
        if e['id'] in ids:
            continue
        d['entities'].append(e); ids.add(e['id']); names.add(e['name']); n_e += 1
    n_r = 0
    for r in rels:
        if r['from'] not in ids or r['to'] not in ids:
            continue
        k = (r['from'], r['to'], r['type'])
        if k in rel_pairs:
            continue
        d['relationships'].append(r); rel_pairs.add(k); n_r += 1
    d['meta']['as_of'] = today
    json.dump(d, open(p, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    return len(d['entities']), n_e, len(d['relationships']), n_r

# ========== 唐山港 p2/p3 ==========
src1 = "S-MINE-601000-KUAICHA-P23"
T = [
    ("唐山外轮理货有限公司", 84.0, "company", "外轮理货"),
    ("唐山港集团物业服务有限公司", 100.0, "company", "物业服务"),
    ("唐山港集团海正房地产开发有限公司", 100.0, "company", "海正房地产"),
    ("洋浦华诚海运有限公司", 60.0, "company", "洋浦海运"),
    ("唐山津航疏浚工程有限责任公司", 30.0, "company", "津航疏浚"),
    ("京唐港液体化工码头有限公司", 100.0, "company", "液体化工码头"),
    ("唐山港口实业集团新港开发有限公司", 100.0, "company", "新港开发"),
    ("唐山港集团信息产业发展有限公司", 100.0, "company", "信息产业"),
    ("唐山港口实业集团京唐港区港机港务有限公司", 100.0, "company", "港机港务"),
    ("唐山港集团物流有限公司", 100.0, "company", "物流"),
    ("唐山港集团国际货运有限公司", 95.0, "company", "国际货运"),
    ("唐山港集团唐山湾国际物流有限公司", 70.0, "company", "唐山湾物流"),
    ("张家口市交通建设投资控股集团有限公司", 1.0074, "investor", "经河北建投交投间接0.88%"),
    ("中国雄安集团有限公司", 0.7432, "investor", "经河北建投交投间接0.59%"),
]
ents1, rels1 = [], []
for i, (nm, ratio, ty, summ) in enumerate(T):
    eid = "co-ts-x%d" % i
    ents1.append({"id": eid, "name": nm, "short_name": None, "type": ty, "status": "current",
                  "cluster": "tsport-sub" if ty == "company" else "tsport-sh", "importance": 2,
                  "summary": summ, "aliases": [], "sources": [src1], "fields": [], "facts": [{"text": "快查 持股%.2f%%" % ratio}]})
    rtype = "ownership" if ratio == 100.0 else "investment"
    frm = "co-tsport" if ty == "company" else "co-tsport"  # 股东方锚定唐山港
    rels1.append({"id": "r-ts-2x%d" % i, "from": frm, "to": eid, "type": rtype,
                  "label": "持股%.2f%%" % ratio, "percent": ratio, "date": today,
                  "status": "current", "nature": "capital", "sources": [src1]})
print("唐山港 merge:", merge('601000', src1, "快查 对外投资p2/p3+股东p2/p3(2026-12-03)", ents1, rels1))

# ========== 陕西煤业 p2/p3 ==========
src2 = "S-MINE-601225-KUAICHA-P23"
S = [
    ("陕西省煤层气开发利用有限公司", 86.3409, "company", "煤层气开发(控股)"),
    ("陕西神渭煤炭管道运输有限责任公司", 100.0, "company", "神渭输煤管道"),
    ("陕西煤业物资有限责任公司", 100.0, "company", "物资供应"),
    ("陕西小保当矿业有限公司", 55.0, "company", "小保当煤矿(控股)"),
    ("陕西陕煤彬长矿业有限公司", 100.0, "company", "彬长矿业"),
    ("陕西陕煤黄陵矿业有限公司", 100.0, "company", "黄陵矿业"),
    ("陕西陕煤铜川矿业有限公司", 100.0, "company", "铜川矿业"),
    ("陕西陕煤蒲白矿业有限公司", 100.0, "company", "蒲白矿业"),
    ("陕西陕煤韩城矿业有限公司", 100.0, "company", "韩城矿业"),
    ("陕西陕煤澄合矿业有限公司", 100.0, "company", "澄合矿业"),
    ("陕西陕煤榆北煤业有限公司", 100.0, "company", "榆北煤业"),
    ("陕西煤业化工物资集团有限公司", 100.0, "company", "化工物资集团"),
]
ents2, rels2 = [], []
for i, (nm, ratio, ty, summ) in enumerate(S):
    eid = "co-sx-x%d" % i
    ents2.append({"id": eid, "name": nm, "short_name": None, "type": ty, "status": "current",
                  "cluster": "sxcoal-sub", "importance": 3 if ratio >= 80 else 2,
                  "summary": summ, "aliases": [], "sources": [src2], "fields": [], "facts": [{"text": "快查 持股%.2f%%" % ratio}]})
    rtype = "ownership" if ratio >= 50 else "investment"
    rels2.append({"id": "r-sx-2x%d" % i, "from": "co-sxcoal", "to": eid, "type": rtype,
                  "label": "持股%.2f%%" % ratio, "percent": ratio, "date": today,
                  "status": "current", "nature": "capital", "sources": [src2]})
print("陕西煤业 merge:", merge('601225', src2, "快查 对外投资p2/p3+股东p2/p3(2026-12-03)", ents2, rels2))