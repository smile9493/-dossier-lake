# -*- coding: utf-8 -*-
"""Merge Zijin 78-invest high-value increments + Wuliangye p2/p3 entities."""
import json, datetime
today = datetime.date.today().isoformat()

def merge(code, src_id, src_title, ents, rels, anchor):
    p = 'companies/%s/dossier.json' % code
    d = json.load(open(p, encoding='utf-8'))
    ids = {e['id'] for e in d['entities']}
    names = {e['name'] for e in d['entities']}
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

# ================= 紫金矿业 601899 =================
src = "S-MINE-601899-KUAICHA-ALL"
# 高价值新增（现有档案未覆盖），从 78 条 full 列表中精选
Z = [
    ("福建紫金稀贵金属有限公司", 100.0, "company", "贵金属(金/银)冶炼平台，注册资本50亿"),
    ("福建省金璞矿业投资有限公司", 100.0, "company", "矿业投资平台，注册资本50亿"),
    ("紫金矿业投资(上海)有限公司", 100.0, "company", "上海投资平台，注册资本10亿"),
    ("福建紫金矿业贸易有限公司", 100.0, "company", "贸易平台，注册资本10亿"),
    ("西藏紫金锂业有限公司", 100.0, "company", "西藏锂矿主体，注册资本20亿"),
    ("紫金矿业集团黄金珠宝有限公司", 100.0, "company", "黄金珠宝终端，注册资本7.3亿"),
    ("紫金矿业集团东北亚有限公司", 100.0, "company", "东北亚区域平台，注册资本6亿"),
    ("紫金矿业集团西南有限公司", 100.0, "company", "西南区域平台，注册资本11.8亿"),
    ("紫金国际矿业有限公司", 100.0, "company", "国际矿业投资平台，注册资本19.7亿"),
    ("福建紫金商务服务有限公司", 100.0, "company", "商务服务平台，注册资本5亿"),
    ("紫金矿业新能源新材料科技(长沙)有限公司", 100.0, "company", "长沙新能源新材料研发平台，注册资本2亿"),
    ("紫金智信智控(厦门)科技有限公司", 100.0, "company", "智控科技平台，注册资本8039万"),
    ("紫金环保科技有限公司", 100.0, "company", "环保治理平台，注册资本1亿"),
    ("紫金国际融资租赁(海南)有限公司", 100.0, "company", "海南融资租赁平台，注册资本2亿"),
    ("厦门紫金铜冠投资发展有限公司", 51.0, "company", "铜产业投资平台，注册资本17.2亿"),
    ("中色紫金地质勘查(北京)有限责任公司", 50.5, "company", "地质勘查合资平台，注册资本5.2亿"),
    ("福建马坑矿业股份有限公司", 33.61, "company", "马坑铁矿参股，注册资本11.1亿"),
    ("厦门紫金矿冶技术有限公司", 100.0, "company", "矿冶技术研发平台"),
    ("福建金山黄金冶炼有限公司", 100.0, "company", "金山黄金冶炼平台，注册资本3亿"),
    ("紫金天风期货股份有限公司", 44.0503, "institution", "期货牌照平台，参股44.05%"),
    ("紫金龙净环保新能源股份有限公司", 29.03, "institution", "新能源环保平台(与龙净合资重组)，参股29.03%"),
    ("新疆华健投资有限责任公司", 49.0, "company", "新疆投资平台，参股49%"),
    ("和静县备战矿业有限责任公司", 49.0, "company", "备战铁矿参股49%"),
    ("青海恒域丰盐化产业(集团)有限责任公司", 1.3862, "company", "盐化工参股1.39%"),
]
ents = []
rels = []
for i, (nm, ratio, ty, summ) in enumerate(Z):
    eid = "co-zijin-x%d" % i
    ents.append({"id": eid, "name": nm, "short_name": None, "type": ty, "status": "current",
                 "cluster": "zijin-sub", "importance": 3 if ratio >= 50 else 2,
                 "summary": summ, "aliases": [], "sources": [src], "fields": [], "facts": [{"text": "快查对外投资 持股%d%%" % ratio}]})
    rtype = "ownership" if ratio == 100.0 else "investment"
    rels.append({"id": "r-zi-x%d" % i, "from": "co-zijin", "to": eid, "type": rtype,
                 "label": "持股%.4f%%" % ratio, "percent": ratio, "date": today,
                 "status": "current", "nature": "capital", "sources": [src]})
print("紫金 merge:", merge('601899', src, "快查 对外投资全量78条精选(2026-12-03)", ents, rels, 'co-zijin'))

# ================= 五粮液 000858 补 p2/p3 =================
src2 = "S-MINE-000858-KUAICHA-23"
W = [
    ("宜宾五粮液酒类销售有限责任公司", 95.0, "company", "酒类销售核心(注册资本2亿)"),
    ("四川省宜宾五粮液酒厂有限公司", 99.0, "company", "酿酒主体"),
    ("四川省宜宾普拉斯包装材料有限公司", 100.0, "company", "普拉斯包装(注册资本6.5亿)"),
    ("四川省宜宾普什集团3D有限公司", 100.0, "company", "普什3D打印包装平台"),
    ("四川省宜宾环球格拉斯玻璃制造有限公司", 100.0, "company", "环球玻璃制造(注册资本2亿)"),
    ("四川省宜宾环球神州包装科技有限公司", 100.0, "company", "环球神州包装(纸制品/玻璃)"),
    ("四川省宜宾普光科技有限公司", 100.0, "company", "激光镭射全息防伪膜技术"),
    ("四川宜宾五粮液精美印务有限责任公司", 97.0, "company", "精美印务包装印刷"),
    ("四川省宜宾五粮液环保产业有限公司", 51.0, "company", "环保产业/污水处理(注册资本5.4亿)"),
    ("四川省宜宾五粮液投资(咨询)有限责任公司", 95.0, "company", "投资咨询平台(注册资本5000万)"),
    ("四川省宜宾五粮液供销有限公司", 99.0, "company", "供销平台"),
    ("宜宾真武山酒业有限责任公司", 100.0, "company", "真武山酒业(白酒生产)"),
    ("宜宾长江源酒业有限责任公司", 100.0, "company", "长江源酒业(粮储/白酒)"),
    ("宜宾世纪酒业有限责任公司", 100.0, "company", "世纪酒业(白酒生产)"),
    ("宜宾翠屏山酒业有限责任公司", 100.0, "company", "翠屏山酒业(白酒生产)"),
    ("宜宾酱酒酒业有限责任公司", 100.0, "company", "宜宾酱酒(酱香生产/包装)"),
    ("宜宾五粮液仙林生态酒业有限公司", 90.0, "company", "仙林生态酒业(生态酒/果酒)"),
    ("五粮液大世界(北京)商贸有限公司", 95.0, "company", "北京商贸展示平台"),
    ("瞭望东方传媒有限公司", 49.0, "company", "瞭望东方传媒参股49%(品牌传播)"),
    ("四川中国白酒金三角品牌运营发展股份有限公司", 1.0, "company", "川酒金三角品牌平台参股1%"),
]
ents2, rels2 = [], []
for i, (nm, ratio, ty, summ) in enumerate(W):
    eid = "co-wly-x%d" % i
    ents2.append({"id": eid, "name": nm, "short_name": None, "type": ty, "status": "current",
                  "cluster": "wly-sub", "importance": 3 if ratio >= 95 else 2,
                  "summary": summ, "aliases": [], "sources": [src2], "fields": [], "facts": [{"text": "快查对外投资 持股%d%%" % ratio}]})
    rtype = "ownership" if ratio == 100.0 else "investment"
    rels2.append({"id": "r-wl-x%d" % i, "from": "co-wly", "to": eid, "type": rtype,
                  "label": "持股%.4f%%" % ratio, "percent": ratio, "date": today,
                  "status": "current", "nature": "capital", "sources": [src2]})
print("五粮液 merge:", merge('000858', src2, "快查 对外投资p2/p3(2026-12-03)", ents2, rels2, 'co-wly'))