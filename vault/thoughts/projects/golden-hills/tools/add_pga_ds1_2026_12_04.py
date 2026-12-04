"""Доп. соглашение № 1 к договору PGA 211-26 (Polimer Group Asia), прислано 04.12.2026: + отводы ПЭ d110."""
import json, os, sys
sys.path.insert(0, os.path.dirname(__file__))
from openpyxl import load_workbook
from wbtools import ensure_v2, ensure_v3, add_positions
X = sys.argv[1]
wb = load_workbook(X); ensure_v2(wb); ensure_v3(wb)
print("добавлено позиций:", add_positions(wb, [
    ("Ливнёвка ПНД", "Отвод 45° ПНД d110", "шт", "ПЭ SDR17 PN10", "6. Сантехника и отопление", "Ежемесячно"),
    ("Ливнёвка ПНД", "Отвод ПНД d110 PN10", "шт", "угол в ДС не указан", "6. Сантехника и отопление", "Ежемесячно"),
]))
wb.save(X)
H = os.path.join(os.path.dirname(__file__), "..", "данные", "скрыть_в_сводке.json")
h = json.load(open(H, encoding="utf-8"))
lst = h if isinstance(h, list) else h["positions"]
for n in ("Отвод 45° ПНД d110", "Отвод ПНД d110 PN10"):
    if n not in lst: lst.append(n)
json.dump(h, open(H, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
