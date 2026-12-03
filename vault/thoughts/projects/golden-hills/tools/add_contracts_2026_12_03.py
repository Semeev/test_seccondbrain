"""Договоры 03.12.2026: № 616 RMB METWOOD (ОСБ 18 мм) и № 258 ENERGOMER INVEST (спецодежда, менеджер Али).
«ОСБ листы — Кахрамон» = RMB METWOOD (директор Xakimov Kaxramon): карточка переименована в название компании."""
import json, os, sys
sys.path.insert(0, os.path.dirname(__file__))
from openpyxl import load_workbook
from wbtools import ensure_v2, ensure_v3, add_positions, upsert_supplier
X = sys.argv[1]
OLD, NEW = "ОСБ листы — Кахрамон", "RMB METWOOD"
wb = load_workbook(X); ensure_v2(wb); ensure_v3(wb)
j, sup = wb["Журнал цен"], wb["Поставщики"]
for r in range(2, sup.max_row + 1):
    if sup[f"A{r}"].value == OLD:
        sup[f"A{r}"] = NEW
        sup[f"I{r}"] = f"В звонке 03.12.2026 — «ОСБ листы — Кахрамон». {sup[f'I{r}'].value or ''}".strip()
n = 0
for r in range(2, j.max_row + 1):
    if j[f"E{r}"].value == OLD:
        j[f"E{r}"] = NEW; n += 1
print("строк журнала переименовано:", n)
upsert_supplier(wb, NEW, cats="Листовые материалы: ОСБ, ЛДСП, ДСП и др.",
    addr="г. Ташкент, Алмазарский р-н, Miskin MFY, ул. Shiroq, 136",
    phone="+998 97 005 13 13 (из договора)", works="Да", contact="Кахрамон (Xakimov Kaxramon Kasimxanovich, директор)",
    terms="Договор № 616 от 03.12.2026: 100% предоплата в течение 3 банковских дней; поставка 3 календарных дня, с доставкой; цена держится 3 дня",
    comment="«RMB METWOOD» MCHJ, ИНН 311043620, ОКЭД 46730, р/с 20208000605740837001 в АО «Национальный банк ВЭД» (головной офис), МФО 00450. Специализация — листовые материалы (ОСБ, ЛДСП и др.). Договор № 616 от 03.12.2026: OSB-3 влагостойкая 18×2500×1250, 33 листа (103,125 м²) — 8,7 млн с НДС (264 тыс./лист, 84,5 тыс./м²)")
print("позиций добавлено:", add_positions(wb, [
    ("Спецодежда и СИЗ", "Форма охраны (зимняя)", "шт", "Форма для охраны", "11. Спецодежда и СИЗ", "Ежемесячно"),
]))
upsert_supplier(wb, "ENERGOMER INVEST", works="Да",
    comment="Договор № 258 от 03.12.2026 на 10,7 млн с НДС, с доставкой: форма 5 шт × 415 тыс., форма охраны 4 × 535 тыс., демисезонная форма 4 × 280 тыс., обувь 19 пар × 280 тыс.; р/с 20208000200243723001 в «Узсаноаткурилишбанк», МФО 00440, ОКЭД 46520")
wb.save(X)
p = os.path.join(os.path.dirname(os.path.abspath(X)), "данные", "сопоставление.json")
m = json.load(open(p, encoding="utf-8")); m["suppliers"]["*|" + OLD] = NEW; m["suppliers"]["*|Кахрамон"] = NEW
json.dump(m, open(p, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
