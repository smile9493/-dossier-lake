# -*- coding: utf-8 -*-
"""Create Gree (000651) dossier from penetrated data (round 1: holders + core invest)."""
import json, datetime, os
today = datetime.date.today().isoformat()
SRC = {"id": "S-GREE-KUAICHA", "title": "快查企业数据引擎 持股穿透+对外投资p1(2026-12-04)", "url": "open.kuaicha365.com", "kind": "registry", "observed_at": today}

E = []
R = []
def ent(i, n, sn, t, cl, imp, summ):
    E.append({"id": i, "name": n, "short_name": sn, "type": t, "status": "current", "cluster": cl,
              "importance": imp, "summary": summ, "aliases": [], "sources": ["S-GREE-KUAICHA"], "fields": [], "facts": []})
def rel(i, f, t, ty, p, lab, nature="capital"):
    R.append({"id": i, "from": f, "to": t, "type": ty, "label": lab, "percent": p, "date": today,
              "status": "current", "nature": nature, "sources": ["S-GREE-KUAICHA"]})

# ===== 圆心 =====
ent("co-gree", "珠海格力电器股份有限公司", "格力电器", "company", "root", 5, "空调/家电龙头上市公司(000651.SZ)，董明珠任董事长")
# ===== 股东链（高瓴系 + 国资 + 经销商）=====
ent("inv-mingjun", "珠海明骏投资合伙企业(有限合伙)", "珠海明骏", "investor", "gree-sh", 4, "第一大股东15.35%，高瓴系收购格力15%股权的承接平台(2019混改)")
ent("inv-botao", "珠海博韬至恒企业管理咨询中心(有限合伙)", "博韬至恒", "investor", "gree-sh", 3, "持珠海明骏77.07%，高瓴系上层")
ent("inv-tiansheng", "珠海高瓴天晟股权投资基金合伙企业(有限合伙)", "高瓴天晟", "investor", "gree-sh", 3, "持博韬至恒99.99%，高瓴系上层")
ent("inv-tianhe", "珠海高瓴天合股权投资管理中心(有限合伙)", "高瓴天合", "investor", "gree-sh", 3, "持高瓴天晟30.55%，高瓴系管理平台")
ent("inv-rsv", "RSV HK Holdings Limited", "RSV HK", "investor", "gree-sh", 2, "境外高瓴主体，持高瓴天晟69.44%")
ent("inv-jinghai", "京海互联网科技发展有限公司", "京海互联", "investor", "gree-sh", 3, "格力全国经销商联盟持股平台，持7.83%")
ent("inv-gree-group", "珠海格力集团有限公司", "格力集团", "investor", "gree-sh", 3, "珠海国资平台，持3.46%(混改后已让出第一大股东)")
ent("inv-zh-capex", "珠海市湾区资本投资运营有限公司", "湾区资本", "investor", "gree-sh", 2, "珠海市国资委100%持有，持格力集团91.38%")
ent("gov-zh-sasac", "珠海市人民政府国有资产监督管理委员会", "珠海市国资委", "investor", "gree-sh", 3, "终极实控人(经湾区资本91.38%→格力集团3.46%)")
# ===== 对外投资（p1 精选）=====
ent("co-gree-jigong", "珠海市格力技工学校有限公司", "格力技工学校", "company", "gree-sub", 2, "2026-08新设营利性民办技工院校，全资")
ent("co-gree-material", "珠海横琴格力材料供应有限公司", "横琴材料", "company", "gree-sub", 2, "全资金属/塑料材料供应平台")
ent("co-gree-sh-tech", "上海格力科技管理有限公司", "上海格力科技", "company", "gree-sub", 2, "60%持股科技管理/投资平台")
ent("co-gree-carbon", "格力临碳源(上海)技术有限公司", "格力临碳源", "company", "gree-sub", 2, "40%持股光伏/储能技术服务")
ent("co-gree-digit", "珠海格力数字科技有限公司", "格力数科", "company", "gree-sub", 2, "全资数字科技/直播销售平台")
ent("co-gree-prefab", "珠海格力预制菜装备科技发展有限公司", "格力预制菜装备", "company", "gree-sub", 2, "全资预制菜智能装备,含制冷/物流/包装")
ent("co-gree-electronics", "珠海格力电子元器件有限公司", "格力电子元器件", "company", "gree-sub", 2, "全资电子元器件制造")
ent("co-gree-mingruida", "珠海明睿达供应链科技有限公司", "明睿达供应链", "company", "gree-sub", 2, "70%持股供应链/物流科技")
ent("co-gree-changsha", "长沙晶弘电器有限公司", "长沙晶弘", "company", "gree-sub", 2, "全资冰箱/冷链制造基地")
ent("co-gree-lingyi", "格力电器(临沂)有限公司", "格力临沂", "company", "gree-sub", 3, "全资临沂基地,注册资本6亿,2021年新建")
ent("co-youngor", "雅戈尔时尚股份有限公司", "雅戈尔", "investor", "gree-invest", 2, "经宁波雅戈尔服饰持格力1.65%")

# ===== 关系 =====
rel("r-g-1", "gov-zh-sasac", "inv-zh-capex", "ownership", 100.0, "市国资委100%持湾区资本")
rel("r-g-2", "inv-zh-capex", "inv-gree-group", "ownership", 91.38, "湾区资本持格力集团91.38%")
rel("r-g-3", "inv-gree-group", "co-gree", "investment", 3.46, "格力集团持3.46%")
rel("r-g-4", "inv-mingjun", "co-gree", "ownership", 15.35, "第一大股东(非控股)")
rel("r-g-5", "inv-botao", "inv-mingjun", "ownership", 77.0736, "博韬至恒持明骏77.07%")
rel("r-g-6", "inv-tiansheng", "inv-botao", "ownership", 99.9943, "高瓴天晟持博韬至恒99.99%")
rel("r-g-7", "inv-tianhe", "inv-tiansheng", "ownership", 30.5547, "高瓴天合持天晟30.55%")
rel("r-g-8", "inv-rsv", "inv-tiansheng", "ownership", 69.4425, "RSV HK持天晟69.44%")
rel("r-g-9", "inv-jinghai", "co-gree", "ownership", 7.83, "经销商联盟持7.83%")
rel("r-g-10", "co-youngor", "co-gree", "investment", 1.65, "雅戈尔经服饰公司持1.65%")
for i, (eid, pct) in enumerate([
    ("co-gree-jigong", 100.0), ("co-gree-material", 100.0), ("co-gree-sh-tech", 60.0),
    ("co-gree-carbon", 40.0), ("co-gree-digit", 100.0), ("co-gree-prefab", 100.0),
    ("co-gree-electronics", 100.0), ("co-gree-mingruida", 70.0), ("co-gree-changsha", 100.0),
    ("co-gree-lingyi", 100.0)]):
    rel("r-g-sub%d" % i, "co-gree", eid, "ownership" if pct == 100.0 else "investment", pct, "持股%.1f%%" % pct)

findings = [
    {"id": "f-gree-mixed", "title": "2019混改后无控股股东：高瓴系≈19%、国资缩至3.46%", "text": "珠海明骏(高瓴系)15.35%为第一大股东，京海互联(经销商)7.83%，格力集团(国资)混改后仅3.46%；高瓴系经 RSV HK→高瓴天晟99.99%→博韬至恒77.07%→明骏15.35% 层层穿透。公司无控股股东，珠海市国资委为穿透实控。", "sources": ["S-GREE-KUAICHA"], "entity_ids": ["inv-mingjun", "inv-botao", "inv-tiansheng", "inv-gree-group"]},
    {"id": "f-gree-new", "title": "2021-26新产业布局：智能制造基地+预制菜+材料+数科", "text": "格力临沂基地6亿(2021)、长沙晶弘冰箱冷链(2021)、预制菜装备(2022-12)、电子元器件(2022)、明睿达供应链(2021)、格力数科(2022)、横琴材料(2024)、格力技工学校(2026-08)。对外投资合计101条。", "sources": ["S-GREE-KUAICHA"], "entity_ids": ["co-gree-lingyi", "co-gree-prefab", "co-gree-digit", "co-gree-jigong"]},
]

d = {
    "schema_version": 1,
    "meta": {"title": "珠海格力电器 完整资本网络调查", "subtitle": "资本网络穿透调查（雅戈尔关联扩散圆心）", "root_id": "co-gree",
             "as_of": today, "summary": "高瓴系第一大股东(明骏15.35%→博韬→天晟→RSV)、京海互联(经销商)7.83%、格力集团(国资)3.46%的股权结构；对外投资101条聚焦智能制造/新能源/供应链。", "core_ids": ["co-gree", "inv-mingjun", "inv-jinghai"], "language": "zh-CN", "navigation": []},
    "entities": E, "relationships": R, "sources": [SRC], "assets": [], "findings": findings,
    "sections": [], "questions": [], "archives": [], "timeline": [], "claims": [], "evidence_manifest": [], "metrics": [],
}
os.makedirs("companies/000651", exist_ok=True)
with open("companies/000651/dossier.json", "w", encoding="utf-8") as f:
    json.dump(d, f, ensure_ascii=False, indent=1)
print("wrote companies/000651/dossier.json: %d entities, %d rels" % (len(E), len(R)))