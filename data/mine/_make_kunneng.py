# -*- coding: utf-8 -*-
"""Create Kunneng Smart Energy dossier (non-listed entity)."""
import json, datetime, os
today = datetime.date.today().isoformat()
SRC = {"id": "S-KUNNENG-KUAICHA", "title": "快查企业数据引擎 持股穿透+对外投资(2026-12-04)", "url": "open.kuaicha365.com", "kind": "registry", "observed_at": today}

E = []
R = []
def ent(i, n, sn, t, cl, imp, summ):
    E.append({"id": i, "name": n, "short_name": sn, "type": t, "status": "current", "cluster": cl,
              "importance": imp, "summary": summ, "aliases": [], "sources": ["S-KUNNENG-KUAICHA"], "fields": [], "facts": []})
def rel(i, f, t, ty, p, lab, nature="capital"):
    R.append({"id": i, "from": f, "to": t, "type": ty, "label": lab, "percent": p, "date": today,
              "status": "current", "nature": nature, "sources": ["S-KUNNENG-KUAICHA"]})

ent("co-kunneng", "坤能智慧能源服务集团股份有限公司", "坤能智慧", "company", "root", 5, "综合能源服务集团（光伏/储能/绿电项目开发），成立于2018-08")
ent("inv-kn-energy", "宁波开投能源集团有限公司", "宁波开投能源", "investor", "kunneng-sh", 4, "第一大股东33.62%，宁波国资平台（宁波开投100%持有）")
ent("inv-kn-nbkt", "宁波开发投资集团有限公司", "宁波开投", "investor", "kunneng-sh", 3, "宁波国资委40.59%持有，100%持股开投能源")
ent("co-youngor", "雅戈尔时尚股份有限公司", "雅戈尔", "investor", "kunneng-sh", 4, "第二大股东29.81%，雅戈尔系能源布局")
ent("inv-kn-kewoprui", "宁波科沃普瑞股权投资管理合伙企业(有限合伙)", "科沃普瑞", "investor", "kunneng-sh", 3, "员工/管理层持股平台，持19.99%")
ent("inv-kn-zhongmao", "宁波众茂集团有限责任公司", "众茂集团", "investor", "kunneng-sh", 3, "镇海民营，经玖鸿实业100%持16.58%")
ent("inv-kn-jiuhong", "宁波镇海玖鸿实业投资有限公司", "玖鸿实业", "investor", "kunneng-sh", 2, "舟山九鸿99%持有，100%持众茂")
ent("gov-zj-finance", "浙江省财政厅", "浙江省财政厅", "investor", "kunneng-sh", 2, "经财开→浙财社保59.41%→宁波开投→开投能源穿透19.98%")
ent("co-kn-zhoukun", "株洲鑫坤新能源开发有限公司", "株洲鑫坤", "company", "kunneng-proj", 2, "80.01%控股，湖南新能源开发")
ent("co-kn-yuzhou", "湖南湘核智慧能源有限公司", "湘核智慧", "company", "kunneng-proj", 2, "35%参股，湖南太阳能/风电")
ent("co-kn-h2", "辰坤清氢(上海)绿色能源有限公司", "辰坤清氢", "company", "kunneng-new", 2, "2026-07新设，90%控股加氢/氢能项目")
ent("co-kn-h2b", "氢坤绿色能源(上海)有限公司", "氢坤绿能", "company", "kunneng-new", 2, "2026-01新设，45%参股氢能平台")
ent("co-kn-jx", "浙江江坤新能源科技有限公司", "江坤新能源", "company", "kunneng-proj", 2, "全资储能/太阳能服务")
ent("co-kn-ningxia", "宁夏裕泰坤能能源科技有限公司", "宁夏裕泰坤能", "company", "kunneng-proj", 2, "全资5000万，宁夏发电/光伏")
ent("co-kn-dingbian", "定边县甬坤能源科技有限公司", "定边甬坤", "company", "kunneng-proj", 2, "全资5000万，陕西定边风电/光伏")
ent("co-kn-saltpool", "盐池县盐坤能源科技有限公司", "盐池盐坤", "company", "kunneng-proj", 2, "全资5000万，宁夏盐池新能源")
ent("co-kn-f1", "宁波新坤企业管理有限公司", "新坤企管", "company", "kunneng-manage", 2, "全资企管平台")

rel("r-k-1", "co-youngor", "co-kunneng", "ownership", 29.8078, "雅戈尔29.81%第二大股东")
rel("r-k-2", "inv-kn-nbkt", "inv-kn-energy", "ownership", 100.0, "宁波开投100%持开投能源")
rel("r-k-3", "inv-kn-energy", "co-kunneng", "ownership", 33.6246, "开投能源33.62%第一大股东")
rel("r-k-4", "inv-kn-kewoprui", "co-kunneng", "ownership", 19.9916, "员工平台19.99%")
rel("r-k-5", "inv-kn-jiuhong", "inv-kn-zhongmao", "ownership", 100.0, "玖鸿100%持众茂")
rel("r-k-6", "inv-kn-zhongmao", "co-kunneng", "ownership", 16.576, "众茂16.58%")
rel("r-k-7", "gov-zj-finance", "co-kunneng", "ownership", 19.9756, "省财政穿透19.98%")
for i, (eid, pct) in enumerate([
    ("co-kn-zhoukun", 80.01), ("co-kn-yuzhou", 35.0), ("co-kn-h2", 90.0), ("co-kn-h2b", 45.0),
    ("co-kn-jx", 100.0), ("co-kn-ningxia", 100.0), ("co-kn-dingbian", 100.0), ("co-kn-saltpool", 100.0),
    ("co-kn-f1", 100.0)]):
    rel("r-k-s%d" % i, "co-kunneng", eid, "ownership" if pct == 100.0 else "investment", pct, "持股%.2f%%" % pct)

findings = [
    {"id": "f-kunneng-structure", "title": "双主股权：宁波国资(开投能源33.62%)+雅戈尔(29.81%)+员工平台(19.99%)", "text": "宁波开投能源系宁波开投100%全资、宁波国资委40.59%穿透；雅戈尔时尚29.81%第二大股东，共同构成国资+民企双主；科沃普瑞员工平台19.99%、镇海众茂系16.58%；省财政穿透19.98%。", "sources": ["S-KUNNENG-KUAICHA"], "entity_ids": ["inv-kn-energy", "co-youngor", "inv-kn-kewoprui"]},
    {"id": "f-kunneng-portfolio", "title": "全国新能源SPV+2026氢能新平台：光伏/风电项目公司网络", "text": "对外投资28条以各地项目公司为主：宁夏裕泰坤能/盐池盐坤/定边甬坤(各5000万)、株洲鑫坤80.01%、湘核智慧35%、江坤全资等；2026年新设辰坤清氢(90%)、氢坤绿能(45%)切入氢能赛道。", "sources": ["S-KUNNENG-KUAICHA"], "entity_ids": ["co-kn-h2", "co-kn-zhoukun", "co-kn-ningxia"]},
]

d = {
    "schema_version": 1,
    "meta": {"title": "坤能智慧 完整资本网络调查", "subtitle": "资本网络穿透调查（雅戈尔关联扩散圆心·非上市）", "root_id": "co-kunneng",
             "as_of": today, "summary": "宁波国资(开投能源33.62%)+雅戈尔(29.81%)双主，员工平台19.99%；全国新能源项目SPV网络+2026年氢能新布局。", "core_ids": ["co-kunneng", "inv-kn-energy", "co-youngor"], "language": "zh-CN", "navigation": []},
    "entities": E, "relationships": R, "sources": [SRC], "assets": [], "findings": findings,
    "sections": [], "questions": [], "archives": [], "timeline": [], "claims": [], "evidence_manifest": [], "metrics": [],
}
os.makedirs("companies/kunneng", exist_ok=True)
with open("companies/kunneng/dossier.json", "w", encoding="utf-8") as f:
    json.dump(d, f, ensure_ascii=False, indent=1)
print("wrote companies/kunneng/dossier.json: %d entities, %d rels" % (len(E), len(R)))