"""Génère knowledge_base/diagramme_concepts.pdf : hiérarchie de concepts DL."""
from reportlab.pdfgen import canvas
from reportlab.lib.colors import HexColor

ROOT_COLOR = HexColor("#1f2937")
CAT_COLOR = HexColor("#2563eb")
LEAF_COLOR = HexColor("#93c5fd")
LINE_COLOR = HexColor("#9ca3af")
TEXT_DARK = HexColor("#111827")
TEXT_LIGHT = HexColor("#ffffff")

categories = [
    ("Acteur", ["Citoyen", "AgentPublic", "Promoteur", "Notaire"]),
    ("Parcelle", ["ParcelleUrbaine", "ParcelleRurale"]),
    ("Affectation", ["Attribution", "Revente", "Heritage"]),
    ("Dossier", ["DossierActif", "DossierSuspect"]),
    ("LienSocial", ["Familial", "Professionnel", "Financier"]),
]

LEAF_GAP = 10
CAT_GAP = 36
MARGIN = 40
LEAF_H, CAT_H, ROOT_H = 28, 32, 30

group_widths = []
for cat_name, leaves in categories:
    leaf_widths = [max(72, len(leaf) * 6.4 + 18) for leaf in leaves]
    group_w = sum(leaf_widths) + LEAF_GAP * (len(leaves) - 1)
    group_widths.append((cat_name, leaves, leaf_widths, group_w))

total_w = sum(g[3] for g in group_widths) + CAT_GAP * (len(group_widths) - 1)
PAGE_W = total_w + 2 * MARGIN
PAGE_H = 360

c = canvas.Canvas("diagramme_concepts.pdf", pagesize=(PAGE_W, PAGE_H))


def box(cx, cy, w, h, label, fill, text_color=TEXT_LIGHT, font_size=9):
    x, y = cx - w / 2, cy - h / 2
    c.setFillColor(fill)
    c.setStrokeColor(LINE_COLOR)
    c.roundRect(x, y, w, h, 4, fill=1, stroke=1)
    c.setFillColor(text_color)
    c.setFont("Helvetica-Bold", font_size)
    c.drawCentredString(cx, cy - font_size / 3, label)


def link(x1, y1, x2, y2):
    c.setStrokeColor(LINE_COLOR)
    c.setLineWidth(1)
    c.line(x1, y1, x2, y2)


c.setFillColor(TEXT_DARK)
c.setFont("Helvetica-Bold", 15)
c.drawCentredString(PAGE_W / 2, PAGE_H - 28, "LandGuard AI — Hiérarchie des concepts (TBox)")

root_y = PAGE_H - 65
cat_y = PAGE_H - 130
leaf_y = PAGE_H - 190

box(PAGE_W / 2, root_y, 100, ROOT_H, "Domaine Foncier", ROOT_COLOR, font_size=10)

x_cursor = MARGIN
for cat_name, leaves, leaf_widths, group_w in group_widths:
    cat_cx = x_cursor + group_w / 2
    box(cat_cx, cat_y, max(110, len(cat_name) * 7 + 20), CAT_H, cat_name, CAT_COLOR, font_size=10)
    link(PAGE_W / 2, root_y - ROOT_H / 2, cat_cx, cat_y + CAT_H / 2)

    leaf_x = x_cursor
    for leaf, w in zip(leaves, leaf_widths):
        leaf_cx = leaf_x + w / 2
        box(leaf_cx, leaf_y, w, LEAF_H, leaf, LEAF_COLOR, text_color=TEXT_DARK, font_size=8.5)
        link(cat_cx, cat_y - CAT_H / 2, leaf_cx, leaf_y + LEAF_H / 2)
        leaf_x += w + LEAF_GAP

    x_cursor += group_w + CAT_GAP

c.setFillColor(TEXT_DARK)
c.setFont("Helvetica-Bold", 10)
c.drawString(MARGIN, leaf_y - 45, "Rôles principaux :")
c.setFont("Helvetica", 8.5)
roles_line1 = "possede(Acteur,Parcelle)  •  traite(AgentPublic,Dossier)  •  beneficiaire(Acteur,Affectation)  •  lienFamilial(Acteur,Acteur)"
roles_line2 = "vendA(Acteur,Acteur)  •  partageTelephone(Acteur,Acteur)  •  partageAdresse(Acteur,Acteur)  •  concerne(Dossier,Acteur)"
c.drawString(MARGIN, leaf_y - 62, roles_line1)
c.drawString(MARGIN, leaf_y - 76, roles_line2)

c.setFont("Helvetica-Oblique", 7.5)
c.setFillColor(HexColor("#6b7280"))
c.drawString(MARGIN, 18, "Master 1 Informatique — Projet LandGuard Neuro-Symbolic AI — Partie 1 : Logique de Description")

c.save()
print(f"PDF généré. Taille page: {PAGE_W:.0f}x{PAGE_H:.0f}pt")
