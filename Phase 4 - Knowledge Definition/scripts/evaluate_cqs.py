"""Phase 3, Evaluation: answer the 16 CQs before and after the filtering.

Each CQ is answered twice with the same code: once from the Phase 2 files and once
from the filtered files. Same answer = the filtering kept everything that the CQ
needs. A CQ that needs a dropped column fails on the filtered files and shows up here.

Run from the folder that holds phase2_dataset/ and filtered/:
    py filtered/scripts/evaluate_cqs.py phase2_dataset/data filtered
Writes filtered/evaluation/cq_check.csv.
"""
import math
import sys
import unicodedata
from pathlib import Path

import numpy as np
import pandas as pd

LAST_10_YEARS = range(2016, 2026)                  # CQ2, decision D5 of Phase 2
LAST_WINTER = ("2024-12-01", "2025-02-28")         # CQ3: winter = December to February
WINTER_2324 = ("2023-12-01", "2024-02-29")         # CQ7, CQ13
SUMMER = [6, 7, 8]                                 # CQ11: summer = June to August


def load(folder: Path) -> dict:
    r = lambda name: pd.read_csv(folder / name, keep_default_na=True)
    d = {"au": r("administrative_unit.csv"), "ws": r("weather_station.csv"), "wv": r("weather_variable.csv"),
         "day": r("weather_observation_daily.csv"), "mon": r("weather_observation_monthly.csv"),
         "yr": r("weather_observation_yearly.csv"), "cn": r("climate_normal.csv"),
         "ls": r("livestock_statistic.csv"), "zud": r("zud.csv"), "zi": r("zud_impact.csv")}
    for k in ("day", "mon", "yr"):
        d[k]["date"] = pd.to_datetime(d[k]["date"])
    return d


def key(s) -> str:
    return str(s).strip().lower()


def km(lat1, lon1, lat2, lon2) -> float:
    p1, p2 = math.radians(lat1), math.radians(lat2)
    a = math.sin((p2 - p1) / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(math.radians(lon2 - lon1) / 2) ** 2
    return 2 * 6371.0088 * math.asin(math.sqrt(a))


def station(d, name):
    """A station by its name or its NSO name; with several, the one with the most observations."""
    ws = d["ws"]
    hit = ws[(ws["name"].map(key) == key(name)) | (ws["name_nso"].map(key) == key(name))]
    if len(hit) > 1:
        n = pd.concat([d["day"], d["mon"], d["yr"]])["station_id"].value_counts()
        hit = hit.assign(n=hit["station_id"].map(n).fillna(0)).sort_values("n", ascending=False)
    return hit.iloc[0]


def unit(d, name, unit_type):
    au = d["au"]
    return au[(au["name_en"] == name) & (au["unit_type"] == unit_type)].iloc[0]


def level1_names(d, codes):
    au = d["au"].set_index("unit_code")
    codes = list(codes)
    cap = [c for c in codes if au.loc[c, "unit_type"] == "capital city"]
    head = f"{len(codes) - len(cap)} aimags" + (" and the capital" if cap else "")
    plain = lambda x: "".join(ch for ch in unicodedata.normalize("NFKD", str(x)) if not unicodedata.combining(ch))
    return head, ", ".join(sorted((au.loc[c, "name_en"] for c in codes), key=plain))


def zud_loss(d, zud_id, unit_code):
    """(adult animals lost, loss rate) of one unit in one zud: the ZudImpact row if there is one,
    otherwise the same numbers from LivestockStatistic (losses in the spring year / head count the year before)."""
    zi = d["zi"]
    r = zi[(zi["zud_id"] == zud_id) & (zi["unit_code"] == unit_code)]
    if len(r):
        return r["livestock_lost"].iloc[0], r["loss_rate"].iloc[0]
    ls = d["ls"][d["ls"]["unit_code"] == unit_code]
    spring = int(zud_id[-4:])
    lost = ls.loc[ls["year"] == spring, "losses"].sum(min_count=1)
    herd = ls.loc[ls["year"] == spring - 1, "head_count"].sum(min_count=1)
    return lost, lost / herd


def answers(d) -> dict:
    a = {}
    au, ws, day, mon, yr, ls, zi, zud = d["au"], d["ws"], d["day"], d["mon"], d["yr"], d["ls"], d["zi"], d["zud"]
    names = au.set_index("unit_code")["name_en"]

    # CQ1 closest station to the centre of Ikh Tamir sum (COD-AB writes Ixtamir: found by its Mongolian name)
    ark = unit(d, "Arkhangai", "aimag")
    s = au[(au["name_mn"] == "Их тамир") & (au["part_of"] == ark["unit_code"])].iloc[0]
    st = ws[ws["latitude"].notna()]
    dist = st.apply(lambda r: km(s["latitude"], s["longitude"], r["latitude"], r["longitude"]), axis=1)
    j = dist.idxmin()
    a[1] = f"{st.loc[j, 'name']} ({st.loc[j, 'station_id']}), {dist[j]:.0f} km from the sum centre"

    # CQ2 average January temperature at Tsetserleg station, last 10 years
    ts = station(d, "Tsetserleg")
    m = mon[(mon["station_id"] == ts["station_id"]) & (mon["variable_id"] == "TAVG_M")
            & (mon["date"].dt.month == 1) & mon["date"].dt.year.isin(LAST_10_YEARS)].sort_values("date", ascending=False)
    a[2] = f"{len(m)}/10 years; " + ", ".join(f"{y}: {v:.1f}" for y, v in zip(m["date"].dt.year, m["value"]))

    # CQ3 days colder than -30 C at Tsetserleg, winter 2024-2025
    w = day[(day["station_id"] == ts["station_id"]) & (day["variable_id"] == "TMIN_D")
            & (day["date"] >= LAST_WINTER[0]) & (day["date"] <= LAST_WINTER[1])]
    a[3] = f"{int((w['value'] < -30).sum())} days below -30 C (data on {len(w)} of 90 days, 2024-12 to 2025-02)"

    # CQ4 animals of each type that died in Arkhangai in 2024
    r = ls[(ls["unit_code"] == ark["unit_code"]) & (ls["year"] == 2024)].sort_values("livestock_type")
    a[4] = ", ".join(f"{t}: {v:,.0f}" for t, v in zip(r["livestock_type"], r["losses"]))

    # CQ5 aimags affected by the 2023-2024 zud
    head, lst = level1_names(d, zi.loc[zi["zud_id"] == "ZUD-2023-2024", "unit_code"])
    a[5] = f"{head}: {lst}"

    # CQ6 livestock lost by Övörkhangai in the 2023-2024 zud.
    # Övörkhangai is not among the affected aimags (no ZudImpact row), so the loss comes from
    # LivestockStatistic: adult losses in the spring year of the zud / head count at the end of the year before.
    ov = unit(d, "Övörkhangai", "aimag")
    lost, rate = zud_loss(d, "ZUD-2023-2024", ov["unit_code"])
    a[6] = f"{lost:,.0f} adult animals ({100 * rate:.1f} % of the herd)"

    # CQ7 snowstorm days per station of Övörkhangai, winter 2023-2024
    sums_ov = au[(au["part_of"] == ov["unit_code"]) & (au["unit_type"] == "sum")]
    sts = ws[ws["unit_code"].isin(sums_ov["unit_code"])]
    m = mon[(mon["variable_id"] == "SNOWSTORM_DAYS_M") & mon["station_id"].isin(sts["station_id"])
            & (mon["date"] >= WINTER_2324[0]) & (mon["date"] <= WINTER_2324[1])]
    g = m.groupby("station_id")["value"].agg(["sum", "count"])
    nm = sts.set_index("station_id")["name"]
    a[7] = ", ".join(f"{nm[i]}: {v['sum']:.0f} days ({int(v['count'])} months)" for i, v in g.iterrows())

    # CQ8 sums of Övörkhangai without a weather station
    no = sums_ov[~sums_ov["unit_code"].isin(set(ws["unit_code"].dropna()))]
    a[8] = f"{len(no)} of {len(sums_ov)} sums have no station in the KG"

    # CQ9 yearly mean temperature at Ulaanbaatar station since 1991
    ub = station(d, "Ulaanbaatar")
    y = yr[(yr["station_id"] == ub["station_id"]) & (yr["variable_id"] == "TAVG_Y")].sort_values("date")
    yrs = y["date"].dt.year.to_numpy()
    slope = np.polyfit(yrs, y["value"].to_numpy(), 1)[0] * 10
    a[9] = f"{len(y)} valid years ({yrs.min()}-{yrs.max()}); linear trend {slope:+.2f} C per decade"

    # CQ10 zud winters since 1991
    a[10] = f"{len(zud)} winters: " + ", ".join(zud["name"].str.replace("Zud ", ""))

    # CQ11 summer 2022 rain at Mandalgovi vs its 1991-2020 normal (GHCN writes Mandalgobi: found by name_nso)
    md = station(d, "Mandalgovi")
    m = mon[(mon["station_id"] == md["station_id"]) & (mon["variable_id"] == "PRCP_M")
            & (mon["date"].dt.year == 2022) & mon["date"].dt.month.isin(SUMMER)]
    cn = d["cn"]
    nn = cn[(cn["station_id"] == md["station_id"]) & (cn["variable_id"] == "PRCP_M") & cn["month"].isin(SUMMER)]
    tot, ref = m["value"].sum(), nn["value"].sum()
    a[11] = f"JJA 2022: {tot:.0f} mm; 1991-2020 normal: {ref:.0f} mm ({100 * tot / ref:.0f} %)"

    # CQ12 aimag with the largest loss in each zud
    # (all aimags and the capital, affected or not: the same rule as CQ6)
    level1 = au.loc[au["level"] == 1, "unit_code"]
    parts = []
    for zid in zud["zud_id"]:
        lost = {u: zud_loss(d, zid, u)[0] for u in level1}
        lost = {u: v for u, v in lost.items() if pd.notna(v)}
        parts.append(f"{zid[4:]}: {names[max(lost, key=lost.get)]}")
    a[12] = "; ".join(parts)

    # CQ13 lowest temperature in winter 2023-2024, and where
    w = day[(day["variable_id"] == "TMIN_D") & (day["date"] >= WINTER_2324[0]) & (day["date"] <= WINTER_2324[1])]
    r = w.loc[w["value"].idxmin()]
    a[13] = (f"{r['value']:.1f} C at {ws.set_index('station_id').loc[r['station_id'], 'name']} on "
             f"{r['date']:%Y-%m-%d} ({w['station_id'].nunique()} stations with data)")

    # CQ14 total livestock lost in 2010 and 2024
    tot = ls.groupby("year")["losses"].sum(min_count=1)
    a[14] = f"2010: {tot[2010]:,.0f}; 2024: {tot[2024]:,.0f} adult animals"

    # CQ15 sum and aimag of Mandalgovi station
    s = au.set_index("unit_code").loc[md["unit_code"]]
    a[15] = f"{s['name_en']} sum, {names[s['part_of']]} aimag"

    # CQ16 share of its livestock that each aimag lost in 2024 (losses 2024 / head count end of 2023)
    t = ls.groupby(["unit_code", "year"])[["head_count", "losses"]].sum(min_count=1)
    share = (t.xs(2024, level=1)["losses"] / t.xs(2023, level=1)["head_count"]).dropna().sort_values(ascending=False)
    head, _ = level1_names(d, share.index)
    a[16] = f"{head}; highest: " + ", ".join(f"{names[c]} {100 * v:.1f} %" for c, v in share.head(3).items())
    return a


def safe_answers(folder: Path) -> dict:
    """Answers from one folder; a CQ that fails (for example a dropped column) gives its error instead."""
    try:
        d = load(folder)
    except Exception as e:  # noqa: BLE001
        return {n: f"ERROR loading data: {e}" for n in range(1, 17)}
    out = {}
    try:
        out = answers(d)
    except Exception:  # noqa: BLE001  answer the CQs one by one to find the one that fails
        pass
    if len(out) < 16:
        import traceback
        for n in range(1, 17):
            out.setdefault(n, "ERROR")
        out["trace"] = traceback.format_exc()
    return out


def main() -> None:
    before, after = Path(sys.argv[1]), Path(sys.argv[2])
    a, b = safe_answers(before), safe_answers(after)
    for label, res in (("Phase 2 files", a), ("filtered files", b)):
        if "trace" in res:
            print(f"A CQ failed on the {label}:\n{res['trace']}")
    rows = []
    for n in range(1, 17):
        same = a[n] == b[n] and not str(a[n]).startswith("ERROR")
        rows.append({"cq": f"CQ{n}", "same_answer": "yes" if same else "NO",
                     "answer_before": a[n], "answer_after": b[n]})
        print(f"CQ{n:<2} {'same' if same else 'DIFFERENT':9} {b[n]}")
    out = after / "evaluation"
    out.mkdir(exist_ok=True)
    pd.DataFrame(rows).to_csv(out / "cq_check.csv", index=False)
    n_same = sum(r["same_answer"] == "yes" for r in rows)
    print(f"\n{n_same} of 16 CQs give the same answer before and after the filtering.")


if __name__ == "__main__":
    main()
