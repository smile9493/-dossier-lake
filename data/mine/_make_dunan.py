# -*- coding: utf-8 -*-
"""Create Dunan Environment (002011) dossier from penetrated data."""
import json, datetime, os
today = datetime.date.today().isoformat()
SRC = {"id": "S-DUNAN-KUAICHA", "title": "快查企业数据引擎 持股穿透+对外投资(2026-12-04)", "url": "open.kuaicha365.com", "kind": "registry", "observed_at": today}

E = []
R = []
def ent(i, n, sn, t, cl, imp, summ):
    E.append({"id": i, "name": n, "short_name": sn, "type": t, "status": "current", "cluster": cl,
              "importance": imp, "summary": summ, "aliases": [], "sources": ["S-DUNAN-KUAICHA"], "fields": [], "facts": []})
def rel(i, f, t, ty, p, lab, nature="capital"):
    R.append({"id": i, "from": f, "to": t, "type": ty, "label": lab, "percent": p, "date": today,
              "status": "current", "nature": nature, "sources": ["S-DUNAN-KUAICHA"]})

ent("co-dunan", "浙江盾安人工环境股份有限公司", "盾安环境", "company", "root", 5, "制冷元器件/汽车热管理上市公司(002011.SZ)，2022格力入主")
ent("co-gree", "珠海格力电器股份有限公司", "格力电器", "investor", "dunan-sh", 5, "第一大股东38.14%，2022年完成控制权收购")
ent("co-zijin-invest", "紫金矿业投资(上海)有限公司", "紫金投资(上海)", "investor", "dunan-sh", 3, "紫金系战略股东6.33%，2022年同步入局")
ent("co-zijin", "紫金矿业集团股份有限公司", "紫金矿业", "investor", "dunan-sh", 3, "经紫金投资(上海)100%间接持6.33%")
ent("inv-mingjun", "珠海明骏投资合伙企业(有限合伙)", "珠海明骏", "investor", "dunan-sh", 2, "高瓴系经格力穿透5.85%")
ent("inv-jinghai", "京海互联网科技发展有限公司", "京海互联", "investor", "dunan-sh", 2, "格力经销商联盟经格力穿透2.99%")
ent("inv-hkscc-dn", "香港中央结算有限公司", "港股通", "institution", "dunan-sh", 2, "港股通合计3.98%(直持2.33%+经格力1.24%+经紫金0.40%)")
ent("co-da-create", "上海大创汽车技术有限公司", "上海大创", "company", "dunan-sub", 3, "65.95%控股，新能源汽车热管理部件")
ent("co-auto-tm", "盾安汽车热管理科技有限公司", "盾安汽车热管理", "company", "dunan-sub", 3, "全资3亿，汽车热系统/压缩机/膨胀阀")
ent("co-sensor", "盾安传感科技有限公司", "盾安传感", "company", "dunan-sub", 3, "53.82%控股，传感器/芯片/半导体模块")
ent("co-dunan-tech", "盾安环境技术有限公司", "盾安技术", "company", "dunan-sub", 2, "全资1亿，研发/系统集成/光伏")
ent("co-wuhu", "盾安(芜湖)中元自控有限公司", "芜湖中元自控", "company", "dunan-sub", 2, "全资1亿，制冷自控元件制造基地")
ent("co-nanchang", "南昌中昊机械有限公司", "南昌中昊", "company", "dunan-sub", 2, "全资3000万，制冷用压缩机/配件")
ent("co-jieneng", "浙江盾安节能科技有限公司", "盾安节能", "company", "dunan-sub", 2, "全资1亿，节能技术/合同能源管理")
ent("co-coldchain", "浙江盾安冷链系统有限公司", "盾安冷链", "company", "dunan-sub", 2, "70%控股冷链设备")
ent("co-ligao", "珠海励高精工制造有限公司", "励高精工", "company", "dunan-sub", 2, "全资3000万，制冷设备/汽车零部件制造")

rel("r-d-1", "co-gree", "co-dunan", "ownership", 38.14, "第一大股东/控股")
rel("r-d-2", "co-zijin", "co-zijin-invest", "ownership", 100.0, "紫金矿业100%持上海投资平台")
rel("r-d-3", "co-zijin-invest", "co-dunan", "ownership", 6.33, "紫金系战略持股")
rel("r-d-4", "inv-mingjun", "co-gree", "ownership", 15.35, "高瓴系第一大股东(格力)")
rel("r-d-5", "inv-jinghai", "co-gree", "ownership", 7.83, "经销商联盟(格力)")
rel("r-d-6", "inv-hkscc-dn", "co-dunan", "investment", 3.9835, "港股通持仓")
for i, (eid, pct) in enumerate([
    ("co-da-create", 65.9477), ("co-auto-tm", 100.0), ("co-sensor", 53.82), ("co-dunan-tech", 100.0),
    ("co-wuhu", 100.0), ("co-nanchang", 100.0), ("co-jieneng", 100.0), ("co-coldchain", 70.0),
    ("co-ligao", 100.0)]):
    rel("r-d-s%d" % i, "co-dunan", eid, "ownership" if pct == 100.0 else "investment", pct, "持股%.2f%%" % pct)

findings = [
    {"id": "f-dunan-structure", "title": "格力38.14%控股+紫金6.33%战略——双重产业资本交叉", "text": "2022年格力通过受让盾安集团股份取得38.14%控制权，紫金矿业经上海平台同步入股6.33%；盾安成为格力零部件供应链核心+紫金新能源产业关联的双重枢纽。高瓴系(经格力5.85%)、京海互联(经格力2.99%)均通达。", "sources": ["S-DUNAN-KUAICHA"], "entity_ids": ["co-gree", "co-zijin-invest", "co-dunan"]},
    {"id": "f-dunan-business", "title": "制冷元器件+汽车热管理双主业：上海大创65.95%/盾安汽车热管理3亿基地", "text": "主业转型后聚焦：盾安汽车热管理(3亿全资)覆盖压缩机/膨胀阀/电子水泵，上海大创(65.95%)加持新能源汽车热管理人；传感(53.82%)、芜湖中元/南昌中昊(制冷自控件/压缩机)、冷链70%、节能全资。合计26条对外投资。", "sources": ["S-DUNAN-KUAICHA"], "entity_ids": ["co-auto-tm", "co-da-create", "co-sensor"]},
]

d = {
    "schema_version": 1,
    "meta": {"title": "盾安环境 完整资本网络调查", "subtitle": "资本网络穿透调查（格力关联扩散圆心）", "root_id": "co-dunan",
             "as_of": today, "summary": "格力38.14%控股、紫金6.33%战略的交叉持股枢纽；制冷元器件+新能源汽车热管理双主业，供应链网络覆盖大创/传感/芜湖中元/南昌中昊。", "core_ids": ["co-dunan", "co-gree", "co-zijin-invest"], "language": "zh-CN", "navigation": []},
    "entities": E, "relationships": R, "sources": [SRC], "assets": [], "findings": findings,
    "sections": [], "questions": [], "archives": [], "timeline": [], "claims": [], "evidence_manifest": [], "metrics": [],
}
os.makedirs("companies/002011", exist_ok=True)
with open("companies/002011/dossier.json", "w", encoding="utf-8") as f:
    json.dump(d, f, ensure_ascii=False, indent=1)
print("wrote companies/002011/dossier.json: %d entities, %d rels" % (len(E), len(R)))