"""ОСБ листы — поставщик Кахрамон, со слов пользователя 03.12.2026."""
import os, sys
sys.path.insert(0, os.path.dirname(__file__))
from openpyxl import load_workbook
from wbtools import ensure_v2, ensure_v3, add_positions, upsert_supplier
X = sys.argv[1]
wb = load_workbook(X); ensure_v2(wb); ensure_v3(wb)
print("добавлено позиций:", add_positions(wb, [
    ("Опалубка и лес", "Плита OSB 18 мм", "лист", "ОСБ-лист", "2. Каркас (монолит)", "Еженедельно"),
    ("Опалубка и лес", "Плита OSB 22 мм", "лист", "ОСБ-лист", "2. Каркас (монолит)", "Еженедельно"),
]))
print("новый поставщик:", upsert_supplier(wb, "ОСБ листы — Кахрамон", type="Не проверено", cats="Опалубка и лес (ОСБ листы)",
      phone="+998 98 150 19 76 (Кахрамон, актуальный)", checked="Нет", contact="Кахрамон",
      comment="Добавлен со слов пользователя 03.12.2026: поставщик ОСБ листов. OSB 18 мм — 280 000 сум/лист, OSB 22 мм — 320 000 сум/лист. Название фирмы, размер листа, НДС и доставка — не уточнены."))
wb.save(X)
