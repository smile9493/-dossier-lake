# -*- coding: utf-8 -*-
"""Create Zheshang Property Insurance dossier (non-listed entity, code-less)."""
import json, datetime, os
today = datetime.date.today().isoformat()
SRC = {"id": "S-ZSINS-KUAICHA", "title": "快查企业数据引擎 持股穿透+对外投资(2026-12-04)", "url": "open.kuaicha365.com", "kind": "registry", "observed_at": today}

E = []
R = []
def ent(i, n, sn, t, cl, imp, summ):
    E.append({"id": i, "name": n, "short_name": sn, "type": t, "status": "current", "cluster": cl,
              "importance": imp, "summary": summ, "aliases": [], "sources": ["S-ZSINS-KUAICHA"], "fields": [], "facts": []})
def rel(i, f, t, ty, p, lab, nature="capital"):
    R.append({"id": i, "from": f, "to": t, "type": ty, "label": lab, "percent": p, "date": today,
              "status": "current", "nature": nature, "sources": ["S-ZSINS-KUAICHA"]})

ent("co-zs-ins", "浙商财产保险股份有限公司", "浙商财险", "company", "root", 5, "浙江本土财险公司，注册资本50亿(2022增资后)")
ent("gov-zj-sasac", "浙江省人民政府国有资产监督管理委员会", "浙江省国资委", "investor", "zsins-sh", 4, "实际控制人(省内国资合计64.89%)")
ent("inv-zjjt", "浙江省交通投资集团有限公司", "浙江交投", "investor", "zsins-sh", 4, "第一大股东60.1%，省属交通基建集团(省国资委90%持有)")
ent("inv-zjcom", "浙江省商业集团有限公司", "浙江商业集团", "investor", "zsins-sh", 3, "交投100%持有，直接持15.3%+经国大4.8%=20.1%")
ent("inv-zjenergy", "浙江省能源集团有限公司", "浙能集团", "investor", "zsins-sh", 3, "省属能源，持12.0%")
ent("inv-zjjs", "浙江省经济建设投资有限公司", "浙江经建投", "investor", "zsins-sh", 2, "交投100%持有，持10.0%")
ent("inv-zjguoda", "浙江国大集团有限责任公司", "国大集团", "investor", "zsins-sh", 2, "浙江商业集团100%持有，持4.8%")
ent("co-youngor", "雅戈尔时尚股份有限公司", "雅戈尔", "investor", "zsins-sh", 4, "第一大民营股东12.6%")
ent("inv-chint", "正泰集团股份有限公司", "正泰集团", "investor", "zsins-sh", 3, "民营股东，持9.9%")
ent("gov-zj-finance", "浙江省财政厅", "浙江省财政厅", "investor", "zsins-sh", 2, "经财开→浙财社保穿透7.21%")
ent("co-zs-fund", "扬州中晖鑫汇股权投资合伙企业(有限合伙)", "中晖鑫汇基金", "investor", "zsins-invest", 2, "90.43%私募基金LP")
ent("co-zs-fund2", "杭州臻宏股权投资合伙企业(有限合伙)", "臻宏基金", "investor", "zsins-invest", 2, "50%基金LP(浙江金毅资管GP)")
ent("co-zs-fund3", "福州鼎晖稳致股权投资基金合伙企业(有限合伙)", "鼎晖稳致基金", "investor", "zsins-invest", 2, "3.55%鼎晖系基金LP")
ent("co-zs-xcc", "深圳中小财联投资有限责任公司", "中小财联", "institution", "zsins-invest", 2, "2.5%财险同业投资平台")

rel("r-z-1", "gov-zj-sasac", "inv-zjjt", "ownership", 90.0, "省国资委90%持交投")
rel("r-z-2", "inv-zjjt", "co-zs-ins", "ownership", 30.0, "交投直持30%")
rel("r-z-3", "inv-zjjt", "inv-zjcom", "ownership", 100.0, "交投100%持商业")
rel("r-z-4", "inv-zjcom", "co-zs-ins", "ownership", 15.3, "商业集团直持15.3%")
rel("r-z-5", "inv-zjcom", "inv-zjguoda", "ownership", 100.0, "商业100%持国大")
rel("r-z-6", "inv-zjguoda", "co-zs-ins", "ownership", 4.8, "国大持4.8%")
rel("r-z-7", "inv-zjjt", "inv-zjjs", "ownership", 100.0, "交投100%持经建投")
rel("r-z-8", "inv-zjjs", "co-zs-ins", "ownership", 10.0, "经建投持10%")
rel("r-z-9", "inv-zjenergy", "co-zs-ins", "ownership", 12.0, "浙能持12%")
rel("r-z-10", "gov-zj-sasac", "co-zs-ins", "ownership", 64.89, "国资穿透合计64.89%")
rel("r-z-11", "co-youngor", "co-zs-ins", "ownership", 12.6, "第一大民营股东")
rel("r-z-12", "inv-chint", "co-zs-ins", "ownership", 9.9, "民营股东")
rel("r-z-13", "gov-zj-finance", "co-zs-ins", "ownership", 7.21, "省财政穿透7.21%(经浙财社保)")
rel("r-z-14", "co-zs-ins", "co-zs-fund", "investment", 90.4331, "基金LP")
rel("r-z-15", "co-zs-ins", "co-zs-fund2", "investment", 50.0, "基金LP")
rel("r-z-16", "co-zs-ins", "co-zs-fund3", "investment", 3.5527, "基金LP")
rel("r-z-17", "co-zs-ins", "co-zs-xcc", "investment", 2.5, "同业平台")

findings = [
    {"id": "f-zsins-structure", "title": "浙江省国资主导：交投系60.1%+浙能12%，雅戈尔12.6%为最大民营股东", "text": "浙江交投(省国资委90%)合计60.1%(直持30%+商业15.3%+经建投10%+国大4.8%)，浙能12%；雅戈尔时尚12.6%为第一大民营股东，正泰集团9.9%紧随。浙江国资+双民企(雅戈尔/正泰)的混合结构。", "sources": ["S-ZSINS-KUAICHA"], "entity_ids": ["inv-zjjt", "co-youngor", "inv-chint"]},
    {"id": "f-zsins-funds", "title": "资金运用以股权基金LP为主：鼎晖/建发/中晖多GP", "text": "对外投资11条中10条为私募股权基金LP(中晖鑫汇90.43%、臻宏50%、南京稳致19.59%、厦门洛祺19.16%、丽水联瑞13.99%、建发恒稳贰/叁号、鼎晖稳致等)，GP覆盖鼎晖/厦门建发/中晖宁基/浙江金毅等；另参股同业平台中小财联2.5%。", "sources": ["S-ZSINS-KUAICHA"], "entity_ids": ["co-zs-fund", "co-zs-fund2", "co-zs-fund3"]},
]

d = {
    "schema_version": 1,
    "meta": {"title": "浙商财险 完整资本网络调查", "subtitle": "资本网络穿透调查（雅戈尔关联扩散圆心·非上市）", "root_id": "co-zs-ins",
             "as_of": today, "summary": "浙江省国资主导(交投系60.1%+浙能12%)、雅戈尔12.6%与正泰9.9%为民营股东的混合股权结构；资本运用聚焦鼎晖/建发等多GP股权基金", "core_ids": ["co-zs-ins", "inv-zjjt", "co-youngor"], "language": "zh-CN", "navigation": []},
    "entities": E, "relationships": R, "sources": [SRC], "assets": [], "findings": findings,
    "sections": [], "questions": [], "archives": [], "timeline": [], "claims": [], "evidence_manifest": [], "metrics": [],
}
os.makedirs("companies/zs-ins", exist_ok=True)
with open("companies/zs-ins/dossier.json", "w", encoding="utf-8") as f:
    json.dump(d, f, ensure_ascii=False, indent=1)
print("wrote companies/zs-ins/dossier.json: %d entities, %d rels" % (len(E), len(R)))