# -*- coding: utf-8 -*-
import json, datetime
today = datetime.date.today().isoformat()

def merge(code, src_id, src_title, ents, rels):
    p = 'companies/%s/dossier.json' % code
    d = json.load(open(p, encoding='utf-8'))
    ids = {e['id'] for e in d['entities']}
    rel_pairs = {(r['from'], r['to'], r['type']) for r in d['relationships']}
    if not any(s['id'] == src_id for s in d['sources']):
        d['sources'].append({"id": src_id, "title": src_title, "url": "open.kuaicha365.com", "kind": "registry", "observed_at": today})
    n_e = 0
    for e in ents:
        if e['id'] not in ids:
            d['entities'].append(e); ids.add(e['id']); n_e += 1
    n_r = 0
    for r in rels:
        k = (r['from'], r['to'], r['type'])
        if k not in rel_pairs:
            d['relationships'].append(r); rel_pairs.add(k); n_r += 1
    d['meta']['as_of'] = today
    json.dump(d, open(p, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    return len(d['entities']), n_e, len(d['relationships']), n_r

src1 = "S-MINE-601000-KUAICHA"
ents1 = [
    {"id": "gov-hb-sasac", "name": "河北省人民政府国有资产监督管理委员会", "short_name": "河北省国资委", "type": "investor", "status": "current", "cluster": "tsport-sh", "importance": 3, "summary": "经河北建设投资/河北国控间接控制唐山港(合计口径约35.3%)", "aliases": [], "sources": [src1], "fields": [], "facts": []},
    {"id": "inv-hbjt", "name": "河北港口集团有限公司", "short_name": "河北港口集团", "type": "investor", "status": "current", "cluster": "tsport-sh", "importance": 4, "summary": "河北省港口整合平台，经唐山港口实业44.88%+津冀投资1.81%合计持唐山港46.69%", "aliases": [], "sources": [src1], "fields": [], "facts": []},
    {"id": "inv-tsgk", "name": "唐山国控集团有限公司", "short_name": "唐山国控", "type": "investor", "status": "current", "cluster": "tsport-sh", "importance": 2, "summary": "唐山市国资平台，经曹妃甸国控间接持唐山港15.52%", "aliases": [], "sources": [src1], "fields": [], "facts": []},
    {"id": "inv-hbjtjt", "name": "河北建投交通投资有限责任公司", "short_name": "河北建投交通", "type": "investor", "status": "current", "cluster": "tsport-sh", "importance": 2, "summary": "直接持唐山港10.2%+经河北港口3.24%", "aliases": [], "sources": [src1], "fields": [], "facts": []},
    {"id": "inv-bbjingdai", "name": "北京北控京泰投资管理有限公司", "short_name": "北控京泰", "type": "investor", "status": "current", "cluster": "tsport-sh", "importance": 2, "summary": "北京市国资背景，持唐山港3.91%", "aliases": [], "sources": [src1], "fields": [], "facts": []},
    {"id": "co-ts-baoshui", "name": "唐山港集团保税物流有限公司", "short_name": "保税物流", "type": "company", "status": "current", "cluster": "tsport-sub", "importance": 2, "summary": "保税物流全资子公司", "aliases": [], "sources": [src1], "fields": [], "facts": []},
    {"id": "co-ts-tongxineng", "name": "唐山港通新能服务发展有限公司", "short_name": "通新能", "type": "company", "status": "current", "cluster": "tsport-sub", "importance": 2, "summary": "新能源服务(SOLAR/充电/储能/氢能)全资子公司", "aliases": [], "sources": [src1], "fields": [], "facts": []},
    {"id": "co-ts-yuanli", "name": "唐山港智慧国际物流园有限公司", "short_name": "智慧物流园", "type": "company", "status": "current", "cluster": "tsport-sub", "importance": 2, "summary": "多式联运物流园，持股74%", "aliases": [], "sources": [src1], "fields": [], "facts": []},
    {"id": "co-ts-coal-trading", "name": "全国煤炭交易中心有限公司", "short_name": "全国煤交中心", "type": "institution", "status": "current", "cluster": "tsport-invest", "importance": 2, "summary": "全国性煤炭交易平台，唐山港参股2%", "aliases": [], "sources": [src1], "fields": [], "facts": []},
]
rels1 = [
    {"id": "r-hbjt-1", "from": "inv-hbjt", "to": "inv-tsport-group", "type": "ownership", "label": "河北港口集团100%持有唐山港口实业", "percent": 100.0, "status": "current", "nature": "capital", "sources": [src1], "date": today},
    {"id": "r-hbjt-2", "from": "inv-hbjt", "to": "co-tsport", "type": "ownership", "label": "集团口径46.69%(实业44.88%+津冀1.81%)", "percent": 46.69, "status": "current", "nature": "capital", "sources": [src1], "date": today},
    {"id": "r-hbsac", "from": "gov-hb-sasac", "to": "inv-hbjt", "type": "ownership", "label": "省国资委控股河北港口集团", "percent": 56.9895, "status": "current", "nature": "capital", "sources": [src1], "date": today},
    {"id": "r-tsgk", "from": "inv-tsgk", "to": "co-tsport", "type": "investment", "label": "唐山国控间接15.52%", "percent": 15.5243, "status": "current", "nature": "capital", "sources": [src1], "date": today},
    {"id": "r-hbjtwh", "from": "inv-hbjtjt", "to": "co-tsport", "type": "investment", "label": "河北建投交通直接10.2%+间接3.24%", "percent": 11.7142, "status": "current", "nature": "capital", "sources": [src1], "date": today},
    {"id": "r-bjkj", "from": "inv-bbjingdai", "to": "co-tsport", "type": "investment", "label": "北控京泰持股", "percent": 3.91, "status": "current", "nature": "capital", "sources": [src1], "date": today},
    {"id": "r-tsb1", "from": "co-tsport", "to": "co-ts-baoshui", "type": "ownership", "label": "全资保税物流", "percent": 100.0, "status": "current", "nature": "capital", "sources": [src1], "date": today},
    {"id": "r-tsb2", "from": "co-tsport", "to": "co-ts-tongxineng", "type": "ownership", "label": "全资新能源平台", "percent": 100.0, "status": "current", "nature": "capital", "sources": [src1], "date": today},
    {"id": "r-tsb3", "from": "co-tsport", "to": "co-ts-yuanli", "type": "ownership", "label": "智慧物流园74%", "percent": 74.0, "status": "current", "nature": "capital", "sources": [src1], "date": today},
    {"id": "r-tsb4", "from": "co-tsport", "to": "co-ts-coal-trading", "type": "investment", "label": "参股全国煤交中心", "percent": 2.0, "status": "current", "nature": "capital", "sources": [src1], "date": today},
]
print("601000 merge:", merge('601000', src1, "快查 股东穿透+对外投资(2026-12-03)", ents1, rels1))

src2 = "S-MINE-601225-KUAICHA"
ents2 = [
    {"id": "gov-sx-sasac", "name": "陕西省人民政府国有资产监督管理委员会", "short_name": "陕西省国资委", "type": "investor", "status": "current", "cluster": "sxcoal-sh", "importance": 3, "summary": "经陕煤化工集团100%控股陕西煤业65.25%", "aliases": [], "sources": [src2], "fields": [], "facts": []},
    {"id": "inv-tplife", "name": "太平人寿保险有限公司", "short_name": "太平人寿", "type": "institution", "status": "current", "cluster": "sxcoal-sh", "importance": 2, "summary": "中国太平系保险资金，持陕西煤业1.18%", "aliases": [], "sources": [src2], "fields": [], "facts": []},
    {"id": "inv-sxyshs", "name": "陕西有色金属控股集团有限责任公司", "short_name": "陕西有色", "type": "investor", "status": "current", "cluster": "sxcoal-sh", "importance": 2, "summary": "陕西省属国企，持陕西煤业0.83%(交叉持股)", "aliases": [], "sources": [src2], "fields": [], "facts": []},
    {"id": "inv-huaneng", "name": "华能国际电力开发公司", "short_name": "华能开发", "type": "institution", "status": "current", "cluster": "sxcoal-sh", "importance": 2, "summary": "华能系电力央企，持陕西煤业0.63%", "aliases": [], "sources": [src2], "fields": [], "facts": []},
    {"id": "inv-sx-ximei-pay", "name": "陕西西煤支付有限公司", "short_name": "西煤支付", "type": "company", "status": "current", "cluster": "sxcoal-fin", "importance": 2, "summary": "2025-12新设非银行支付牌照公司，陕西煤业持股9%", "aliases": [], "sources": [src2], "fields": [], "facts": []},
    {"id": "inv-sx-sm-gyl", "name": "陕西陕煤供应链管理有限公司", "short_name": "陕煤供应链", "type": "company", "status": "current", "cluster": "sxcoal-sub", "importance": 3, "summary": "45.33%参股的煤炭供应链平台(注册资本45亿)", "aliases": [], "sources": [src2], "fields": [], "facts": []},
]
rels2 = [
    {"id": "r-sxsh", "from": "gov-sx-sasac", "to": "inv-sxcoal-group", "type": "ownership", "label": "省国资委100%持陕煤化工集团", "percent": 100.0, "status": "current", "nature": "capital", "sources": [src2], "date": today},
    {"id": "r-tplife", "from": "inv-tplife", "to": "co-sxcoal", "type": "investment", "label": "太平人寿持股", "percent": 1.18, "status": "current", "nature": "capital", "sources": [src2], "date": today},
    {"id": "r-sxys", "from": "inv-sxyshs", "to": "co-sxcoal", "type": "investment", "label": "陕西有色持股(省属交叉)", "percent": 0.83, "status": "current", "nature": "capital", "sources": [src2], "date": today},
    {"id": "r-hn", "from": "inv-huaneng", "to": "co-sxcoal", "type": "investment", "label": "华能开发持股", "percent": 0.63, "status": "current", "nature": "capital", "sources": [src2], "date": today},
    {"id": "r-xmpay", "from": "co-sxcoal", "to": "inv-sx-ximei-pay", "type": "investment", "label": "参股西煤支付(支付牌照)", "percent": 9.0, "status": "current", "nature": "capital", "sources": [src2], "date": today},
    {"id": "r-gyl", "from": "co-sxcoal", "to": "inv-sx-sm-gyl", "type": "investment", "label": "参股陕煤供应链平台", "percent": 45.3333, "status": "current", "nature": "capital", "sources": [src2], "date": today},
]
print("601225 merge:", merge('601225', src2, "快查 股东穿透+对外投资(2026-12-03)", ents2, rels2))