# -*- coding: utf-8 -*-
"""Create Zhejiang Jiaotou and Hangzhou Jintou dossiers."""
import json, datetime, os
today = datetime.date.today().isoformat()

def make(code, title, root_id, src_id, src_title, ents, rels, findings, summary, core_ids):
    d = {
        "schema_version": 1,
        "meta": {"title": title, "subtitle": "资本网络穿透调查（扩散圆心·国资平台）", "root_id": root_id,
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

# ================= 浙江交投 =================
Z = []
def zent(sid, n, sn, t, cl, imp, summ, src):
    Z.append({"id": sid, "name": n, "short_name": sn, "type": t, "status": "current", "cluster": cl,
              "importance": imp, "summary": summ, "aliases": [], "sources": [src], "fields": [], "facts": []})
ZR = []
def zrel(sid, f, t, ty, p, lab, src):
    ZR.append({"id": sid, "from": f, "to": t, "type": ty, "label": lab, "percent": p,
               "date": today, "status": "current", "nature": "capital", "sources": [src]})
src = "S-ZJJT-KUAICHA"
zent("co-zjjt", "浙江省交通投资集团有限公司", "浙江交投", "company", "root", 5, "省属交通基建平台，持浙商财险60.1%", src)
zent("gov-zj-sasac", "浙江省人民政府国有资产监督管理委员会", "浙江省国资委", "investor", "zjjt-sh", 4, "持90%", src)
zent("gov-zj-finance", "浙江省财政厅", "浙江省财政厅", "investor", "zjjt-sh", 3, "经财开→浙财社保持10%", src)
zent("inv-zjcaikai", "浙江省财开集团有限公司", "浙江财开", "investor", "zjjt-sh", 3, "省财政100%持有", src)
zent("inv-zjsshebao", "浙江省浙财社保股权管理有限公司", "浙财社保", "investor", "zjjt-sh", 3, "财开100%持(2025-10-31新设)", src)
zent("co-zs-ins", "浙商财产保险股份有限公司", "浙商财险", "institution", "zjjt-invest", 4, "交投系持60.1%", src)
zent("co-zjcom", "浙江省商业集团有限公司", "浙江商业集团", "investor", "zjjt-sub", 3, "交投100%持，直持浙商财险15.3%", src)
zent("co-zjjs", "浙江省经济建设投资有限公司", "浙江经建投", "investor", "zjjt-sub", 3, "交投100%持，直持浙商财险10%", src)
zent("co-zjguoda", "浙江国大集团有限责任公司", "国大集团", "investor", "zjjt-sub", 2, "商业集团100%持，直持浙商财险4.8%", src)
zent("co-zjenergy", "浙江省能源集团有限公司", "浙能集团", "investor", "zjjt-share", 3, "省属能源，持浙商财险12%", src)

zrel("r-z1", "gov-zj-sasac", "co-zjjt", "ownership", 90.0, "省国资委持90%", src)
zrel("r-z2", "gov-zj-finance", "inv-zjcaikai", "ownership", 100.0, "省财政厅100%持财开", src)
zrel("r-z3", "inv-zjcaikai", "inv-zjsshebao", "ownership", 100.0, "财开100%持浙财社保", src)
zrel("r-z4", "inv-zjsshebao", "co-zjjt", "ownership", 10.0, "浙财社保持交投10%", src)
zrel("r-z5", "co-zjjt", "co-zs-ins", "ownership", 60.1, "交投系持浙商财险60.1%", src)
zrel("r-z6", "co-zjjt", "co-zjcom", "ownership", 100.0, "交投100%持商业集团", src)
zrel("r-z7", "co-zjjt", "co-zjjs", "ownership", 100.0, "交投100%持经建投", src)
zrel("r-z8", "co-zjcom", "co-zjguoda", "ownership", 100.0, "商业集团100%持国大", src)
zrel("r-z9", "co-zjcom", "co-zs-ins", "ownership", 15.3, "商业集团直持浙商财险15.3%", src)
zrel("r-z10", "co-zjjs", "co-zs-ins", "ownership", 10.0, "经建投直持浙商财险10%", src)
zrel("r-z11", "co-zjguoda", "co-zs-ins", "ownership", 4.8, "国大持浙商财险4.8%", src)
zrel("r-z12", "co-zjenergy", "co-zs-ins", "ownership", 12.0, "浙能持浙商财险12%", src)
f_zj = [
    {"id": "f-zj-structure", "title": "省国资委90%+省财政厅10%的省属交通平台", "text": "浙江交投由省国资委90%直持+省财政厅10%(经财开→浙财社保)构成；持浙商财险60.1%(直持30%+商业集团15.3%+经建投10%+国大4.8%)，另有浙能集团12%为并列股东。", "sources": [src], "entity_ids": ["gov-zj-sasac", "gov-zj-finance", "co-zs-ins"]},
]
make("zjjt", "浙江交投 完整资本网络调查", "co-zjjt", src, "快查 持股穿透(2026-12-04)", Z, ZR, f_zj,
     "省国资委90%+省财政厅10%的省属交通基建平台；持浙商财险60.1%(直持30%+商业15.3%+经建投10%+国大4.8%)。",
     ["co-zjjt", "gov-zj-sasac", "co-zs-ins"])

# ================= 杭州金投 =================
H = []
def hent(sid, n, sn, t, cl, imp, summ, src):
    H.append({"id": sid, "name": n, "short_name": sn, "type": t, "status": "current", "cluster": cl,
              "importance": imp, "summary": summ, "aliases": [], "sources": [src], "fields": [], "facts": []})
HR = []
def hrel(sid, f, t, ty, p, lab, src):
    HR.append({"id": sid, "from": f, "to": t, "type": ty, "label": lab, "percent": p,
               "date": today, "status": "current", "nature": "capital", "sources": [src]})
src = "S-HZ-JRTZ-KUAICHA"
hent("co-hz-jrtz", "杭州市金融投资集团有限公司", "杭州金投", "company", "root", 5, "杭州国资金融平台，经工商信托渗透京海互联", src)
hent("gov-hz-finance", "杭州市财政局", "杭州财政局", "investor", "hz-jrtz-sh", 4, "持94.54%", src)
hent("gov-zj-finance", "浙江省财政厅", "浙江省财政厅", "investor", "hz-jrtz-sh", 3, "经财开持5.46%", src)
hent("inv-zjcaikai", "浙江省财开集团有限公司", "浙江财开", "investor", "hz-jrtz-sh", 3, "省财政100%持有", src)
hent("co-hz-gsxt", "杭州工商信托股份有限公司", "杭州工商信托", "institution", "hz-jrtz-sub", 4, "金投持57.99%，京海互联股东", src)
hent("co-jinghai", "京海互联网科技发展有限公司", "京海互联", "institution", "hz-jrtz-invest", 4, "工商信托持19.07%→京海(穿透10.45%)", src)
hent("co-gree", "珠海格力电器股份有限公司", "格力电器", "institution", "hz-jrtz-invest", 3, "京海持格力7.83%(杭州国资通道可达)", src)

hrel("r-h1", "gov-hz-finance", "co-hz-jrtz", "ownership", 94.5355, "杭州财政局持94.54%", src)
hrel("r-h2", "gov-zj-finance", "inv-zjcaikai", "ownership", 100.0, "省财政厅100%持财开", src)
hrel("r-h3", "inv-zjcaikai", "co-hz-jrtz", "ownership", 5.4645, "财开持杭州金投5.46%", src)
hrel("r-h4", "co-hz-jrtz", "co-hz-gsxt", "ownership", 57.992, "金投持工商信托57.99%", src)
hrel("r-h5", "co-hz-gsxt", "co-jinghai", "ownership", 19.0687, "工商信托持京海19.07%", src)
hrel("r-h6", "gov-hz-finance", "co-jinghai", "ownership", 10.454, "杭州国资穿透京海10.45%", src)
hrel("r-h7", "co-jinghai", "co-gree", "ownership", 7.83, "京海持格力7.83%", src)
f_hz = [
    {"id": "f-hz-structure", "title": "杭州财政局94.54%+省财政厅5.46%的杭州国资金融平台", "text": "杭州金投由杭州市财政局94.54%直持+浙江省财政厅5.46%(经财开)构成；持杭州工商信托57.99%→京海互联19.07%(穿透10.45%)→格力电器7.83%，是杭州国资渗透格力经销商网络的通道。", "sources": [src], "entity_ids": ["gov-hz-finance", "co-hz-gsxt", "co-jinghai"]},
]
make("hz-jrtz", "杭州金投 完整资本网络调查", "co-hz-jrtz", src, "快查 持股穿透(2026-12-04)", H, HR, f_hz,
     "杭州市财政局94.54%+省财政厅5.46%的杭州国资金融平台；经工商信托57.99%→京海互联19.07%渗透格力经销商网络。",
     ["co-hz-jrtz", "gov-hz-finance", "co-hz-gsxt"])