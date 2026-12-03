# -*- coding: utf-8 -*-
import json, datetime, os
today = datetime.date.today().isoformat()
SRC_KUAICHA = {"id": "S-NEW-KUAICHA", "title": "快查企业数据引擎 持股穿透+对外投资(2026-12-03)", "url": "open.kuaicha365.com", "kind": "registry", "observed_at": today}

def make_dossier(dir_code, title, root_id, core_ids, entities, relationships, findings, summary):
    d = {
        "schema_version": 1,
        "meta": {
            "title": title, "subtitle": "资本网络穿透调查（独立圆心）", "root_id": root_id,
            "as_of": today, "summary": summary, "core_ids": core_ids, "language": "zh-CN",
            "navigation": []
        },
        "entities": entities, "relationships": relationships,
        "sources": [SRC_KUAICHA], "assets": [], "findings": findings,
        "sections": [], "questions": [], "archives": [], "timeline": [],
        "claims": [], "evidence_manifest": [], "metrics": [],
    }
    os.makedirs("companies/%s" % dir_code, exist_ok=True)
    with open("companies/%s/dossier.json" % dir_code, "w", encoding="utf-8") as f:
        json.dump(d, f, ensure_ascii=False, indent=1)
    print("wrote companies/%s/dossier.json: %d entities, %d rels" % (dir_code, len(entities), len(relationships)))

# ============ 贵州茅台 600519.SH ============
E = []
R = []
def ent(i, n, sn, t, cl, imp, summ, f=None):
    E.append({"id": i, "name": n, "short_name": sn, "type": t, "status": "current", "cluster": cl,
              "importance": imp, "summary": summ, "aliases": [], "sources": ["S-NEW-KUAICHA"], "fields": [], "facts": f or []})
def rel(i, f, t, ty, p, lab, nature="capital"):
    R.append({"id": i, "from": f, "to": t, "type": ty, "label": lab, "percent": p, "date": today,
              "status": "current", "nature": nature, "sources": ["S-NEW-KUAICHA"]})

ent("co-moutai", "贵州茅台酒股份有限公司", "贵州茅台", "company", "root", 5, "酱香白酒龙头上市公司", [{"text": "A股白酒第一股"}])
ent("inv-mtjt", "中国贵州茅台酒厂(集团)有限责任公司", "茅台集团", "investor", "moutai-sh", 4, "控股股东，贵州省国资90%持有", [{"text": "持股份 56.73%"}])
ent("gov-gz-sasac", "贵州省人民政府国有资产监督管理委员会", "贵州省国资委", "investor", "moutai-sh", 3, "实际控制人(经茅台集团90%)", [])
ent("inv-gzjkin", "贵州金融控股集团有限责任公司(贵州贵民投资集团有限责任公司)", "贵州金控/贵民", "investor", "moutai-sh", 3, "贵州省财政厅独资金控平台，合计权益10.51%", [])
ent("inv-gz-state-cap", "贵州省国有资本运营有限责任公司", "贵州国资运营", "investor", "moutai-sh", 2, "贵州金控100%持有，直接持茅台4.56%", [])
ent("inv-gz-mtjs", "贵州茅台酒厂(集团)技术开发有限公司", "茅台技开", "investor", "moutai-sh", 2, "茅台集团全资，持股份2.23%", [])
ent("inv-hkcc", "香港中央结算有限公司", "港股通", "institution", "moutai-sh", 2, "港股通持仓4.42%", [])
ent("co-mt-sales", "贵州茅台酒销售有限公司", "茅台销售", "company", "moutai-sub", 3, "95%持股的股份公司核心销售主体(注册资本1000万)", [])
ent("co-mt-import", "贵州茅台酒进出口有限责任公司", "茅台进出口", "company", "moutai-sub", 2, "70%持股进出口平台(1993年成立)", [])
ent("co-mt-finance", "贵州茅台集团财务有限公司", "茅台财务", "institution", "moutai-sub", 3, "51%持股集团财务公司(注册资本25亿)", [])
ent("co-mt-jiang", "贵州茅台酱香酒营销有限公司", "茅台酱香", "company", "moutai-sub", 2, "100%持股酱香系列酒营销主体", [])
ent("co-mt-laimao", "贵州赖茅酒业有限公司", "赖茅", "company", "moutai-sub", 2, "43%持股赖茅酒业", [])
ent("co-mt-bio", "贵州茅台生物科技研发有限责任公司", "茅台生物科技", "company", "moutai-new", 3, "2025-09新设，49%持股生物科技研发(注册资本10亿)", [])
ent("co-mt-aimoutai", "贵州爱茅台数字科技有限公司", "爱茅台数科", "company", "moutai-new", 3, "2026-01新设数字科技公司(100%持股,注册资本6亿)", [])
ent("inv-mt-jinshi", "茅台金石(贵州)产业发展基金合伙企业(有限合伙)", "茅台金石基金", "investor", "moutai-fund", 3, "41.55%门槛下茅台持90.74%的55.1亿产业基金", [])
ent("inv-mt-zhaohua", "茅台招华(贵州)产业发展基金合伙企业(有限合伙)", "茅台招华基金", "investor", "moutai-fund", 3, "55.1亿产业基金(招华/茅台私募管理)", [])
ent("co-mt-trade", "北京友谊使者商贸有限公司", "北京友谊使者", "company", "moutai-sub", 2, "70%持股北京商超特渠经销商", [])
ent("co-mt-custom", "国酒茅台定制营销(贵州)有限公司", "国酒定制", "company", "moutai-sub", 2, "70%持股定制酒营销", [])

rel("r-mt-1", "gov-gz-sasac", "inv-mtjt", "ownership", 90.0, "省国资90%持有茅台集团")
rel("r-mt-2", "inv-mtjt", "co-moutai", "ownership", 56.73, "茅台集团控股(54.5%直接+2.23%经技开)")
rel("r-mt-3", "gov-gz-sasac", "co-moutai", "ownership", 51.057, "省国资穿透合计51.057%(实控)")
rel("r-mt-4", "inv-gzjkin", "inv-gz-state-cap", "ownership", 100.0, "贵州金控100%持有国资运营")
rel("r-mt-5", "inv-gz-state-cap", "co-moutai", "investment", 4.56, "国资运营直接持4.56%")
rel("r-mt-6", "inv-mtjt", "inv-gz-mtjs", "ownership", 100.0, "集团全资技开公司")
rel("r-mt-7", "inv-gz-mtjs", "co-moutai", "investment", 2.23, "技开持2.23%")
rel("r-mt-8", "inv-hkcc", "co-moutai", "investment", 4.42, "港股通持4.42%")
rel("r-mt-9", "co-moutai", "co-mt-sales", "ownership", 95.0, "核心销售主体")
rel("r-mt-10", "co-moutai", "co-mt-import", "ownership", 70.0, "进出口平台")
rel("r-mt-11", "co-moutai", "co-mt-finance", "ownership", 51.0, "集团财务公司")
rel("r-mt-12", "co-moutai", "co-mt-jiang", "ownership", 100.0, "酱香系列酒营销")
rel("r-mt-13", "co-moutai", "co-mt-laimao", "investment", 43.0, "赖茅合资")
rel("r-mt-14", "co-moutai", "co-mt-bio", "investment", 49.0, "生物科技研发(2025-09)")
rel("r-mt-15", "co-moutai", "co-mt-aimoutai", "ownership", 100.0, "爱茅台数科(2026-01)")
rel("r-mt-16", "co-moutai", "inv-mt-jinshi", "investment", 90.7441, "茅台金石产业基金LP")
rel("r-mt-17", "co-moutai", "inv-mt-zhaohua", "investment", None, "茅台招华产业基金LP")
rel("r-mt-18", "co-moutai", "co-mt-trade", "ownership", 70.0, "北京特渠")
rel("r-mt-19", "co-moutai", "co-mt-custom", "ownership", 70.0, "定制酒")

f_mt = [
    {"finding_id": "f-mt-control", "title": "三重国资穿透：茅台集团56.73%→贵州金控/贵民10.51%→财政厅系", "text": "茅台集团54.5%直接持股，另经技开公司2.23%；贵州金控10%入局茅台集团并100%持有国资运营(直接持4.56%)，贵州省财政厅为终极实控(经金控100%→集团90%→股份56.73%，另直神通关4.56%)。港股通4.42%。", "sources": ["S-NEW-KUAICHA"], "entity_ids": ["co-moutai", "inv-mtjt", "inv-gzjkin", "inv-gz-state-cap"]},
    {"finding_id": "f-mt-new", "title": "2025-26年新布局：生物科技+数字科技+双产业基金", "text": "2025-09新设茅台生物科技研发(注册资本10亿,49%)，2026-01新设爱茅台数科(6亿,100%)，2023年与招商局/金石投资共建两只55.1亿产业基金(茅招、茅金)。", "sources": ["S-NEW-KUAICHA"], "entity_ids": ["co-mt-bio", "co-mt-aimoutai", "inv-mt-jinshi", "inv-mt-zhaohua"]},
]
make_dossier("600519", "贵州茅台 完整资本网络调查", "co-moutai", ["co-moutai","inv-mtjt","gov-gz-sasac"], E, R, f_mt, "贵州省国资体系控股的酱香白酒龙头，实控链：贵州省财政厅(金控100%→集团90%)+国资委90%，集团56.73%；对外投资以销售/财务/新产业为主，2025-26加速数科与生物科技布局。")

# ============ 宜宾五粮液 000858.SZ ============
E2 = []; R2 = []
ent2 = lambda i,n,sn,t,cl,imp,summ: E2.append({"id":i,"name":n,"short_name":sn,"type":t,"status":"current","cluster":cl,"importance":imp,"summary":summ,"aliases":[],"sources":["S-NEW-KUAICHA"],"fields":[],"facts":[]})
rel2 = lambda i,f,t,ty,p,lab: R2.append({"id":i,"from":f,"to":t,"type":ty,"label":lab,"percent":p,"date":today,"status":"current","nature":"capital","sources":["S-NEW-KUAICHA"]})

ent2("co-wly", "宜宾五粮液股份有限公司", "五粮液", "company", "root", 5, "浓香白酒龙头上市公司(000858.SZ)")
ent2("inv-ybfz", "宜宾发展控股集团有限公司", "宜宾发展控股", "investor", "wly-sh", 4, "控股股东，宜宾市国资90%+省财政10%，直接+经集团合计56.13%")
ent2("gov-yb-sasac", "宜宾市政府国有资产监督管理委员会", "宜宾市国资委", "investor", "wly-sh", 3, "实控人(经宜宾发展90%)")
ent2("inv-wlyjt", "四川省宜宾五粮液集团有限公司", "五粮液集团", "investor", "wly-sh", 3, "宜宾发展100%持有，直接持股份21.7%")
ent2("gov-sc-finance", "四川省财政厅", "四川省财政厅", "investor", "wly-sh", 2, "经宜宾发展10%权益间接持股5.613%")
ent2("inv-csf", "中国证券金融股份有限公司", "证金公司", "institution", "wly-sh", 2, "证金公司持股1.61%")
ent2("inv-hkccw", "香港中央结算有限公司", "港股通", "institution", "wly-sh", 2, "港股通持仓1.46%")
ent2("inv-ruizhong", "瑞众人寿保险有限责任公司", "瑞众人寿", "institution", "wly-sh", 2, "保险资金持股0.86%")
ent2("co-wly-sales", "四川五粮液浓香酒有限公司", "五粮液浓香", "company", "wly-sub", 2, "95%持股浓香酒销售平台")
ent2("co-wly-retail", "四川五粮液新零售管理有限公司", "五粮液新零售", "company", "wly-sub", 2, "90%持股新零售平台(注册资本1亿)")
ent2("co-wly-tech", "宜宾五粮液科技创新有限公司", "五粮液科创", "company", "wly-new", 2, "2025-07新设全资科技创新(注册资本1亿)")
ent2("co-wly-finance", "四川省宜宾五粮液集团财务有限公司", "五粮液财务", "institution", "wly-sub", 2, "40.56%持股集团财务公司")
ent2("co-wly-henan", "河南五谷春酒业股份有限公司", "河南五谷春", "company", "wly-out", 2, "51.03%控股河南酒企")
ent2("co-wly-handan", "邯郸永不分梨酒业股份有限公司", "邯郸永不分梨", "company", "wly-out", 2, "51%控股河北酒企")

rel2("r-wl-1", "gov-yb-sasac", "inv-ybfz", "ownership", 90.0, "宜宾市国资90%持宜宾发展")
rel2("r-wl-2", "inv-ybfz", "inv-wlyjt", "ownership", 100.0, "宜宾发展100%持五粮液集团")
rel2("r-wl-3", "inv-ybfz", "co-wly", "ownership", 56.13, "宜宾发展控股(34.43%直接+21.7%经集团)")
rel2("r-wl-4", "inv-wlyjt", "co-wly", "ownership", 21.7, "五粮液集团直接持21.7%")
rel2("r-wl-5", "gov-yb-sasac", "co-wly", "ownership", 50.517, "市国资穿透50.517%(实控)")
rel2("r-wl-6", "gov-sc-finance", "inv-ybfz", "ownership", 10.0, "省财政10%持宜宾发展")
rel2("r-wl-7", "gov-sc-finance", "co-wly", "investment", 5.613, "省财政间接5.613%")
rel2("r-wl-8", "inv-csf", "co-wly", "investment", 1.61, "证金持股")
rel2("r-wl-9", "inv-hkccw", "co-wly", "investment", 1.46, "港股通")
rel2("r-wl-10", "inv-ruizhong", "co-wly", "investment", 0.86, "瑞众人寿")
rel2("r-wl-11", "co-wly", "co-wly-sales", "ownership", 95.0, "浓香销售")
rel2("r-wl-12", "co-wly", "co-wly-retail", "ownership", 90.0, "新零售")
rel2("r-wl-13", "co-wly", "co-wly-tech", "ownership", 100.0, "科创平台(2025-07)")
rel2("r-wl-14", "co-wly", "co-wly-finance", "investment", 40.56, "集团财务公司")
rel2("r-wl-15", "co-wly", "co-wly-henan", "ownership", 51.0287, "控股河南五谷春")
rel2("r-wl-16", "co-wly", "co-wly-handan", "ownership", 51.0, "控股邯郸永不分梨")

f_wly = [
    {"finding_id": "f-wly-control", "title": "宜宾市国资控股链：宜宾发展56.13%(34.43%直接+集团21.7%)", "text": "宜宾发展控股集团由宜宾市国资90%+四川省财政10%持有；直接持股份34.43%，另经全资五粮液集团持21.7%，合计56.13%；市国资穿透口径50.517%实控。", "sources": ["S-NEW-KUAICHA"], "entity_ids": ["co-wly", "inv-ybfz", "inv-wlyjt"]},
    {"finding_id": "f-wly-out", "title": "异地扩产与区域并购：河南五谷春51%、邯郸永不分梨51%", "text": "对外投资30条中，除销售/科技/财务平台外，异地并购河南五谷春(51.03%)、邯郸永不分梨(51%)两家白酒企业，2025-07新设全资科技创新公司。", "sources": ["S-NEW-KUAICHA"], "entity_ids": ["co-wly-henan", "co-wly-handan", "co-wly-tech"]},
]
make_dossier("000858", "宜宾五粮液 完整资本网络调查", "co-wly", ["co-wly","inv-ybfz","gov-yb-sasac"], E2, R2, f_wly, "宜宾市国资体系(宜宾发展56.13%)控股的浓香白酒龙头，实控链：宜宾市国资委90%+省财政10%→宜宾发展→(直接34.43%+集团21.7%)；对外区域并购五谷春/永不分梨，2025加速科创平台建设。")