# -*- coding: utf-8 -*-
"""Create Ningbo Bank (002142) dossier from penetrated data."""
import json, datetime, os
today = datetime.date.today().isoformat()
SRC = {"id": "S-NBCB-KUAICHA", "title": "快查企业数据引擎 持股穿透+对外投资(2026-12-04)", "url": "open.kuaicha365.com", "kind": "registry", "observed_at": today}

E = []
R = []
def ent(i, n, sn, t, cl, imp, summ):
    E.append({"id": i, "name": n, "short_name": sn, "type": t, "status": "current", "cluster": cl,
              "importance": imp, "summary": summ, "aliases": [], "sources": ["S-NBCB-KUAICHA"], "fields": [], "facts": []})
def rel(i, f, t, ty, p, lab, nature="capital"):
    R.append({"id": i, "from": f, "to": t, "type": ty, "label": lab, "percent": p, "date": today,
              "status": "current", "nature": nature, "sources": ["S-NBCB-KUAICHA"]})

ent("co-nbcb", "宁波银行股份有限公司", "宁波银行", "company", "root", 5, "头部城商行上市公司(002142.SZ)，A股城商行龙头")
ent("inv-nbing", "宁波开发投资集团有限公司", "宁波开投", "investor", "nbcb-sh", 4, "第一大股东18.74%，宁波国资平台(宁波国资委40.59%持有)")
ent("inv-ocbc", "OVERSEA-CHINESE BANKING CORPORATION LIMITED", "华侨银行OCBC", "investor", "nbcb-sh", 4, "第二大股东18.69%，新加坡淡马锡旗下银行")
ent("inv-zjfinance", "浙江省财开集团有限公司", "浙江财开", "investor", "nbcb-sh", 3, "浙江省财政厅100%持有，间接持11.14%")
ent("inv-zjshebao", "浙江省浙财社保股权管理有限公司", "浙财社保", "investor", "nbcb-sh", 2, "浙江财开100%持有，2025-10新设，经宁波开投59.41%")
ent("gov-zj-finance", "浙江省财政厅", "浙江省财政厅", "investor", "nbcb-sh", 3, "终极实控(经财开100%→浙财社保→开投)")
ent("co-youngor", "雅戈尔时尚股份有限公司", "雅戈尔", "investor", "nbcb-sh", 4, "第三大股东10%，权益法核算，长期战略持股")
ent("gov-nb-sasac", "宁波市人民政府国有资产监督管理委员会", "宁波市国资委", "investor", "nbcb-sh", 3, "合计口径8.80%(经开投7.61%+轨道1.07%+宁兴0.12%)")
ent("inv-ningxing", "宁兴集团(宁波)有限公司", "宁兴集团", "investor", "nbcb-sh", 2, "宁波通商控股94.48%持有，经宁兴资管间接持股")
ent("co-ningyin-lc", "宁银理财有限责任公司", "宁银理财", "institution", "nbcb-sub", 3, "全资理财子公司，注册资本15亿")
ent("co-ningyin-xj", "浙江宁银消费金融股份有限公司", "宁银消金", "institution", "nbcb-sub", 3, "94.17%持股消金，注册资本36亿")
ent("co-yongying-zl", "永赢金融租赁有限公司", "永赢租赁", "institution", "nbcb-sub", 3, "全资金融租赁，注册资本70亿")
ent("co-yongying-jj", "永赢基金管理有限公司", "永赢基金", "institution", "nbcb-sub", 3, "71.49%控股公募基金，注册资本9亿")
ent("co-yongying-hk", "永赢国际资产管理有限公司", "永赢国际(香港)", "institution", "nbcb-sub", 2, "71.49%香港资管平台")
ent("co-unionpay-nb", "中国银联股份有限公司", "中国银联", "institution", "nbcb-invest", 2, "参股0.49%银行卡清算")
ent("co-donghai", "宁波东海银行股份有限公司", "宁波东海银行", "institution", "nbcb-invest", 2, "参股4.99%城商行")

rel("r-n-1", "gov-zj-finance", "inv-zjfinance", "ownership", 100.0, "省财政厅100%持财开")
rel("r-n-2", "inv-zjfinance", "inv-zjshebao", "ownership", 100.0, "财开100%持浙财社保")
rel("r-n-3", "inv-zjshebao", "inv-nbing", "ownership", 59.4078, "浙财社保经开投59.41%")
rel("r-n-4", "gov-nb-sasac", "inv-nbing", "ownership", 40.59, "宁波国资委持开投40.59%")
rel("r-n-5", "inv-nbing", "co-nbcb", "ownership", 18.74, "第一大股东")
rel("r-n-6", "inv-ocbc", "co-nbcb", "ownership", 18.69, "第二大股东")
rel("r-n-7", "co-youngor", "co-nbcb", "ownership", 10.0, "第三大股东，长期战略持股")
rel("r-n-8", "gov-zj-finance", "co-nbcb", "ownership", 11.1401, "省财政系合计11.14%")
rel("r-n-9", "gov-nb-sasac", "co-nbcb", "ownership", 8.8037, "市国资合计8.80%")
for i, (eid, pct) in enumerate([
    ("co-ningyin-lc", 100.0), ("co-ningyin-xj", 94.17), ("co-yongying-zl", 100.0),
    ("co-yongying-jj", 71.49), ("co-yongying-hk", 71.49), ("co-unionpay-nb", 0.4924),
    ("co-donghai", 4.99)]):
    rel("r-n-sub%d" % i, "co-nbcb", eid, "ownership" if pct == 100.0 else "investment", pct, "持股%.4f%%" % pct)

findings = [
    {"id": "f-nbcb-structure", "title": "三方制衡股权：宁波国资18.74%+OCBC 18.69%+浙财政系11.14%+雅戈尔10%", "text": "宁波开投(宁波国资)18.74%与华侨银行OCBC 18.69%差距仅0.05个百分点；浙江省财政厅经财开→浙财社保→开投穿透11.14%；雅戈尔时尚10%为第三大股东。外资+地方国资+民企三方制衡。", "sources": ["S-NBCB-KUAICHA"], "entity_ids": ["inv-nbing", "inv-ocbc", "inv-zjfinance", "co-youngor"]},
    {"id": "f-nbcb-sub", "title": "四金融牌照子公司：理财/消金/租赁/基金", "text": "宁银理财(15亿全资)、宁银消金(36亿,94.17%)、永赢租赁(70亿全资)、永赢基金(9亿,71.49%)+永赢国际(香港71.49%)；参股中国银联0.49%、宁波东海银行4.99%。", "sources": ["S-NBCB-KUAICHA"], "entity_ids": ["co-ningyin-lc", "co-ningyin-xj", "co-yongying-zl", "co-yongying-jj"]},
]

d = {
    "schema_version": 1,
    "meta": {"title": "宁波银行 完整资本网络调查", "subtitle": "资本网络穿透调查（雅戈尔关联扩散圆心）", "root_id": "co-nbcb",
             "as_of": today, "summary": "宁波国资(开投18.74%)+新加坡华侨银行OCBC(18.69%)+浙江省财政系(11.14%)+雅戈尔系(10%)的四角制衡股权结构；四金融牌照子公司+银联/东海银行参股。", "core_ids": ["co-nbcb", "inv-nbing", "inv-ocbc"], "language": "zh-CN", "navigation": []},
    "entities": E, "relationships": R, "sources": [SRC], "assets": [], "findings": findings,
    "sections": [], "questions": [], "archives": [], "timeline": [], "claims": [], "evidence_manifest": [], "metrics": [],
}
os.makedirs("companies/002142", exist_ok=True)
with open("companies/002142/dossier.json", "w", encoding="utf-8") as f:
    json.dump(d, f, ensure_ascii=False, indent=1)
print("wrote companies/002142/dossier.json: %d entities, %d rels" % (len(E), len(R)))