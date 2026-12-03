# -*- coding: utf-8 -*-
"""Create 4 dossiers: Hangzhou GSX, Changsha Xiandao, Chongqing Gaoyong, UnionPay MS."""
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

def ent(sid, n, sn, t, cl, imp, summ, src):
    return {"id": sid, "name": n, "short_name": sn, "type": t, "status": "current", "cluster": cl,
            "importance": imp, "summary": summ, "aliases": [], "sources": [src], "fields": [], "facts": []}
def rel(sid, f, t, ty, p, lab, src):
    return {"id": sid, "from": f, "to": t, "type": ty, "label": lab, "percent": p,
            "date": today, "status": "current", "nature": "capital", "sources": [src]}

# ================= 杭州工商信托 =================
src = "S-HZ-GSX-KUAICHA"
E = [
 ent("co-hz-gsxt", "杭州工商信托股份有限公司", "杭州工商信托", "company", "root", 5, "杭州国资信托平台，京海互联19.07%股东", src),
 ent("inv-hz-jrtz", "杭州市金融投资集团有限公司", "杭州金投", "investor", "hz-gsxt-sh", 4, "持57.99%", src),
 ent("gov-hz-finance", "杭州市财政局", "杭州财政局", "investor", "hz-gsxt-sh", 4, "穿透54.82%(经金投94.54%→57.99%)", src),
 ent("inv-green-fin", "绿地金融投资控股集团有限公司", "绿地金融", "investor", "hz-gsxt-sh", 3, "持19.9%", src),
 ent("co-green-hold", "绿地控股集团股份有限公司", "绿地控股", "investor", "hz-gsxt-sh", 3, "穿透17.37%(经绿地金创→绿地数字→绿地金融)", src),
 ent("gov-zj-sasac", "浙江省人民政府国有资产监督管理委员会", "浙江省国资委", "investor", "hz-gsxt-sh", 3, "穿透6.61%(经杭钢/物产中大/浙大控股等)", src),
 ent("co-baida", "百大集团股份有限公司", "百大集团", "investor", "hz-gsxt-sh", 2, "持6.26%", src),
 ent("co-jinghai", "京海互联网科技发展有限公司", "京海互联", "institution", "hz-gsxt-invest", 4, "工商信托持19.07%", src),
 ent("co-gree", "珠海格力电器股份有限公司", "格力电器", "institution", "hz-gsxt-invest", 3, "京海持格力7.83%", src),
]
R = [
 rel("r-h1", "inv-hz-jrtz", "co-hz-gsxt", "ownership", 57.992, "杭州金投持57.99%", src),
 rel("r-h2", "gov-hz-finance", "inv-hz-jrtz", "ownership", 94.5355, "杭州财政局持金投94.54%", src),
 rel("r-h3", "gov-hz-finance", "co-hz-gsxt", "ownership", 54.823, "杭州财政局穿透54.82%", src),
 rel("r-h4", "inv-green-fin", "co-hz-gsxt", "ownership", 19.9, "绿地金融持19.9%", src),
 rel("r-h5", "co-green-hold", "inv-green-fin", "ownership", 19.9, "绿地控股穿透绿地金融", src),
 rel("r-h6", "gov-zj-sasac", "co-hz-gsxt", "ownership", 6.6126, "浙江省国资委穿透6.61%", src),
 rel("r-h7", "co-baida", "co-hz-gsxt", "ownership", 6.2625, "百大集团持6.26%", src),
 rel("r-h8", "co-hz-gsxt", "co-jinghai", "ownership", 19.0687, "工商信托持京海19.07%", src),
 rel("r-h9", "co-jinghai", "co-gree", "ownership", 7.83, "京海持格力7.83%", src),
]
make("hz-gsxt", "杭州工商信托 完整资本网络调查", "co-hz-gsxt", src, "快查 持股穿透(2026-12-04)", E, R,
     [{"id": "f-hz-structure", "title": "杭州金投57.99%控股+绿地系19.9%+浙江省国资委穿透6.61%", "text": "杭州工商信托由杭州金投57.99%控股(杭州财政局穿透54.82%)；绿地金融持19.9%(经绿地控股穿透)；浙江省国资委穿透6.61%(经杭钢/物产中大/浙大控股多链)；百大集团持6.26%。工商信托持京海互联19.07%→格力7.83%。", "sources": [src], "entity_ids": ["inv-hz-jrtz", "inv-green-fin", "gov-zj-sasac"]}],
     "杭州金投57.99%控股的信托平台，绿地系19.9%参投，浙江省国资委穿透6.61%；持京海互联19.07%→格力7.83%。",
     ["co-hz-gsxt", "inv-hz-jrtz", "inv-green-fin"])

# ================= 长沙先导控股 =================
src = "S-CS-XIANDAO-KUAICHA"
E = [
 ent("co-cs-xiandao", "长沙先导投资控股集团有限公司", "长沙先导控股", "company", "root", 5, "长沙国资平台，持三安光电5.74%基金", src),
 ent("co-cs-cd", "长沙城市发展集团有限公司", "长沙城发", "investor", "cs-xd-sh", 4, "持90%", src),
 ent("gov-cs-sasac", "长沙市人民政府国有资产监督管理委员会", "长沙国资委", "investor", "cs-xd-sh", 4, "穿透89.40%(经城发72%+经国资产业14.92%+经轨道2.48%)", src),
 ent("co-cs-gzck", "长沙市国资产业控股集团有限公司", "长沙国资产业", "investor", "cs-xd-sh", 3, "持城发20%→先导18%", src),
 ent("co-hn-cx", "湖南财信金融控股集团有限公司", "湖南财信", "investor", "cs-xd-sh", 3, "直接持10%+穿透0.60%", src),
 ent("gov-hn-people", "湖南省人民政府", "湖南省政府", "investor", "cs-xd-sh", 3, "经财信100%→湖南国投→先导10%", src),
 ent("co-cs-rail", "长沙市轨道交通集团有限公司", "长沙轨道", "investor", "cs-xd-sh", 2, "经国资产业13.79%→城发90%→2.48%", src),
 ent("co-sanan", "三安光电股份有限公司", "三安光电", "institution", "cs-xd-invest", 4, "先导高芯基金持5.74%", src),
 ent("inv-cs-gaoxin", "长沙先导高芯投资合伙企业(有限合伙)", "先导高芯", "institution", "cs-xd-invest", 4, "城发系基金持三安5.74%", src),
]
R = [
 rel("r-x1", "co-cs-cd", "co-cs-xiandao", "ownership", 90.0, "城发持90%", src),
 rel("r-x2", "gov-cs-sasac", "co-cs-cd", "ownership", 99.336, "长沙国资委持城发99.34%", src),
 rel("r-x3", "gov-cs-sasac", "co-cs-xiandao", "ownership", 89.4024, "长沙国资委穿透89.40%", src),
 rel("r-x4", "co-cs-gzck", "co-cs-cd", "ownership", 20.0, "国资产业持城发20%", src),
 rel("r-x5", "co-cs-gzck", "co-cs-xiandao", "ownership", 18.0, "国资产业持先导18%", src),
 rel("r-x6", "co-hn-cx", "co-cs-xiandao", "ownership", 10.5976, "湖南财信持10.60%(直接10%+穿透0.60%)", src),
 rel("r-x7", "gov-hn-people", "co-hn-cx", "ownership", 100.0, "省政府100%持财信", src),
 rel("r-x8", "gov-hn-people", "co-cs-xiandao", "ownership", 10.5976, "省政府穿透10.60%", src),
 rel("r-x9", "co-sanan", "inv-cs-gaoxin", "investment", 5.74, "先导高芯持三安5.74%", src),
 rel("r-x10", "co-cs-xiandao", "co-sanan", "investment", 5.3065, "城发系持三安5.31%", src),
]
make("cs-xiandao", "长沙先导控股 完整资本网络调查", "co-cs-xiandao", src, "快查 持股穿透(2026-12-04)", E, R,
     [{"id": "f-x-structure", "title": "城发90%控股，长沙国资委穿透89.40%+湖南财信10.60%", "text": "长沙先导控股由城发90%控股，长沙国资委穿透89.40%(经城发72%+国资产业14.92%+轨道2.48%)；湖南财信直接持10%+湖南省政府穿透0.60%。城发系持三安光电5.31%(先导高芯基金5.74%另计)。", "sources": [src], "entity_ids": ["co-cs-cd", "gov-cs-sasac", "co-hn-cx"]}],
     "长沙城发90%控股，长沙国资委穿透89.40%；城发系持三安光电5.31%，是三安长沙国资基金群的出资平台。",
     ["co-cs-xiandao", "co-cs-cd", "co-sanan"])

# ================= 重庆高永 =================
src = "S-CQ-GAoyong-KUAICHA"
E = [
 ent("co-cq-gaoyong", "重庆高永企业管理合伙企业(有限合伙)", "重庆高永", "company", "root", 5, "三安光电5.28%股东，重庆国资高度集中", src),
 ent("co-cq-xxz", "重庆西永综合保税区管理委员会", "西永综保区管委会", "investor", "cq-gy-sh", 4, "穿透46.00%(经科学城产业27.37%+国贸17.86%+运营0.01%+0.76%)", src),
 ent("co-cq-kxc", "重庆科学城产业发展有限公司", "科学城产业", "investor", "cq-gy-sh", 3, "管委会100%持，直持高永27.37%+经国贸17.86%", src),
 ent("co-cq-mufund", "重庆产业投资母基金合伙企业(有限合伙)", "重庆产业母基金", "investor", "cq-gy-sh", 4, "持45.36%(渝富系68.75%持母基金)", src),
 ent("gov-cq-sasac", "重庆市国有资产监督管理委员会", "重庆市国资委", "investor", "cq-gy-sh", 4, "穿透43.25%(经渝富31.18%+高新开发3.51%+科学城运营8.55%)", src),
 ent("co-cq-yf", "重庆渝富控股集团有限公司", "渝富控股", "investor", "cq-gy-sh", 4, "持母基金68.75%→高永31.18%", src),
 ent("co-cq-kcgm", "重庆科学城国际贸易有限公司", "科学城国贸", "investor", "cq-gy-sh", 2, "管委会100%持，直持高永27.27%", src),
 ent("co-cq-gxkf", "重庆高新开发建设投资集团有限公司", "高新开发", "investor", "cq-gy-sh", 2, "穿透12.18%(经母基金3.54%+科学城运营8.64%)", src),
 ent("co-cq-lj", "重庆市两江新区国有资产监督管理委员会", "两江新区国资委", "investor", "cq-gy-sh", 2, "穿透7.09%(经两江产业10.94%→母基金4.96%+经两江开发4.69%→母基金2.13%)", src),
 ent("co-sanan", "三安光电股份有限公司", "三安光电", "institution", "cq-gy-invest", 4, "高永持5.28%", src),
]
R = [
 rel("r-y1", "co-cq-xxz", "co-cq-gaoyong", "ownership", 46.002, "西永管委会穿透46.00%", src),
 rel("r-y2", "co-cq-kxc", "co-cq-gaoyong", "ownership", 46.002, "科学城产业持46.00%", src),
 rel("r-y3", "co-cq-mufund", "co-cq-gaoyong", "ownership", 45.3604, "产业母基金持45.36%", src),
 rel("r-y4", "gov-cq-sasac", "co-cq-gaoyong", "ownership", 43.2457, "重庆市国资委穿透43.25%", src),
 rel("r-y5", "co-cq-yf", "co-cq-mufund", "ownership", 68.7491, "渝富持母基金68.75%", src),
 rel("r-y6", "co-cq-yf", "co-cq-gaoyong", "ownership", 31.1849, "渝富经母基金持高永31.18%", src),
 rel("r-y7", "co-cq-kcgm", "co-cq-gaoyong", "ownership", 27.2653, "科学城国贸持27.27%", src),
 rel("r-y8", "co-cq-gxkf", "co-cq-gaoyong", "ownership", 12.1813, "高新开发穿透12.18%", src),
 rel("r-y9", "co-cq-lj", "co-cq-gaoyong", "ownership", 7.0874, "两江新区穿透7.09%", src),
 rel("r-y10", "co-cq-gaoyong", "co-sanan", "ownership", 5.2836, "持三安5.28%", src),
]
make("cq-gaoyong", "重庆高永 完整资本网络调查", "co-cq-gaoyong", src, "快查 持股穿透(2026-12-04)", E, R,
     [{"id": "f-y-structure", "title": "重庆国资高度集中：西永管委会46%+渝富系母基金45.36%+市国资委穿透43.25%", "text": "重庆高永由西永综保区管委会穿透46%(经科学城产业27.37%+国贸17.86%)、重庆产业母基金45.36%(渝富68.75%持母基金)、重庆市国资委穿透43.25%(经渝富31.18%+高新开发3.51%+科学城运营8.55%)。持三安光电5.28%。", "sources": [src], "entity_ids": ["co-cq-xxz", "co-cq-mufund", "gov-cq-sasac"]}],
     "重庆国资高度集中：西永管委会46%+渝富系母基金45.36%+市国资委穿透43.25%；持三安光电5.28%。",
     ["co-cq-gaoyong", "co-cq-xxz", "co-cq-mufund"])

# ================= 银联商务 =================
src = "S-UPMS-KUAICHA"
E = [
 ent("co-upms", "银联商务支付股份有限公司", "银联商务", "company", "root", 5, "支付牌照平台(雅戈尔1.13%/宁波银行0.49%)", src),
 ent("co-unionpay", "中国银联股份有限公司", "中国银联", "investor", "upms-sh", 5, "持59.68%(直持4.14%+经联银创投55.54%)", src),
 ent("co-lian yin", "上海联银创业投资有限公司", "联银创投", "investor", "upms-sh", 4, "银联100%持，55.54%", src),
 ent("gov-mof", "中华人民共和国财政部", "财政部", "investor", "upms-sh", 4, "穿透10.33%(经六大行→银联→联银)", src),
 ent("co-guangji", "光际尚嘉咨询(北京)有限公司", "光际尚嘉", "investor", "upms-sh", 3, "光大系(经首誉光控→爱奇光控→光际尚嘉)9.34%", src),
 ent("inv-huijin", "中央汇金投资有限责任公司", "中央汇金", "investor", "upms-sh", 3, "穿透9.10%(经光大/恒丰/六大行→银联→联银)", src),
 ent("inv-cic", "中国投资有限责任公司", "中投公司", "investor", "upms-sh", 3, "经汇金100%穿透8.55%", src),
 ent("gov-state-council", "中华人民共和国国务院", "国务院", "investor", "upms-sh", 3, "经中投100%→汇金穿透8.44%", src),
 ent("inv-hkex", "香港交易及结算所有限公司", "港交所", "investor", "upms-sh", 2, "穿透7.68%(经港结算→六大行/平安/中远→银联→联银)", src),
 ent("co-qidu", "杭州七度投资合伙企业(有限合伙)", "杭州七度投资", "investor", "upms-sh", 3, "浙民投系(杭州浙民投管理)5.98%", src),
 ent("co-youngor", "雅戈尔时尚股份有限公司", "雅戈尔", "investor", "upms-sh", 2, "持1.13%", src),
 ent("co-nbcb", "宁波银行股份有限公司", "宁波银行", "investor", "upms-sh", 2, "持0.49%", src),
]
R = [
 rel("r-u1", "co-unionpay", "co-upms", "ownership", 59.6796, "中国银联持59.68%", src),
 rel("r-u2", "co-unionpay", "co-lian yin", "ownership", 100.0, "银联100%持联银创投", src),
 rel("r-u3", "co-lian yin", "co-upms", "ownership", 55.5362, "联银创投持55.54%", src),
 rel("r-u4", "gov-mof", "co-upms", "ownership", 10.3264, "财政部穿透10.33%", src),
 rel("r-u5", "co-guangji", "co-upms", "ownership", 9.3413, "光际尚嘉持9.34%", src),
 rel("r-u6", "inv-huijin", "co-upms", "ownership", 9.0951, "中央汇金穿透9.10%", src),
 rel("r-u7", "inv-cic", "co-upms", "ownership", 8.5522, "中投穿透8.55%", src),
 rel("r-u8", "gov-state-council", "co-upms", "ownership", 8.4398, "国务院穿透8.44%", src),
 rel("r-u9", "inv-hkex", "co-upms", "ownership", 7.6848, "港交所穿透7.68%", src),
 rel("r-u10", "co-qidu", "co-upms", "ownership", 5.9833, "杭州七度投资持5.98%", src),
 rel("r-u11", "co-youngor", "co-upms", "ownership", 1.1317, "雅戈尔持1.13%", src),
 rel("r-u12", "co-nbcb", "co-upms", "ownership", 0.4924, "宁波银行持0.49%", src),
]
make("unionpay-ms", "银联商务 完整资本网络调查", "co-upms", src, "快查 持股穿透(2026-12-04)", E, R,
     [{"id": "f-u-structure", "title": "中国银联59.68%控股+财政部10.33%+汇金9.10%+中投8.55%国家层级穿透", "text": "银联商务由中国银联59.68%(直持4.14%+经联银创投55.54%)控股；财政部穿透10.33%(经六大行→银联→联银)、中央汇金9.10%、中投8.55%、国务院8.44%——国家层级高度参与；光大系9.34%、浙民投系5.98%。雅戈尔持1.13%、宁波银行持0.49%。", "sources": [src], "entity_ids": ["co-unionpay", "gov-mof", "inv-huijin", "co-qidu"]}],
     "中国银联59.68%控股；财政部10.33%+汇金9.10%+中投8.55%+国务院8.44%国家层级穿透；光大系9.34%+浙民投系5.98%。",
     ["co-upms", "co-unionpay", "gov-mof"])