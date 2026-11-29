"""PDF mit der Ebene: Verdikt, Differenzmenge bzw. Permutationen und alle Blöcke (fpdf2, Kernschrift; nur Latin-1)."""
from fpdf import FPDF


def latin1(text):
    """Zeichen, die die Kernschrift nicht kennt, durch lesbare Ersatzschreibweisen ersetzen."""
    for alt, neu in (("∞", "oo"), ("–", "-"), ("„", '"'), ("“", '"'), ("€", "EUR"), ("→", "->"), ("≡", "="),
                     ("≠", "!="), ("…", "..."), ("−", "-")):
        text = text.replace(alt, neu)
    return text.encode("latin-1", "replace").decode("latin-1")


def erstelle_pdf(titel, verdikt, kopfzeilen, bloecke, blockwort="Gerade"):
    pdf = FPDF()
    pdf.set_auto_page_break(True, margin=15)
    pdf.add_page()
    pdf.set_font("Helvetica", "B", 15)
    pdf.multi_cell(0, 8, latin1(titel), new_x="LMARGIN", new_y="NEXT")
    pdf.set_font("Helvetica", "", 10)
    pdf.multi_cell(0, 6, latin1(verdikt.replace("**", "")), new_x="LMARGIN", new_y="NEXT")
    for zeile in kopfzeilen:
        pdf.multi_cell(0, 6, latin1(zeile), new_x="LMARGIN", new_y="NEXT")
    pdf.ln(2)
    pdf.set_font("Helvetica", "", 8)
    for j, block in enumerate(bloecke):
        pdf.multi_cell(0, 4, latin1(f"{blockwort} {j}: " + " ".join(str(p) for p in block)), new_x="LMARGIN", new_y="NEXT")
    return bytes(pdf.output())
