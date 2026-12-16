"""Phase 4, Language definition revisited: write the language resource v2.

Every element of the teleontology needs a concept ID (L14: conceptname_GID-id). Phase 3 gave
7 concepts only a SOSA or schema.org URL, and the 7 general types are new, so v2 changes 7 rows
and adds 7 rows: 64 -> 71 concepts. Everything else stays as it was in Phase 3.

Run:  py make_language_resource_v2.py LanguageResource_WeatherClimateMongolia.xlsx
Writes LanguageResource_WeatherClimateMongolia_v2.xlsx next to the input (the input is only read).
"""
import copy
import sys
from pathlib import Path

from openpyxl import load_workbook

# Phase 3 ConceptID -> new row (ConceptID, Word-en, Gloss-en, Word-mn, Gloss-mn)
CHANGED = {
    "http://www.w3.org/ns/sosa/ObservableProperty": (
        "KGE24-07-0027", "weather_variable",
        "A measure of the state of the atmosphere that a station reports, with a fixed unit and a fixed "
        "time step of a day, a month or a year",
        "цаг уурын үзүүлэлт",
        "Станцын мэдээлдэг, тогтмол хэмжих нэгжтэй, хоног, сар эсвэл жилийн тогтмол хугацааны алхамтай агаар "
        "мандлын төлөв байдлын хэмжигдэхүүн"),
    "http://www.w3.org/ns/sosa/Observation": (
        "KGE24-07-0028", "weather_observation",
        "A measurement that gives the value of one atmospheric measure at one station for one day, month or "
        "year, read directly or computed from daily readings",
        "цаг уурын ажиглалт",
        "Нэг станц дахь агаар мандлын нэг хэмжигдэхүүний нэг хоног, сар эсвэл жилийн утгыг өгдөг, шууд "
        "хэмжсэн эсвэл хоногийн хэмжилтээс тооцоолсон хэмжилт"),
    "http://www.w3.org/ns/sosa/phenomenonTime": (
        "73018", "date",
        "The particular day, month, or year (usually according to the Gregorian calendar) that an event occurred",
        "огноо",
        "Үйл явдал болсон тодорхой өдөр, сар эсвэл жил (ихэвчлэн Григорийн тооллоор)"),
    "https://schema.org/startDate": (
        "KGE24-07-0029", "start_date",
        "The first day of an event",
        "эхлэх огноо",
        "Үйл явдлын эхний өдөр"),
    "https://schema.org/endDate": (
        "73583", "end",
        "The point in time at which something ends",
        "төгсгөл",
        "Аливаа зүйл дуусах цаг хугацааны агшин"),
    "https://schema.org/containedInPlace": (
        "106011", "belong_to",
        "Be a part or adjunct",
        "бүрэлдэхүүнд орох",   # the Phase 3 word of the same ER line (is part of)
        "Аливаа зүйлийн хэсэг эсвэл дагалдах зүйл нь байх"),
    "https://schema.org/containsPlace": (
        "105576", "include",
        "Have as a part, be made up out of",
        "агуулах",             # the Phase 3 word of the same ER line (hosts)
        "Хэсэг болгон өөртөө багтаах; ямар нэг зүйлээс бүрдэх"),
}
# the 7 general types of the teleontology (UKC), inserted after the 8 entity types
GENERAL = [
    ("50", "location", "A point or extent in space", "байршил", "Орон зай дахь цэг эсвэл хүрээ"),
    ("45558", "region", "A large indefinite location on the surface of the Earth", "бүс нутаг",
     "Дэлхийн гадаргуу дээрх хил хязгаар нь тодорхойгүй том байршил"),
    ("64", "measure", "How much there is of something that you can quantify", "хэмжигдэхүүн",
     "Тоогоор илэрхийлж болох аливаа зүйлийн хэмжээ"),
    ("56", "event", "Something that happens at a given place and time", "үйл явдал",
     "Тодорхой газар, тодорхой цагт болох зүйл"),
    ("5027", "measurement", "The act or process of assigning numbers to phenomena according to a rule", "хэмжилт",
     "Үзэгдэлд тодорхой дүрмийн дагуу тоо оноох үйлдэл буюу үйл явц"),
    ("38655", "calamity", "An event resulting in great loss and misfortune", "гамшиг",
     "Их хохирол, гай зовлонд хүргэдэг үйл явдал"),
    ("53880", "consequence", "A phenomenon that follows and is caused by some previous phenomenon", "үр дагавар",
     "Өмнөх үзэгдлийн дараа гарч, түүнээс үүдэлтэй үзэгдэл"),
]
INSERT_AFTER = "KGE24-07-0009"   # zud_impact, the last of the 8 entity types


def write_row(ws, r, values, style_row):
    for c, v in enumerate(values, start=1):
        cell = ws.cell(r, c, v)
        src = ws.cell(style_row, c)
        cell.font, cell.alignment, cell.border = copy.copy(src.font), copy.copy(src.alignment), copy.copy(src.border)
        cell.fill, cell.number_format = copy.copy(src.fill), src.number_format


def main() -> None:
    src = Path(sys.argv[1])
    wb = load_workbook(src)
    ws = wb[wb.sheetnames[0]]
    rows = [[ws.cell(r, c).value for c in range(1, 6)] for r in range(2, ws.max_row + 1)]
    if len(rows) != 64:
        raise SystemExit(f"expected the 64 rows of Phase 3, found {len(rows)}")
    out, changed = [], 0
    for row in rows:
        key = str(row[0])
        if key in CHANGED:
            row, changed = list(CHANGED[key]), changed + 1
        out.append(row)
        if key == INSERT_AFTER:
            out += [list(g) for g in GENERAL]
    if changed != 7:
        raise SystemExit(f"expected 7 rows to change, changed {changed}")
    ids = [str(r[0]) for r in out]
    if len(set(ids)) != len(ids) or any(i.startswith("http") for i in ids):
        raise SystemExit("IDs are not unique, or a URL is left")
    for i, row in enumerate(out, start=2):
        if isinstance(row[0], str) and row[0].isdigit():
            row = [int(row[0])] + list(row[1:])   # UKC IDs are numbers, as in the Phase 3 file
        write_row(ws, i, row, style_row=2)
    dst = src.with_name(src.stem + "_v2.xlsx")
    wb.save(dst)
    print(f"{dst.name}: {len(out)} concepts ({changed} changed, {len(GENERAL)} added)")


if __name__ == "__main__":
    main()
