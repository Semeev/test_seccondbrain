import sys, json
from docx import Document
from docx.shared import Pt, Cm
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn

src, out, cfg = sys.argv[1], sys.argv[2], json.load(open(sys.argv[3], encoding="utf-8"))
# cfg: {"nomer": "03/19-26", "komu": ["Директору ...", "ФИО"], "predmet": "дверей на объект ...", "srok": "40 (сорока)"}
d = Document(src)
for p in d.paragraphs[1:]:
    p._element.getparent().remove(p._element)

def para(after=12, align=None):
    p = d.add_paragraph(); p.paragraph_format.space_after = Pt(after)
    p.paragraph_format.space_before = Pt(0)
    if align is not None: p.alignment = align
    return p

def run(p, text, bold=False, size=12):
    r = p.add_run(text); r.bold = bold; r.font.size = Pt(size)
    r.font.name = "Times New Roman"; r._element.rPr.rFonts.set(qn("w:eastAsia"), "Times New Roman")
    return r

def lines(p, items):
    for i, (t, b) in enumerate(items):
        if i: run(p, "").add_break()
        run(p, t, b)

p = para(); run(p, "Исх. № " + cfg["nomer"], True)
p = para(); lines(p, [("Кому:", True)] + [(x, False) for x in cfg["komu"]])
p = para(18); lines(p, [("От:", True), ("СП ООО «FM MUHENDISLIK INSAAT»", False)])
p = para(18, WD_ALIGN_PARAGRAPH.CENTER); run(p, "ГАРАНТИЙНОЕ ПИСЬМО", True, 14)

body = [
 "Настоящим СП ООО «FM MUHENDISLIK INSAAT» в лице директора Polat Ferit, действующего на основании Устава, "
 "гарантирует поставку " + cfg["predmet"] + " Поставка будет осуществлена "
 "в течение " + cfg["srok"] + " банковских дней с момента поступления оплаты.",
 "При нарушении срока поставки СП ООО «FM MUHENDISLIK INSAAT» несёт ответственность в соответствии с условиями договора "
 "и законодательством Республики Узбекистан.",
]
if not cfg.get("otvetstvennost", True):  # пункт о нарушении срока поставки
    body = body[:1]
for t in body:
    p = para(6, WD_ALIGN_PARAGRAPH.JUSTIFY); p.paragraph_format.first_line_indent = Cm(1.25)
    run(p, t)
para(36)

t = d.add_table(rows=1, cols=3); t.alignment = WD_TABLE_ALIGNMENT.CENTER
for i, (txt, al, w) in enumerate([("Директор", WD_ALIGN_PARAGRAPH.LEFT, 6.5),
                                  ("________________", WD_ALIGN_PARAGRAPH.CENTER, 5),
                                  ("Polat Ferit", WD_ALIGN_PARAGRAPH.RIGHT, 5.5)]):
    c = t.rows[0].cells[i]; c.width = Cm(w)
    c.paragraphs[0].alignment = al; run(c.paragraphs[0], txt, True)
p = para(0); p.paragraph_format.space_before = Pt(8); p.paragraph_format.left_indent = Cm(7.5)
run(p, "М.П.")
d.save(out)
