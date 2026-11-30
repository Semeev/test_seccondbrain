"""Сравнение поставщиков арматуры на заявку (приоритет А500С) — Excel для пользователя.

    python tools/compare_armatura.py Мониторинг_цен_Ташкент.xlsx сводки/Сравнение_арматура_<N>т_ДАТА.xlsx

Берёт из «Журнала цен» только данные пользователя (без сайтов/объявлений/биржи), по каждому поставщику —
последнюю дату цены (при нескольких строках в один день — самую низкую). Доставка и примечания —
данные/сравнение_арматура.json. Потом пересчитать файл recalc.py (формулы итогов).
"""
import json, os, sys
from datetime import date, datetime
from openpyxl import Workbook, load_workbook
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter as L

src, out = sys.argv[1], sys.argv[2]
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
cfg = json.load(open(os.path.join(ROOT, "данные", "сравнение_арматура.json"), encoding="utf-8"))
Q = cfg["order"]  # {"d10": 4, ...}
D = list(Q)
INTERNET = {"Сайт", "Объявление", "Биржа UZEX", "Сайт завода/склада"}
CLASSES = ["А500С", "А400"]  # приоритет А500С; где его нет — А400 с пометкой (жёлтая ячейка)
ANY400 = set(cfg.get("a400_ok", []))  # диаметры, где А400 равноценен: берётся самая низкая цена из двух классов

wb = load_workbook(src, data_only=True, read_only=True)
best = {}
for r in wb["Журнал цен"].iter_rows(min_row=2, values_only=True):
    if not r[1] or not str(r[1]).startswith("Арматура ") or r[13] in INTERNET or "UZEX" in str(r[4] or ""):
        continue
    cls, d = str(r[1]).split()[1], str(r[1]).split()[-1]
    if cls not in CLASSES or d not in Q or not isinstance(r[9], (int, float)):
        continue
    dt = r[0].date() if isinstance(r[0], datetime) else r[0]
    k = (r[4], cls, d)
    if k not in best or dt > best[k][0] or (dt == best[k][0] and r[9] < best[k][1]):
        best[k] = (dt, r[9])
rows = []
for s in {k[0] for k in best}:
    p = {}
    for d in D:
        opts = [best[(s, c, d)] + (c,) for c in CLASSES if (s, c, d) in best]
        if opts:
            p[d] = min(opts, key=lambda v: v[1]) if d in ANY400 else opts[0]
    if not any(p[d][2] == "А500С" for d in p if d not in ANY400):
        continue  # нет А500С вообще (Бекабад — только А400)
    tot = sum(Q[d] * p[d][1] for d in p)
    rows.append((len(p) < len(D), tot, s, p, max(v[0] for v in p.values()), cfg["suppliers"].get(s, {})))
rows.sort(key=lambda x: (x[0], x[1]))

N = sum(Q.values())
o = Workbook(); ws = o.active; ws.title = f"Арматура {N} т"
thin = Side(style="thin", color="BBBBBB"); B = Border(left=thin, right=thin, top=thin, bottom=thin)
YEL, GRN = PatternFill("solid", fgColor="FFF2CC"), PatternFill("solid", fgColor="E2EFDA")
NUM = "# ### ### ##0"
ws["A1"] = f"Сравнение цен на арматуру (приоритет А500С) — заявка {N} т, цены за тонну с НДС"; ws["A1"].font = Font(bold=True, size=14)
ws["A2"] = f"Только цены, которые дал пользователь (КП, договоры, прайсы, звонки). Сформировано {date.today():%d.%m.%Y}."; ws["A2"].font = Font(italic=True, color="666666")
rest = [d for d in D if d != D[0]]
hdr = ["Место", "Поставщик", "Дата цены"] + [f"{d}, {q} т" for d, q in Q.items()] + ["Итого металл, сум", f"Без {D[0]} ({N - Q[D[0]]} т), сум", "Разница с лучшим, сум", "Доставка, сум", "Итого с доставкой, сум", "Примечание"]
H = 4
tc = 4 + len(D)
def header(r):
    for i, t in enumerate(hdr, 1):
        c = ws.cell(r, i, t); c.font = Font(bold=True, color="FFFFFF"); c.fill = PatternFill("solid", fgColor="44546A")
        c.alignment = Alignment(wrap_text=True, vertical="center", horizontal="center"); c.border = B
    ws.row_dimensions[r].height = 34
def block(r0, items, cmp_col):
    first, last = r0, r0 + len(items) - 1
    for k, (_, tot, s, p, dt, extra) in enumerate(items):
        r = r0 + k
        ws.cell(r, 1, k + 1); ws.cell(r, 2, s); ws.cell(r, 3, dt.strftime("%d.%m"))
        for i, d in enumerate(D):
            c = ws.cell(r, 4 + i)
            if d in p:
                c.value = p[d][1]
                if p[d][2] != "А500С":
                    c.fill = YEL
            else:
                c.value = "нет цены"; c.alignment = Alignment(horizontal="center"); c.font = Font(color="999999")
        ws.cell(r, tc, "=" + "+".join(f"IF(ISNUMBER({L(4 + i)}{r}),{L(4 + i)}{r}*{q},0)" for i, q in enumerate(Q.values())))
        ws.cell(r, tc + 1, "=" + "+".join(f"IF(ISNUMBER({L(5 + i)}{r}),{L(5 + i)}{r}*{Q[d]},0)" for i, d in enumerate(rest)))
        ws.cell(r, tc + 2, f"={L(cmp_col)}{r}-MIN(${L(cmp_col)}${first}:${L(cmp_col)}${last})")
        dl = extra.get("delivery")
        ws.cell(r, tc + 3, dl if dl is not None else extra.get("delivery_text", "самовывоз / не указано"))
        ws.cell(r, tc + 4, f"={L(tc)}{r}+{L(tc + 3)}{r}" if dl is not None else f"={L(tc)}{r}")
        marks = [f"{d} — {p[d][2]}" for d in D if d in p and p[d][2] != "А500С"]
        ws.cell(r, tc + 5, "; ".join(x for x in [("класс: " + ", ".join(marks)) if marks else "", extra.get("note", "")] if x))
        for i in range(1, tc + 6):
            c = ws.cell(r, i); c.border = B
            if 4 <= i <= tc + 4 and isinstance(c.value, (int, float, str)) and c.value != "нет цены": c.number_format = NUM
            if k == 0 and c.fill != YEL: c.fill = GRN
        if k == 0:
            ws.cell(r, 2).font = Font(bold=True); ws.cell(r, cmp_col).font = Font(bold=True)
    return last
full = [x for x in rows if not x[0]]
part = [x for x in rows if x[0]]
ws.cell(H - 1, 1, f"Все диаметры заявки ({N} т)").font = Font(bold=True, size=12)
header(H)
last = block(H + 1, full, tc) if full else H
r = last + 1
ws.cell(r, 2, "Лучшая цена по диаметру (из всех)").font = Font(bold=True)
for i, d in enumerate(D):
    vals = [x[3][d][1] for x in rows if d in x[3]]
    c = ws.cell(r, 4 + i, min(vals) if vals else None); c.number_format = NUM; c.font = Font(bold=True)
c = ws.cell(r, tc, "=" + "+".join(f"{L(4 + i)}{r}*{q}" for i, q in enumerate(Q.values()))); c.number_format = NUM; c.font = Font(bold=True)
if part:
    r += 2
    ws.cell(r, 1, f"Нет цены на часть диаметров — сравнивать по колонке «Без {D[0]}»").font = Font(bold=True, size=12)
    header(r + 1)
    r = block(r + 2, part, tc + 1)
for n, line in enumerate(cfg.get("footer", []), 2):
    ws.cell(r + n, 1, line)
for i, w in enumerate([7, 30, 10] + [12] * len(D) + [16, 16, 16, 18, 18, 60], 1):
    ws.column_dimensions[L(i)].width = w
ws.freeze_panes = ws.cell(H + 1, 3)
o.save(out)
for part_, tot, s, p, *_ in rows:
    print(("(неполн.) " if part_ else "") + f"{s}: {tot:,.0f}".replace(",", " "), {d: (p[d][1], p[d][2]) for d in p})
