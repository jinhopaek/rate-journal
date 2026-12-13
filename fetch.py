"""Daily Korean & US rate snapshot for a personal rate journal.
Sources: Bank of Korea ECOS Open API, U.S. Treasury daily yield curve CSV (public data).
Outputs: data.json (all days), recent.json (last 10 days, for an iPhone Shortcut).
"""
import csv, io, json, os, datetime as dt, urllib.request

KEY = os.environ.get("ECOS_KEY") or "sample"
WD = "월화수목금토일"
KST = dt.timezone(dt.timedelta(hours=9))

def get(url):
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=60) as r:
        return r.read().decode("utf-8-sig")

def ecos(stat, item, start, end):
    u = f"https://ecos.bok.or.kr/api/StatisticSearch/{KEY}/json/kr/1/10/{stat}/D/{start}/{end}/{item}"
    rows = json.loads(get(u)).get("StatisticSearch", {}).get("row", [])
    return {r["TIME"]: float(r["DATA_VALUE"]) for r in rows}

def treasury(kind, year):
    u = ("https://home.treasury.gov/resource-center/data-chart-center/interest-rates/daily-treasury-rates.csv/"
         f"{year}/all?type={kind}&field_tdr_date_value={year}&page&_format=csv")
    out = {}
    for r in csv.DictReader(io.StringIO(get(u))):
        m, d, y = r["Date"].split("/")
        out[f"{y}{m}{d}"] = r
    return out

def bp(x):
    return f"{x:+.1f}bp"

def key(d):
    day = dt.datetime.strptime(d, "%Y%m%d")
    return f"{day:%m/%d} ({WD[day.weekday()]})"

def text(r):
    L = [key(r["date"]), f"국고 3Y {r['k3']:.3f} · 10Y {r['k10']:.3f} · 차 {bp((r['k10'] - r['k3']) * 100)}"]
    if r.get("aa") is not None:
        L.append(f"AA- 3Y {r['aa']:.3f} · 신용스프레드 {bp((r['aa'] - r['k3']) * 100)}")
    if r.get("u10") is not None:
        ud = dt.datetime.strptime(r["udate"], "%Y%m%d")
        L.append(f"미국 2Y {r['u2']:.2f} · 10Y {r['u10']:.2f} · 차 {bp((r['u10'] - r['u2']) * 100)} ({ud:%m/%d} 종가)")
    tail = []
    if r.get("bei") is not None:
        tail.append(f"미 BEI {r['bei']:.2f}%")
    if r.get("fx"):
        tail.append(f"원/달러 {r['fx']:,.1f}")
    if tail:
        L.append(" · ".join(tail))
    L += ["이유: ", "내 뷰: ", "채점: ", ""]
    return "\n".join(L)

def main():
    data = json.load(open("data.json")) if os.path.exists("data.json") else {}
    today = dt.datetime.now(KST).date()
    s = (today - dt.timedelta(days=12)).strftime("%Y%m%d")
    e = today.strftime("%Y%m%d")
    k3 = ecos("817Y002", "010200000", s, e)
    k10 = ecos("817Y002", "010210000", s, e)
    aa = ecos("817Y002", "010300000", s, e)
    fx = ecos("731Y001", "0000001", s, e)
    nom, real = {}, {}
    for y in {today.year, (today - dt.timedelta(days=12)).year}:
        nom.update(treasury("daily_treasury_yield_curve", y))
        real.update(treasury("daily_treasury_real_yield_curve", y))
    for d in sorted(set(k3) & set(k10)):
        r = {"date": d, "k3": k3[d], "k10": k10[d], "aa": aa.get(d), "fx": fx.get(d)}
        prev = [x for x in nom if x < d]
        if prev:
            u = max(prev)
            r.update(udate=u, u2=float(nom[u]["2 Yr"]), u10=float(nom[u]["10 Yr"]))
            if u in real and real[u].get("10 YR"):
                r["bei"] = round(r["u10"] - float(real[u]["10 YR"]), 2)
        data[d] = r
    json.dump(dict(sorted(data.items())), open("data.json", "w"), ensure_ascii=False, indent=1)
    recent = sorted(data)[-10:]
    json.dump({"updated": dt.datetime.now(KST).strftime("%Y-%m-%d %H:%M KST"),
               "items": [{"key": key(d), "text": text(data[d])} for d in recent]},
              open("recent.json", "w"), ensure_ascii=False, indent=1)
    print("latest:", recent[-1] if recent else None)

if __name__ == "__main__":
    main()
