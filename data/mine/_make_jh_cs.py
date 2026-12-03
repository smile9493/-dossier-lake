# -*- coding: utf-8 -*-
"""Create Jinghai and Changsha CD dossiers."""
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

# ================= 京海互联 =================
J = []
def jent(sid, n, sn, t, cl, imp, summ, src):
    J.append({"id": sid, "name": n, "short_name": sn, "type": t, "status": "current", "cluster": cl,
              "importance": imp, "summary": summ, "aliases": [], "sources": [src], "fields": [], "facts": []})
JR = []
def jrel(sid, f, t, ty, p, lab, src):
    JR.append({"id": sid, "from": f, "to": t, "type": ty, "label": lab, "percent": p,
               "date": today, "status": "current", "nature": "capital", "sources": [src]})
src = "S-JINGHAI-KUAICHA"
jent("co-jinghai", "京海互联网科技发展有限公司", "京海互联", "company", "root", 5, "格力全国经销商联盟持股平台(持格力7.83%)", src)
jent("co-cq-jingxin", "重庆精信格力中央空调工程有限公司", "重庆精信", "investor", "jinghai-sh", 3, "格力重庆经销商，持22.29%", src)
jent("co-henan-gree", "河南格力安装工程有限公司", "河南格力安装", "investor", "jinghai-sh", 3, "格力河南经销商，持19.94%", src)
jent("co-hz-gsxt", "杭州工商信托股份有限公司", "杭州工商信托", "investor", "jinghai-sh", 3, "杭州国资通道，持19.07%", src)
jent("co-zj-tongcheng", "浙江通诚格力电器有限公司", "浙江通诚", "investor", "jinghai-sh", 3, "格力浙江经销商，持12.12%", src)
jent("co-hainan-red", "海南红四月创业投资有限公司", "海南红四月", "investor", "jinghai-sh", 3, "海南创投，持11.73%", src)
jent("inv-hz-jrtz", "杭州市金融投资集团有限公司", "杭州金融投资", "investor", "jinghai-sh", 3, "杭州国资，持工商信托57.99%", src)
jent("gov-hz-finance", "杭州市财政局", "杭州市财政局", "investor", "jinghai-sh", 3, "持杭州金融投资94.54%", src)
jent("co-gree", "珠海格力电器股份有限公司", "格力电器", "institution", "jinghai-invest", 5, "京海持格力7.83%", src)
jent("person-zhouzhenhua", "周真华", "周真华", "person", "jinghai-sh", 2, "持重庆精信65%", src)
jent("person-guoshuzhan", "郭书战", "郭书战", "person", "jinghai-sh", 2, "持河南格力安装60%", src)
jent("person-duanxiufeng", "段秀峰", "段秀峰", "person", "jinghai-sh", 2, "持海南红四月90%+海南乔源5%", src)

jrel("r-j1", "co-cq-jingxin", "co-jinghai", "ownership", 22.2854, "重庆精信持22.29%", src)
jrel("r-j2", "co-henan-gree", "co-jinghai", "ownership", 19.9396, "河南格力安装持19.94%", src)
jrel("r-j3", "co-hz-gsxt", "co-jinghai", "ownership", 19.0687, "杭州工商信托持19.07%", src)
jrel("r-j4", "co-zj-tongcheng", "co-jinghai", "ownership", 12.1202, "浙江通诚持12.12%", src)
jrel("r-j5", "co-hainan-red", "co-jinghai", "ownership", 11.7292, "海南红四月持11.73%", src)
jrel("r-j6", "inv-hz-jrtz", "co-hz-gsxt", "ownership", 57.992, "杭州金融投资持工商信托57.99%", src)
jrel("r-j7", "gov-hz-finance", "inv-hz-jrtz", "ownership", 94.5355, "杭州财政局持金融投资94.54%", src)
jrel("r-j8", "gov-hz-finance", "co-jinghai", "ownership", 10.454, "杭州国资穿透京海10.45%", src)
jrel("r-j9", "person-zhouzhenhua", "co-cq-jingxin", "ownership", 65.0, "周真华持重庆精信65%", src)
jrel("r-j10", "person-guoshuzhan", "co-henan-gree", "ownership", 60.0, "郭书战持河南格力安装60%", src)
jrel("r-j11", "person-duanxiufeng", "co-hainan-red", "ownership", 90.0001, "段秀峰持海南红四月90%", src)
jrel("r-j12", "co-jinghai", "co-gree", "ownership", 7.83, "京海持格力7.83%", src)
f_jh = [
    {"id": "f-jh-structure", "title": "格力经销商联盟+杭州国资双通道：持格力7.83%", "text": "京海互联股东为格力系区域经销商(重庆精信22.29%/河南格力安装19.94%/浙江通诚12.12%/海南红四月11.73%)+杭州国资通道(杭州工商信托19.07%→杭州金融投资57.99%→杭州财政局94.54%，穿透10.45%)；京海持格力电器7.83%。", "sources": [src], "entity_ids": ["co-cq-jingxin", "co-hz-gsxt", "gov-hz-finance"]},
]
make("jinghai", "京海互联 完整资本网络调查", "co-jinghai", src, "快查 持股穿透(2026-12-04)", J, JR, f_jh,
     "格力全国经销商联盟平台，持格力7.83%；股东为格力系区域经销商+杭州国资通道(工商信托穿透10.45%)。",
     ["co-jinghai", "co-cq-jingxin", "co-hz-gsxt"])

# ================= 长沙城发 =================
C = []
def cent(sid, n, sn, t, cl, imp, summ, src):
    C.append({"id": sid, "name": n, "short_name": sn, "type": t, "status": "current", "cluster": cl,
              "importance": imp, "summary": summ, "aliases": [], "sources": [src], "fields": [], "facts": []})
CR = []
def crel(sid, f, t, ty, p, lab, src):
    CR.append({"id": sid, "from": f, "to": t, "type": ty, "label": lab, "percent": p,
               "date": today, "status": "current", "nature": "capital", "sources": [src]})
src = "S-CSCD-KUAICHA"
cent("co-cs-cd", "长沙城市发展集团有限公司", "长沙城发", "company", "root", 5, "长沙国资平台(三安光电穿透5.31%)", src)
cent("gov-cs-sasac", "长沙市人民政府国有资产监督管理委员会", "长沙国资委", "investor", "cs-cd-sh", 4, "实控人99.34%(经国资产业控股16.58%+直持80%+经轨道2.76%)", src)
cent("co-cs-gzck", "长沙市国资产业控股集团有限公司", "长沙国资产业", "investor", "cs-cd-sh", 3, "持城发20%", src)
cent("co-cs-rail", "长沙市轨道交通集团有限公司", "长沙轨道", "investor", "cs-cd-sh", 2, "经国资产业控股13.79%持城发2.76%", src)
cent("co-hn-cx", "湖南财信金融控股集团有限公司", "湖南财信", "investor", "cs-cd-sh", 2, "省财政通道(经国有投资经营3.32%持国资产业)", src)
cent("co-hn-govt", "湖南省国有投资经营有限公司", "湖南国有投资", "investor", "cs-cd-sh", 2, "持国资产业控股3.32%", src)
cent("gov-hn-people", "湖南省人民政府", "湖南省人民政府", "investor", "cs-cd-sh", 2, "穿透省财政(经财信100%→国有投资)", src)
cent("co-sanan", "三安光电股份有限公司", "三安光电", "institution", "cs-cd-invest", 3, "城发系持三安5.31%", src)
cent("inv-cs-gaoxin", "长沙先导高芯投资合伙企业(有限合伙)", "先导高芯", "institution", "cs-cd-invest", 3, "城发系基金持三安5.74%", src)

crel("r-c1", "gov-cs-sasac", "co-cs-cd", "ownership", 99.336, "长沙国资委控股", src)
crel("r-c2", "gov-cs-sasac", "co-cs-gzck", "ownership", 82.89, "国资委持国资产业控股82.89%", src)
crel("r-c3", "co-cs-gzck", "co-cs-cd", "ownership", 20.0, "国资产业持城发20%", src)
crel("r-c4", "gov-cs-sasac", "co-cs-cd", "ownership", 80.0, "国资委直持城发80%", src)
crel("r-c5", "gov-cs-sasac", "co-cs-rail", "ownership", 100.0, "国资委100%持轨道", src)
crel("r-c6", "co-cs-rail", "co-cs-gzck", "ownership", 13.79, "轨道持国资产业13.79%", src)
crel("r-c7", "co-hn-cx", "co-hn-govt", "ownership", 100.0, "湖南财信100%持国有投资", src)
crel("r-c8", "co-hn-govt", "co-cs-gzck", "ownership", 3.32, "国有投资持国资产业3.32%", src)
crel("r-c9", "gov-hn-people", "co-hn-cx", "ownership", 100.0, "省政府100%持财信", src)
crel("r-c10", "gov-hn-people", "co-cs-cd", "ownership", 0.664, "省财政穿透城发0.66%", src)
crel("r-c11", "co-cs-cd", "co-sanan", "investment", 5.3065, "城发系持三安5.31%", src)
crel("r-c12", "inv-cs-gaoxin", "co-sanan", "investment", 5.74, "城发系基金持三安5.74%", src)
f_cs = [
    {"id": "f-cs-structure", "title": "长沙国资委99.34%绝对控股的三安国资伙伴", "text": "长沙城发由长沙国资委99.34%控股(经国资产业控股20%+直持80%+经轨道2.76%)；湖南省财政经湖南财信→国有投资→国资产业穿透0.66%。城发系持三安光电5.31%(先导高芯基金5.74%另计)。", "sources": [src], "entity_ids": ["gov-cs-sasac", "co-cs-gzck", "co-sanan"]},
]
make("cs-cd", "长沙城发 完整资本网络调查", "co-cs-cd", src, "快查 持股穿透(2026-12-04)", C, CR, f_cs,
     "长沙国资委99.34%绝对控股的长沙国资平台；城发系持三安光电5.31%，是三安光电长沙国资基金群的重要出资人。",
     ["co-cs-cd", "gov-cs-sasac", "co-sanan"])