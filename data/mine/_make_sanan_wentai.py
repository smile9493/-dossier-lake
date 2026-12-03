# -*- coding: utf-8 -*-
"""Create Sanan Opto (600703) and Wingtech (600745) dossiers."""
import json, datetime, os
today = datetime.date.today().isoformat()

def make(code, title, root_id, src_id, src_title, ents, rels, findings, summary, core_ids):
    d = {
        "schema_version": 1,
        "meta": {"title": title, "subtitle": "资本网络穿透调查（扩散圆心）", "root_id": root_id,
                 "as_of": today, "summary": summary, "core_ids": core_ids, "language": "zh-CN", "navigation": []},
        "entities": ents, "relationships": rels, "sources": [{"id": src_id, "title": src_title,
                 "url": "open.kuaicha365.com", "kind": "registry", "observed_at": today}],
        "assets": [], "findings": findings, "sections": [], "questions": [], "archives": [],
        "timeline": [], "claims": [], "evidence_manifest": [], "metrics": [],
    }
    os.makedirs("companies/%s" % code, exist_ok=True)
    with open("companies/%s/dossier.json" % code, "w", encoding="utf-8") as f:
        json.dump(d, f, ensure_ascii=False, indent=1)
    print("wrote companies/%s: %d entities, %d rels" % (code, len(ents), len(rels)))

# ================= 三安光电 600703 =================
S = []
def sent(sid, n, sn, t, cl, imp, summ, src):
    S.append({"id": sid, "name": n, "short_name": sn, "type": t, "status": "current", "cluster": cl,
              "importance": imp, "summary": summ, "aliases": [], "sources": [src], "fields": [], "facts": []})
R_SANAN = []
def sr(sid, f, t, ty, p, lab, src):
    R_SANAN.append({"id": sid, "from": f, "to": t, "type": ty, "label": lab, "percent": p,
                    "date": today, "status": "current", "nature": "capital", "sources": [src]})
src = "S-SANAN-KUAICHA"
sent("co-sanan", "三安光电股份有限公司", "三安光电", "company", "root", 5, "LED/化合物半导体龙头上市公司(600703.SH)", src)
sent("co-xm-sanan", "厦门三安电子有限公司", "厦门三安电子", "investor", "sanan-sh", 4, "第一大股东22.84%(直持22.65%+经集团0.19%)", src)
sent("co-fj-sanan", "福建三安集团有限公司", "福建三安集团", "investor", "sanan-sh", 3, "家族集团15.59%(直持3.66%+经厦门三安电子11.93%)", src)
sent("person-lin", "林秀成", "林秀成", "person", "sanan-sh", 4, "创始人/实控人，经三安集团59.68%→厦门三安电子22.65%→三安光电", src)
sent("inv-cs-gaoxin", "长沙先导高芯投资合伙企业(有限合伙)", "先导高芯", "investor", "sanan-sh", 3, "长沙国资基金5.74%", src)
sent("inv-cs-gov", "长沙市人民政府国有资产监督管理委员会", "长沙国资委", "investor", "sanan-sh", 3, "穿透长沙国资5.72%(经建芯/长高基金等)", src)
sent("inv-cs-cd", "长沙城市发展集团有限公司", "长沙城发", "investor", "sanan-sh", 3, "穿透长沙国资5.31%(经先导投资控股)", src)
sent("inv-cq-gaoyong", "重庆高永企业管理合伙企业(有限合伙)", "重庆高永", "investor", "sanan-sh", 2, "产业资本5.28%(经厦门三安电子23.13%)", src)
sent("co-gree", "格力电器", "格力电器", "investor", "sanan-sh", 2, "战略入股2.07%", src)
sent("co-sanan-quanzhou", "泉州三安半导体科技有限公司", "泉州三安半导体", "company", "sanan-sub", 3, "100%/50亿，泉州集成电路制造基地", src)
sent("co-sanan-hunan", "湖南三安半导体有限责任公司", "湖南三安半导体", "company", "sanan-sub", 3, "100%/45亿，长沙碳化硅(SiC)基地", src)
sent("co-sanan-hubei", "湖北三安光电有限公司", "湖北三安光电", "company", "sanan-sub", 3, "100%/33亿，湖北Mini-LED基地", src)
sent("co-sanan-xiamen", "厦门市三安半导体科技有限公司", "厦门三安半导体", "company", "sanan-sub", 2, "100%/1亿，厦门半导体基地", src)
sent("co-sanan-bj", "北京三安光电有限公司", "北京三安光电", "company", "sanan-sub", 2, "100%/1000万，北京销售技术平台", src)
sent("co-sanan-yinze", "福建银泽新材料科技有限公司", "银泽新材料", "company", "sanan-sub", 2, "100%/5000万，贵金属新材料(2025-04)", src)
sent("co-sanan-sh", "上海三安亮锐企业管理有限公司", "三安亮锐", "company", "sanan-sub", 2, "100%/1亿，上海企管平台(2026-01)", src)
sent("co-sanan-anxin", "福建省安芯投资管理有限责任公司", "安芯投资", "institution", "sanan-invest", 2, "40%参股半导体投资管理", src)
sent("co-sanan-changjiang", "长江产业投资私募基金管理有限公司", "长江产业基金", "institution", "sanan-invest", 2, "7.57%参股湖北国资基金", src)

sr("r-s1", "person-lin", "co-fj-sanan", "ownership", 59.6775, "林秀成持三安集团59.68%", src)
sr("r-s2", "co-fj-sanan", "co-xm-sanan", "ownership", 52.6854, "三安集团持厦门三安电子52.69%", src)
sr("r-s3", "co-xm-sanan", "co-sanan", "ownership", 22.8422, "第一大股东", src)
sr("r-s4", "co-fj-sanan", "co-sanan", "ownership", 15.5932, "家族集团合计", src)
sr("r-s5", "person-lin", "co-sanan", "ownership", 9.3057, "实控人穿透", src)
sr("r-s6", "inv-cs-gaoxin", "co-sanan", "investment", 5.74, "长沙国资基金", src)
sr("r-s7", "inv-cs-gov", "co-sanan", "ownership", 5.7162, "长沙国资穿透", src)
sr("r-s8", "co-gree", "co-sanan", "investment", 2.07, "格力战略入股", src)
for i, (eid, pct) in enumerate([("co-sanan-quanzhou", 100.0), ("co-sanan-hunan", 100.0),
                                 ("co-sanan-hubei", 100.0), ("co-sanan-xiamen", 100.0),
                                 ("co-sanan-bj", 100.0), ("co-sanan-yinze", 100.0), ("co-sanan-sh", 100.0)]):
    sr("r-s-sub%d" % i, "co-sanan", eid, "ownership", pct, "全资制造基地", src)
sr("r-s-a1", "co-sanan", "co-sanan-anxin", "investment", 40.0, "参股安芯投资", src)
sr("r-s-a2", "co-sanan", "co-sanan-changjiang", "investment", 7.5658, "参股长江产业基金", src)
f_sanan = [
    {"id": "f-sanan-structure", "title": "林秀成家族控股+长沙国资基金群深度参与", "text": "林秀成经三安集团59.68%→厦门三安电子22.84%为第一大股东；长沙国资体系(先导高芯5.74%+建芯4.64%+长高3.85%+城发5.31%等)合计约15%深度绑定化合物半导体产业；格力电器2.07%战略入股。", "sources": [src], "entity_ids": ["person-lin", "co-xm-sanan", "inv-cs-gaoxin"]},
    {"id": "f-sanan-bases", "title": "四大半导体制造基地：泉州50亿/湖南45亿SiC/湖北33亿Mini-LED", "text": "对外投资33条以制造基地为主：泉州三安半导体(50亿IC)、湖南三安半导体(45亿碳化硅)、湖北三安(33亿Mini-LED)、厦门/北京基地+安芯投资40%+长江产业基金7.57%。", "sources": [src], "entity_ids": ["co-sanan-quanzhou", "co-sanan-hunan", "co-sanan-hubei"]},
]
make("600703", "三安光电 完整资本网络调查", "co-sanan", src, "快查 持股穿透+对外投资(2026-12-04)", S, R_SANAN, f_sanan,
     "林秀成家族(经三安集团59.68%→厦门三安电子22.84%)控股，长沙国资基金群约15%深度参与；四大半导体制造基地(泉州/湖南SiC/湖北Mini-LED)。",
     ["co-sanan", "co-xm-sanan", "person-lin"])

# ================= 闻泰科技 600745 =================
W = []
def went(sid, n, sn, t, cl, imp, summ, src):
    W.append({"id": sid, "name": n, "short_name": sn, "type": t, "status": "current", "cluster": cl,
              "importance": imp, "summary": summ, "aliases": [], "sources": [src], "fields": [], "facts": []})
R_WENTAI = []
def wr(sid, f, t, ty, p, lab, src):
    R_WENTAI.append({"id": sid, "from": f, "to": t, "type": ty, "label": lab, "percent": p,
                     "date": today, "status": "current", "nature": "capital", "sources": [src]})
src = "S-WENTAI-KUAICHA"
went("co-wentai", "闻泰科技股份有限公司", "闻泰科技", "company", "root", 5, "ODM龙头/安世半导体母公司(600745.SH)", src)
went("person-zhang", "张学政", "张学政", "person", "wentai-sh", 5, "创始人/实控人14.38%(直持2.84%+经闻天下科技集团99%→11.66%)", src)
went("co-wentianxia", "闻天下科技集团有限公司", "闻天下科技", "investor", "wentai-sh", 3, "张学政99%持有，拉萨注册港澳台投资企业持11.66%", src)
went("inv-km-gov", "昆明市人民政府国有资产监督管理委员会", "昆明国资委", "investor", "wentai-sh", 3, "穿透昆明国资3.87%(经昆明产投/滇域)", src)
went("inv-hf-gov", "合肥市人民政府国有资产监督管理委员会", "合肥国资委", "investor", "wentai-sh", 3, "穿透合肥国资3.60%(经合肥建投/芯屏基金)", src)
went("co-gree", "格力电器", "格力电器", "investor", "wentai-sh", 2, "战略入股1.47%", src)
went("co-wt-zhongwen", "合肥中闻金泰半导体投资有限公司", "中闻金泰半导体", "institution", "wentai-sub", 4, "54.51%控股，注册资本128.6亿半导体项目投资平台", src)
went("co-wt-delta", "珠海得尔塔科技有限公司", "得尔塔科技", "company", "wentai-sub", 3, "70%控股，30亿光学模组/摄像头", src)
went("co-wt-am", "上海中闻金泰资产管理有限公司", "中闻金泰资管", "institution", "wentai-sub", 2, "100%/5.08亿资产管理平台", src)
went("co-wt-wuxi", "闻泰科技(无锡)有限公司", "闻泰无锡", "company", "wentai-sub", 2, "100%/5亿，ODM制造基地", src)
went("co-wt-kunming", "昆明闻泰通讯有限公司", "昆明闻泰", "company", "wentai-sub", 2, "100%/1亿，昆明通讯基地(国资关联)", src)
went("co-wt-ai", "合肥闻泰人工智能研究院有限公司", "闻泰AI研究院", "company", "wentai-sub", 2, "100%/800万，AI研究院", src)
went("co-wt-energy", "闻泰(上海)能源科技有限责任公司", "闻泰能源", "company", "wentai-sub", 2, "2026-04新设5亿，能源/光伏/储能", src)
went("co-wt-semi", "闻世芯(上海)半导体有限责任公司", "闻世芯半导体", "company", "wentai-sub", 2, "2026-04新设5亿，半导体器件", src)

wr("r-w1", "person-zhang", "co-wentianxia", "ownership", 99.0, "张学政持闻天下科技99%", src)
wr("r-w2", "person-zhang", "co-wentai", "ownership", 14.3834, "实控人穿透", src)
wr("r-w3", "co-wentianxia", "co-wentai", "ownership", 11.66, "闻天下科技持11.66%", src)
wr("r-w4", "inv-km-gov", "co-wentai", "ownership", 3.8739, "昆明国资穿透", src)
wr("r-w5", "inv-hf-gov", "co-wentai", "ownership", 3.598, "合肥国资穿透", src)
wr("r-w6", "co-gree", "co-wentai", "investment", 1.47, "格力战略入股", src)
for i, (eid, pct) in enumerate([("co-wt-zhongwen", 54.5101), ("co-wt-delta", 70.0), ("co-wt-am", 100.0),
                                 ("co-wt-wuxi", 100.0), ("co-wt-kunming", 100.0), ("co-wt-ai", 100.0),
                                 ("co-wt-energy", 100.0), ("co-wt-semi", 100.0)]):
    wr("r-w-sub%d" % i, "co-wentai", eid, "ownership" if pct == 100.0 else "investment", pct, "持股%.2f%%" % pct, src)
f_wentai = [
    {"id": "f-wentai-structure", "title": "张学政14.38%控股(经闻天下科技集团99%)+昆明/合肥双城国资", "text": "张学政直持2.84%+经闻天下科技集团(99%)持11.66%合计14.38%实控；昆明国资基金4.25%+合肥国资基金3.60%双城国资参与；格力电器1.47%战略入股。", "sources": [src], "entity_ids": ["person-zhang", "co-wentianxia", "inv-km-gov"]},
    {"id": "f-wentai-semi", "title": "半导体平台128.6亿+光学模组30亿+2026能源/半导体新布局", "text": "合肥中闻金泰半导体投资(54.51%/128.6亿注册资本)为最大资本平台；珠海得尔塔70%(30亿光学)；无锡/昆明ODM基地；2026-04新设闻泰能源+闻世芯半导体切入新赛道。", "sources": [src], "entity_ids": ["co-wt-zhongwen", "co-wt-delta", "co-wt-energy"]},
]
make("600745", "闻泰科技 完整资本网络调查", "co-wentai", src, "快查 持股穿透+对外投资(2026-12-04)", W, R_WENTAI, f_wentai,
     "张学政14.38%控股(经闻天下科技集团)+昆明/合肥双城国资参与；半导体投资平台128.6亿+光学模组30亿+2026能源/半导体新布局。",
     ["co-wentai", "person-zhang", "co-wentianxia"])