#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Construct the Youngor dossier.json (data model v1)."""
import json, hashlib
from pathlib import Path

BASE = Path(__file__).resolve().parent
EVID = BASE / "evidence"

def sha_bytes(p):
    return hashlib.sha256(p.read_bytes()).hexdigest(), p.stat().st_size

ACCESSED = "2026-12-03"
AS_OF = "2026-12-03"

# ---------- sources ----------
sources = [
    {"id":"S001","title":"雅戈尔时尚股份有限公司2025年年度报告（新浪财经公告）","url":"https://vip.stock.finance.sina.com.cn/corp/view/vCB_AllBulletinDetail.php?stockid=600177&id=12325391","kind":"official","publisher":"雅戈尔时尚股份有限公司 / 上交所","published_at":"2026-04-28","observed_at":"2026-12-03","locator":"2025年年报正文","excerpt":"2025年营业收入115.82亿元，同比-18.37%；归母净利润24.47亿元，同比-11.57%。"},
    {"id":"S002","title":"搜狐/红星资本局：雅戈尔去年时尚业务净利不足1亿元，却靠投资狂赚超24亿元","url":"https://www.sohu.com/a/1018106708_100126234","kind":"media","publisher":"红星资本局（搜狐）","published_at":"2026-05-04","observed_at":"2026-12-03","locator":"正文分板块数据段","excerpt":"地产结转41.57亿元(-44.36%)、亏1.06亿元；时尚营收74.33亿元(+9.33%)、净利0.96亿元(-77.75%)；投资归母净利24.71亿元；直营门店1884家。"},
    {"id":"S003","title":"ef360：雅戈尔2025年营收净利润双降 2026Q1净利增长14.73%","url":"https://m.ef360.com/news/391743.html","kind":"media","publisher":"中国服装网 ef360","published_at":"2026-05-28","observed_at":"2026-12-03","locator":"年报要点","excerpt":"营收115.82亿元、归母净利24.47亿元；投资归母净利24.71亿元（2024为22.09亿元）；时尚营收74.33亿元(+9.33%)，多品牌营收16.27亿元占24.54%。"},
    {"id":"S004","title":"上观新闻/长安街知事：李寒穷，接班雅戈尔","url":"https://www.jfdaily.com/wx/detail.do?id=1116083","kind":"media","publisher":"上观新闻","published_at":"2026-05-22","observed_at":"2026-12-03","locator":"股东会与董事会决议段","excerpt":"2026-05-21股东大会选举李寒穷为第十二届董事；李如成不再参选董事；李寒穷任董事长兼总裁、法定代表人。"},
    {"id":"S005","title":"新浪财经 雅戈尔(600177)主要股东（截至2026-09-30）","url":"https://vip.stock.finance.sina.com.cn/corp/go.php/vCI_StockHolder/stockid/600177.phtml","kind":"registry","publisher":"新浪财经","published_at":"2026-10-31","observed_at":"2026-12-03","locator":"前十大股东表，报告期2026-09-30","excerpt":"宁波雅戈尔控股40.33%、昆仑信托添盈一号8.70%、证金5.43%、李如成2.82%、香港中央结算2.42%、雅戈尔投资0.86%。"},
    {"id":"S006","title":"东方财富 图解财报：雅戈尔2026年一季报","url":"https://wap.eastmoney.com/a/202604293724421661.html","kind":"media","publisher":"东方财富","published_at":"2026-04-29","observed_at":"2026-12-03","locator":"一季报要点","excerpt":"2026Q1营收28.82亿元(+3.10%)、归母净利9.22亿元(+14.73%)、扣非8.77亿元；经营现金流同比-55.83%。"},
    {"id":"S007","title":"证券日报（雪球转载）：雅戈尔2026年上半年营收51.49亿元","url":"https://xueqiu.com/8353550788/407318479","kind":"media","publisher":"证券日报","published_at":"2026-08-30","observed_at":"2026-12-03","locator":"半年报要点","excerpt":"2026H1营收51.49亿元(+0.73%)、归母净利21.23亿元(+23.79%)；时尚板块37.95亿元(+3%)，多品牌占比26.15%。"},
    {"id":"S008","title":"新华网：公司名称变更完毕 雅戈尔这次真的要“回归主业”了吗","url":"http://www.news.cn/fashion/20231228/86e8867333e8435680eba2a5f899a7df/c.html","kind":"media","publisher":"新华网","published_at":"2023-12-28","observed_at":"2026-12-03","locator":"正文","excerpt":"2023年12月完成名称变更为“雅戈尔时尚股份有限公司”，证券代码600177与简称“雅戈尔”不变。"},
    {"id":"S009","title":"凤凰网历史：雅戈尔 凭着几个知青2万元的知青安置费起家","url":"https://news.ifeng.com/history/zhiqing/ziliao/200910/1023_6858_1401792.shtml","kind":"media","publisher":"凤凰网","published_at":"2009-10-23","observed_at":"2026-12-03","locator":"正文","excerpt":"1979年宁波鄞县成立青春服装厂，戏台地下室小作坊，2万元知青安置费起家；李如成1981年起经营。"},
    {"id":"S010","title":"界面新闻：雅戈尔的新与旧","url":"https://en.jiemian.com/article/887040.html","kind":"media","publisher":"界面新闻","published_at":"2023-06-01","observed_at":"2026-12-03","locator":"品牌段","excerpt":"多品牌矩阵YOUNGOR、MAYOR、HART MARX、HANP等；2024年MAYOR与HART MARX改为独立开店。"},
    {"id":"S011","title":"纺织科技杂志：雅戈尔披露已收购美国潮牌Undefeated 40%股权","url":"https://www.htt.hk/?p=144750","kind":"media","publisher":"纺织科技杂志","published_at":"2022-01-01","observed_at":"2026-12-03","locator":"正文","excerpt":"收购美国潮牌Undefeated 40%股权；2025年1月收购法国童装Bonpoint 100%。"},
    {"id":"S012","title":"CBNData：二代接班，雅戈尔进入“寒穷时代”","url":"https://www.cbndata.com/information/295343","kind":"media","publisher":"CBNData","published_at":"2026-05-25","observed_at":"2026-12-03","locator":"正文","excerpt":"长期持有宁波银行约10%、中信股份约9.61%，权益法核算与分红贡献投资收益。"},
    {"id":"S013","title":"新华网：雅戈尔74亿接盘银泰拓展时尚零售版图","url":"http://www.news.cn/fashion/20241218/bfff81e533a24d43a497d943eb2733be/c.html","kind":"media","publisher":"新华网","published_at":"2024-12-18","observed_at":"2026-12-03","locator":"正文","excerpt":"2024-12-17阿里公告拟将银泰100%股权约74亿元售予雅戈尔集团及银泰管理团队财团；2025-02市场监管总局无条件批准。"},
]

# evidence snapshots
snap_map = {
    "snap-sohu-2025": ("S002","sohu_2025_financials.txt","extracted_text","2026-05-04"),
    "snap-jfdaily": ("S004","jfdaily_succession.txt","extracted_text","2026-05-22"),
    "snap-cbn": ("S012","cbn_holdings.txt","extracted_text","2026-05-25"),
    "snap-ef360": ("S003","ef360_2025.txt","extracted_text","2026-05-28"),
    "snap-rename": ("S008","renaming_2023.txt","extracted_text","2023-12-28"),
    "snap-founder": ("S009","founders_history.txt","extracted_text","2009-10-23"),
    "snap-brands": ("S010","brands_matrix.txt","extracted_text","2023-06-01"),
    "snap-h1": ("S007","xueqiu_2026h1.txt","extracted_text","2026-08-30"),
    "snap-yintai": ("S013","yintai_74e.txt","extracted_text","2024-12-18"),
    "snap-shareholders": ("S005","shareholders_2026q3.txt","extracted_text","2026-10-31"),
    "snap-q1": ("S006","q1_2026.txt","extracted_text","2026-04-29"),
}
evidence_manifest = []
for sid,(src,fn,rep,cap) in snap_map.items():
    p = EVID/fn
    h,n = sha_bytes(p)
    evidence_manifest.append({
        "id":sid,"source_id":src,"representation":rep,"status":"stored",
        "captured_at":cap,"path":f"evidence/{fn}","sha256":h,"bytes":n,
        "access_note":"从公开报道页面摘录的文本片段，保存原始出处与发布日期。"
    })

data = {
    "schema_version":1,
    "meta":{},
    "entities":[], "relationships":[], "sources":sources, "assets":[],
    "findings":[], "sections":[], "questions":[], "archives":[], "timeline":[],
    "claims":[], "evidence_manifest":evidence_manifest, "metrics":[]
}
json.dump(data, open(BASE/"dossier.json","w",encoding="utf-8"), ensure_ascii=False, indent=2)
print("skeleton written; sources", len(sources), "snapshots", len(evidence_manifest))
