"""Решение пользователя 03.12.2026: Кахрамон (ОСБ, 280/320 тыс.) и RMB METWOOD (договор № 616, контакт Хумора) — разные поставщики.
Отменяет объединение из add_contracts_2026_12_03.py."""
import json, os, sys
from copy import copy
sys.path.insert(0, os.path.dirname(__file__))
from openpyxl import load_workbook
from wbtools import upsert_supplier
X = sys.argv[1]
K, R = "ОСБ листы — Кахрамон", "RMB METWOOD"
wb = load_workbook(X); s, j = wb["Поставщики"], wb["Журнал цен"]
row = next(r for r in range(2, s.max_row + 1) if s[f"A{r}"].value == R)
s[f"C{row}"] = "Листовые материалы: ОСБ, ЛДСП, ДСП и др.; Опалубка и лес (ОСБ листы)"
s[f"E{row}"] = "+998 95 872 11 88 (Хумора, актуальный); +998 97 005 13 13 (из договора)"
s[f"I{row}"] = "«RMB METWOOD» MCHJ, ИНН 311043620, ОКЭД 46730, директор Xakimov Kaxramon Kasimxanovich (по договору), р/с 20208000605740837001 в АО «Национальный банк ВЭД» (головной офис), МФО 00450. Специализация — листовые материалы (ОСБ, ЛДСП и др.). Договор № 616 от 03.12.2026: OSB-3 влагостойкая 18×2500×1250, 33 листа (103,125 м²) — 8,7 млн с НДС и доставкой (264 тыс./лист, 84,5 тыс./м²). Не путать с «ОСБ листы — Кахрамон» — другой поставщик (решение пользователя 03.12.2026)"
s[f"K{row}"] = "Хумора"
upsert_supplier(wb, K, type="Не проверено", cats="Опалубка и лес (ОСБ листы)", phone="+998 98 150 19 76 (Кахрамон, актуальный)",
    checked="Нет", contact="Кахрамон",
    comment="Добавлен со слов пользователя 03.12.2026: поставщик ОСБ листов. OSB 18 мм — 280 000 сум/лист, OSB 22 мм — 320 000 сум/лист. Название фирмы, размер листа, НДС и доставка — не уточнены. Это НЕ RMB METWOOD — другой поставщик со своими ценами (решение пользователя 03.12.2026)")
# скопировать оформление строки
new = next(r for r in range(2, s.max_row + 1) if s[f"A{r}"].value == K)
for c in "ABCDEFGHIJKL":
    for a in ("font", "border", "alignment", "fill"): setattr(s[f"{c}{new}"], a, copy(getattr(s[f"{c}{row}"], a)))
n = 0
for r in range(2, j.max_row + 1):
    if j[f"E{r}"].value == R and j[f"G{r}"].value in (280000, 320000) and str(j[f"P{r}"].value).startswith("Со слов пользователя"):
        j[f"E{r}"] = K; n += 1
print("строк журнала возвращено Кахрамону:", n)
wb.save(X)
p = os.path.join(os.path.dirname(os.path.abspath(X)), "данные", "сопоставление.json")
m = json.load(open(p, encoding="utf-8")); m["suppliers"].pop("*|" + K, None); m["suppliers"].pop("*|Кахрамон", None)
m["suppliers"]["*|Хумора"] = R
json.dump(m, open(p, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
