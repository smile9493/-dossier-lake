# -*- coding: utf-8 -*-
"""Create Zhengtai, Ningbo Kaitou, Youngor Group dossiers."""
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

# ================= 正泰集团 =================
Z = []
def zent(sid, n, sn, t, cl, imp, summ, src):
    Z.append({"id": sid, "name": n, "short_name": sn, "type": t, "status": "current", "cluster": cl,
              "importance": imp, "summary": summ, "aliases": [], "sources": [src], "fields": [], "facts": []})
ZR = []
def zrel(sid, f, t, ty, p, lab, src):
    ZR.append({"id": sid, "from": f, "to": t, "type": ty, "label": lab, "percent": p,
               "date": today, "status": "current", "nature": "capital", "sources": [src]})
src = "S-ZHENGTAI-KUAICHA"
zent("co-zhengtai", "正泰集团股份有限公司", "正泰集团", "company", "root", 5, "民营电气龙头(乐清)，浙商财险9.9%股东", src)
zent("person-nancunhui", "南存辉", "南存辉", "person", "zhengtai-sh", 5, "创始人/实控人43.25%(直持31.23%+辉泰系)", src)
zent("co-huitai-mgmt", "温州辉泰投资管理有限公司", "辉泰投资管理", "investor", "zhengtai-sh", 3, "南存辉99%持12.14%", src)
zent("co-huitai-fund", "温州辉泰投资合伙企业(有限合伙)", "辉泰投资合伙", "investor", "zhengtai-sh", 3, "南存辉99%持12.02%", src)
zent("person-zhuxm", "朱信敏", "朱信敏", "person", "zhengtai-sh", 3, "联合创始人9.13%", src)
zent("person-wubingchi", "吴炳池", "吴炳池", "person", "zhengtai-sh", 2, "高管6.09%", src)
zent("person-liliming", "林黎明", "林黎明", "person", "zhengtai-sh", 2, "高管6.09%", src)
zent("person-huanglizhong", "黄李忠", "黄李忠", "person", "zhengtai-sh", 2, "自然人3.04%", src)
zent("co-zt-shuzhi", "杭州正泰数智科技有限公司", "正泰数智(杭州)", "company", "zhengtai-sub", 2, "51%数智科技区域公司", src)
zent("co-zt-henan", "陕西正泰数智科技有限公司", "正泰数智(陕西)", "company", "zhengtai-sub", 2, "51%数智科技区域公司", src)
zent("co-zt-shandong", "山东正泰数智科技有限公司", "正泰数智(山东)", "company", "zhengtai-sub", 2, "51%数智科技区域公司", src)
zent("co-zt-taihe", "浙江泰合电力发展有限公司", "泰合电力", "company", "zhengtai-sub", 2, "100%/2亿电力", src)
zent("co-zt-taihang", "天津泰昊能源科技有限公司", "泰昊能源", "company", "zhengtai-sub", 2, "100%/1亿能源", src)
zent("co-zt-xitai", "杭州锡泰股权投资合伙企业(有限合伙)", "锡泰基金", "investor", "zhengtai-fund", 3, "100%/65亿股权基金", src)
zent("co-zt-wenhao", "杭州闻昊股权投资合伙企业(有限合伙)", "闻昊基金", "investor", "zhengtai-fund", 3, "99.95%/20.5亿股权基金", src)
zent("co-zt-zhenghao", "杭州正昊股权投资合伙企业(有限合伙)", "正昊基金", "investor", "zhengtai-fund", 3, "99.95%/20.5亿股权基金", src)
zent("co-zs-ins", "浙商财产保险股份有限公司", "浙商财险", "institution", "zhengtai-invest", 3, "参股9.9%(民企第二)", src)

zrel("r-z1", "person-nancunhui", "co-huitai-mgmt", "ownership", 99.0, "南存辉持辉泰管理99%", src)
zrel("r-z2", "person-nancunhui", "co-huitai-fund", "ownership", 99.0, "南存辉持辉泰合伙99%", src)
zrel("r-z3", "co-huitai-mgmt", "co-zhengtai", "ownership", 12.1394, "辉泰管理持12.14%", src)
zrel("r-z4", "co-huitai-fund", "co-zhengtai", "ownership", 12.018, "辉泰合伙持12.02%", src)
zrel("r-z5", "person-nancunhui", "co-zhengtai", "ownership", 43.2513, "实控人穿透", src)
zrel("r-z6", "person-zhuxm", "co-zhengtai", "ownership", 9.1328, "朱信敏", src)
zrel("r-z7", "person-wubingchi", "co-zhengtai", "ownership", 6.0885, "吴炳池", src)
zrel("r-z8", "person-liliming", "co-zhengtai", "ownership", 6.0885, "林黎明", src)
zrel("r-z9", "person-huanglizhong", "co-zhengtai", "ownership", 3.0443, "黄李忠", src)
for i, (eid, pct) in enumerate([("co-zt-shuzhi", 51.0), ("co-zt-henan", 51.0), ("co-zt-shandong", 51.0),
                                 ("co-zt-taihe", 100.0), ("co-zt-taihang", 100.0)]):
    zrel("r-z-s%d" % i, "co-zhengtai", eid, "ownership" if pct == 100.0 else "investment", pct, "持股%.1f%%" % pct, src)
zrel("r-z-f1", "co-zhengtai", "co-zt-xitai", "ownership", 100.0, "锡泰基金", src)
zrel("r-z-f2", "co-zhengtai", "co-zt-wenhao", "ownership", 99.9512, "闻昊基金", src)
zrel("r-z-f3", "co-zhengtai", "co-zt-zhenghao", "ownership", 99.9512, "正昊基金", src)
zrel("r-z-ins", "co-zhengtai", "co-zs-ins", "investment", 9.9, "参股浙商财险", src)
f_zt = [
    {"id": "f-zt-structure", "title": "南存辉家族43.25%控股+管理层自然人合计约30%", "text": "南存辉直持31.23%+经辉泰投资管理12.14%+经辉泰投资合伙12.02%合计43.25%；朱信敏9.13%、吴炳池/林黎明各6.09%、黄李忠3.04%等管理层自然人合计约30%；正泰为乐清民营电气龙头，参股浙商财险9.9%。", "sources": [src], "entity_ids": ["person-nancunhui", "person-zhuxm"]},
    {"id": "f-zt-funds", "title": "股权投资基金矩阵：锡泰65亿+闻昊/正昊各20.5亿", "text": "对外投资53条：数智科技区域公司(杭州/陕西/山东各51%)、泰合电力2亿、泰昊能源1亿；股权基金矩阵锡泰65亿+闻昊20.5亿+正昊20.5亿+浙民投乐泰25%。", "sources": [src], "entity_ids": ["co-zt-xitai", "co-zt-wenhao", "co-zt-zhenghao"]},
]
make("zhengtai", "正泰集团 完整资本网络调查", "co-zhengtai", src, "快查 持股穿透+对外投资(2026-12-04)", Z, ZR, f_zt,
     "南存辉家族43.25%控股+管理层自然人约30%；股权基金矩阵(锡泰65亿+闻昊/正昊各20.5亿)+数智科技区域公司+参股浙商财险。",
     ["co-zhengtai", "person-nancunhui", "co-huitai-mgmt"])

# ================= 宁波开投 =================
N = []
def nent(sid, n, sn, t, cl, imp, summ, src):
    N.append({"id": sid, "name": n, "short_name": sn, "type": t, "status": "current", "cluster": cl,
              "importance": imp, "summary": summ, "aliases": [], "sources": [src], "fields": [], "facts": []})
NR = []
def nrel(sid, f, t, ty, p, lab, src):
    NR.append({"id": sid, "from": f, "to": t, "type": ty, "label": lab, "percent": p,
               "date": today, "status": "current", "nature": "capital", "sources": [src]})
src = "S-NBKAITOU-KUAICHA"
nent("co-nbkaitou", "宁波开发投资集团有限公司", "宁波开投", "company", "root", 5, "宁波国资平台，宁波银行18.74%/坤能33.62%第一大股东", src)
nent("gov-zj-finance", "浙江省财政厅", "浙江省财政厅", "investor", "nbkaitou-sh", 4, "第一大股东59.41%(经财开→浙财社保)", src)
nent("inv-zjcaikai", "浙江省财开集团有限公司", "浙江财开", "investor", "nbkaitou-sh", 3, "省财政100%持有", src)
nent("inv-zjsshebao", "浙江省浙财社保股权管理有限公司", "浙财社保", "investor", "nbkaitou-sh", 3, "财开100%持59.41%(2025-10新设)", src)
nent("gov-nb-sasac", "宁波市人民政府国有资产监督管理委员会", "宁波市国资委", "investor", "nbkaitou-sh", 4, "第二大股东40.59%", src)
nent("co-nb-wuzi", "宁波物产集团有限公司", "宁波物产", "company", "nbkaitou-sub", 3, "100%/20亿贸易平台", src)
nent("co-nb-aerospace", "宁波商业航天开发有限公司", "宁波商业航天", "company", "nbkaitou-sub", 3, "50%/10亿商业航天(2026-01)", src)
nent("co-nb-kfms", "宁波凯峰物产有限公司", "凯峰物产", "company", "nbkaitou-sub", 2, "48%大宗商品贸易", src)
nent("co-nb-nanhuan", "宁波南寰绿能建设开发有限责任公司", "南寰绿能", "company", "nbkaitou-sub", 2, "25%绿色能源建设", src)
nent("co-nb-jintong", "宁波金通甬投投资有限公司", "金通甬投", "investor", "nbkaitou-sub", 2, "19.8%投资平台", src)
nent("co-nb-priv", "宁波开投私募基金管理有限公司", "开投私募", "institution", "nbkaitou-sub", 2, "100%/1亿私募基金管理", src)
nent("co-nb-kaifa", "宁波开海自有资金投资发展有限公司", "开海自有投资", "company", "nbkaitou-sub", 2, "60%自有资金投资", src)
nent("co-nb-ty", "宁波体育发展有限公司", "宁波体育", "company", "nbkaitou-sub", 2, "80%/8000万体育(2026-08)", src)
nent("co-nbcb", "宁波银行股份有限公司", "宁波银行", "institution", "nbkaitou-invest", 4, "持股18.74%第一大股东", src)
nent("co-kunneng", "坤能智慧能源服务集团股份有限公司", "坤能智慧", "institution", "nbkaitou-invest", 3, "经开投能源持33.62%第一大股东", src)

nrel("r-n1", "gov-zj-finance", "inv-zjcaikai", "ownership", 100.0, "省财政厅100%持财开", src)
nrel("r-n2", "inv-zjcaikai", "inv-zjsshebao", "ownership", 100.0, "财开100%持浙财社保", src)
nrel("r-n3", "inv-zjsshebao", "co-nbkaitou", "ownership", 59.4078, "浙财社保持59.41%", src)
nrel("r-n4", "gov-nb-sasac", "co-nbkaitou", "ownership", 40.5922, "宁波国资委持40.59%", src)
for i, (eid, pct) in enumerate([("co-nb-wuzi", 100.0), ("co-nb-aerospace", 50.0), ("co-nb-kfms", 48.0),
                                 ("co-nb-nanhuan", 25.0), ("co-nb-jintong", 19.8), ("co-nb-priv", 100.0),
                                 ("co-nb-kaifa", 60.0), ("co-nb-ty", 80.0)]):
    nrel("r-n-s%d" % i, "co-nbkaitou", eid, "ownership" if pct == 100.0 else "investment", pct, "持股%.1f%%" % pct, src)
nrel("r-n-nbcb", "co-nbkaitou", "co-nbcb", "ownership", 18.74, "持宁波银行第一大股东", src)
nrel("r-n-kn", "co-nbkaitou", "co-kunneng", "ownership", 33.6246, "经开投能源持坤能33.62%", src)
f_nb = [
    {"id": "f-nb-structure", "title": "浙江省财政厅59.41%+宁波国资委40.59%双国资结构", "text": "宁波开投由浙江省财政厅(经财开→浙财社保59.41%)与宁波市国资委40.59%共同持有，是浙江省财政资本下渗宁波地方国资的枢纽平台。", "sources": [src], "entity_ids": ["gov-zj-finance", "gov-nb-sasac"]},
    {"id": "f-nb-portfolio", "title": "宁波银行18.74%+坤能33.62%+商业航天10亿+物产20亿", "text": "对外投资71条：持宁波银行18.74%(第一大股东)、经开投能源持坤能33.62%；自建宁波物产(20亿)/商业航天(10亿,2026-01)/凯峰物产48%/开投私募等。", "sources": [src], "entity_ids": ["co-nbcb", "co-nb-aerospace", "co-nb-wuzi"]},
]
make("nbkaitou", "宁波开投 完整资本网络调查", "co-nbkaitou", src, "快查 持股穿透+对外投资(2026-12-04)", N, NR, f_nb,
     "浙江省财政厅59.41%+宁波国资委40.59%双国资平台；持宁波银行18.74%第一大股东、坤能33.62%，自建物产/商业航天/私募基金矩阵。",
     ["co-nbkaitou", "gov-zj-finance", "gov-nb-sasac"])

# ================= 雅戈尔集团本级 =================
Y = []
def yent(sid, n, sn, t, cl, imp, summ, src):
    Y.append({"id": sid, "name": n, "short_name": sn, "type": t, "status": "current", "cluster": cl,
              "importance": imp, "summary": summ, "aliases": [], "sources": [src], "fields": [], "facts": []})
YR = []
def yrel(sid, f, t, ty, p, lab, src):
    YR.append({"id": sid, "from": f, "to": t, "type": ty, "label": lab, "percent": p,
               "date": today, "status": "current", "nature": "capital", "sources": [src]})
src = "S-YOUNGOR-GROUP-KUAICHA"
yent("co-youngor-group", "雅戈尔集团有限公司", "雅戈尔集团", "company", "root", 5, "雅戈尔系顶层控股平台，李如成51%+李寒穷49%", src)
yent("person-li-rucheng", "李如成", "李如成", "person", "yg-sh", 5, "创始人/实控人51%", src)
yent("person-li-hanqiong", "李寒窮", "李寒窮", "person", "yg-sh", 5, "女儿/总裁49%", src)
yent("co-holding", "宁波雅戈尔控股有限公司", "雅戈尔控股", "investor", "yg-sh", 4, "100%持有，经控股持雅戈尔时尚40.59%", src)
yent("co-youngor", "雅戈尔时尚股份有限公司", "雅戈尔时尚", "institution", "yg-sh", 5, "上市公司600177.SH，集团直持0.86%", src)
yent("co-cnnc-xs", "中核(象山)核能有限公司", "中核象山核能", "company", "yg-invest", 4, "8.57%核电跨界(金七门项目第三大股东)", src)
yent("co-hongyi", "宁波弘颐商业管理有限公司", "弘颐商业", "company", "yg-invest", 3, "50%商业地产平台(1亿)", src)
yent("co-sh-tech", "上海雅戈尔科技有限公司", "上海雅戈尔科技", "company", "yg-invest", 2, "100%科技/投资平台(1亿)", src)
yent("co-sanya", "三亚雅戈尔贸易有限公司", "三亚雅戈尔贸易", "company", "yg-invest", 2, "100%贸易平台", src)
yent("co-yueyin", "宁波悦鄞产业投资有限公司", "悦鄞产投", "company", "yg-invest", 2, "13.33%产业投资", src)
yent("inv-yahong", "上海雅弘股权投资基金中心(有限合伙)", "雅弘基金", "investor", "yg-fund", 3, "73.5%PE基金(雅弘投资GP)", src)
yent("co-fusheng", "宁波富盛投资有限公司", "富盛投资", "investor", "yg-invest", 2, "100%投资平台(3亿)", src)
yent("co-yintai", "银泰商业(集团)有限公司", "银泰商业", "company", "yg-acq", 4, "2024-12雅戈尔系74亿收购100%股权(私有化)", src)

yrel("r-y1", "person-li-rucheng", "co-youngor-group", "ownership", 51.0, "李如成51%", src)
yrel("r-y2", "person-li-hanqiong", "co-youngor-group", "ownership", 49.0, "李寒窮49%", src)
yrel("r-y3", "co-youngor-group", "co-holding", "ownership", 100.0, "集团100%持控股公司", src)
yrel("r-y4", "co-holding", "co-youngor", "ownership", 40.5922, "控股持上市公司40.59%", src)
yrel("r-y5", "co-youngor-group", "co-youngor", "investment", 0.86, "集团直持0.86%", src)
yrel("r-y6", "co-youngor-group", "co-cnnc-xs", "investment", 8.5686, "核电跨界", src)
yrel("r-y7", "co-youngor-group", "co-hongyi", "investment", 50.0, "弘颐商业", src)
yrel("r-y8", "co-youngor-group", "co-sh-tech", "ownership", 100.0, "上海科技", src)
yrel("r-y9", "co-youngor-group", "co-sanya", "ownership", 100.0, "三亚贸易", src)
yrel("r-y10", "co-youngor-group", "co-yueyin", "investment", 13.3333, "悦鄞产投", src)
yrel("r-y11", "co-youngor-group", "inv-yahong", "ownership", 73.5, "雅弘基金", src)
yrel("r-y12", "co-youngor-group", "co-fusheng", "ownership", 100.0, "富盛投资", src)
f_yg = [
    {"id": "f-yg-structure", "title": "李如成51%+李寒窮49%家族控股，集团本级直持上市公司0.86%", "text": "雅戈尔集团本级股权100%家族持有；经宁波雅戈尔控股持上市公司40.59%+集团本级直持0.86%，构成「家族→集团→控股→上市公司」四级控制链。", "sources": [src], "entity_ids": ["co-youngor-group", "person-li-rucheng", "co-holding"]},
    {"id": "f-yg-new", "title": "集团本级新布局：核电跨界8.57%+弘颐商业50%+雅弘基金73.5%", "text": "集团本级对外投资11条：中核(象山)核能8.57%(2026-01跨界核电)、弘颐商业50%(1亿)、上海雅戈尔科技100%、三亚贸易100%、悦鄞产投13.33%、雅弘基金73.5%、富盛投资100%(3亿)。", "sources": [src], "entity_ids": ["co-cnnc-xs", "co-hongyi", "inv-yahong"]},
    {"id": "f-yg-yintai", "title": "银泰商业私有化：雅戈尔系74亿收购100%股权", "text": "2024-12-17阿里港交所公告，雅戈尔集团+银泰管理层财团受让银泰商业100%股权(约74亿元)，私有化后无公开股权结构。上市公司雅戈尔时尚未涉入。", "sources": [src], "entity_ids": ["co-yintai"]},
]
make("youngor-group", "雅戈尔集团本级 完整资本网络调查", "co-youngor-group", src, "快查 持股穿透+对外投资(2026-12-04)", Y, YR, f_yg,
     "李如成51%+李寒窮49%家族控股的雅戈尔系顶层；四级控制链(家族→集团→控股→上市公司)；核电跨界8.57%+银泰私有化74亿。",
     ["co-youngor-group", "person-li-rucheng", "co-holding"])