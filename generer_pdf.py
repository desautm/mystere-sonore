"""Crée deux documents au format lettre."""
import argparse
import json
from pathlib import Path
import qrcode
from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.pagesizes import letter

ROOT = Path(__file__).resolve().parent
parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("--url", default="https://desautm.github.io/mystere-sonore/")
url = parser.parse_args().url
data = json.loads((ROOT / "sons.json").read_text(encoding="utf-8-sig"))
n = len(data if isinstance(data, list) else data["sons"])
green = "#183d32"


def header(c):
    c.setFillColor(green)
    c.rect(0, 664, 612, 128, fill=1, stroke=0)
    c.setFillColor("#f7f4ec")
    c.setFont("Times-Bold", 36)
    c.drawCentredString(306, 726, "Mystère sonore")
    c.setFillColor("#e8bb77")
    c.setFont("Helvetica-Bold", 15)
    c.drawCentredString(306, 693, "ÉDITION DES FÊTES")
    c.setFillColor(green)
    c.setStrokeColor(green)


sheet = Canvas(str(ROOT / "feuille-de-reponses.pdf"), pagesize=letter)
for offset in range(0, n, 18):
    header(sheet)
    sheet.setFont("Helvetica-Bold", 14)
    sheet.drawString(42, 618, "Équipe")
    sheet.line(100, 616, 380, 616)
    sheet.drawString(400, 618, f"Résultat  ______ / {n}")
    sheet.setFont("Helvetica", 12)
    sheet.drawString(42, 580, "Inscrivez la provenance de chaque son à côté de son numéro.")
    for i in range(offset, min(n, offset+18)):
        y = 539 - (i-offset)*28
        sheet.drawString(42, y, f"{i+1:02}")
        sheet.line(80, y-2, 570, y-2)
    sheet.drawCentredString(306, 32, f"Page {offset//18+1} sur {(n+17)//18}")
    sheet.showPage()
sheet.save()

poster = Canvas(str(ROOT / "code-qr-jeu.pdf"), pagesize=letter)
header(poster)
poster.setFont("Helvetica-Bold", 21)
poster.drawCentredString(306, 595, "Scannez le code pour jouer")
qr = qrcode.QRCode(border=4)
qr.add_data(url)
matrix = qr.get_matrix()
size = 390 / len(matrix)
for row, cells in enumerate(matrix):
    for col, dark in enumerate(cells):
        if dark:
            poster.rect(111+col*size, 567-(row+1)*size, size+.1, size+.1, fill=1, stroke=0)
poster.setFont("Helvetica", min(14, 510/poster.stringWidth(url, "Helvetica", 1)))
poster.drawCentredString(306, 150, url)
poster.setFont("Times-Bold", 22)
poster.drawCentredString(306, 85, f"{n} son{'s' if n != 1 else ''} à identifier en famille")
poster.save()
