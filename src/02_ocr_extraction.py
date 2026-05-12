import os
import json
import pytesseract
from pdf2image import convert_from_path
from datetime import datetime

# ─────────────────────────────────────────
# CONFIG — chemins Windows
# ─────────────────────────────────────────
pytesseract.pytesseract.tesseract_cmd = r"C:\Program Files\Tesseract-OCR\tesseract.exe"
POPPLER_PATH = r"C:\poppler-26.02.0\Library\bin"

INPUT_DIR  = "data/raw_pdfs"
OUTPUT_DIR = "data/extracted"
os.makedirs(OUTPUT_DIR, exist_ok=True)

# ─────────────────────────────────────────
# FONCTION OCR
# ─────────────────────────────────────────
def extract_text_from_pdf(pdf_path):
    """Convertit un PDF en images puis extrait le texte via Tesseract."""
    images = convert_from_path(pdf_path, dpi=300, poppler_path=POPPLER_PATH)
    full_text = ""
    for img in images:
        text = pytesseract.image_to_string(img, lang="fra")
        full_text += text + "\n"
    return full_text.strip()


# ─────────────────────────────────────────
# TRAITEMENT DE TOUS LES PDFs
# ─────────────────────────────────────────
pdf_files = [f for f in os.listdir(INPUT_DIR) if f.endswith(".pdf")]
results = []

print(f"Traitement de {len(pdf_files)} fichiers PDF...\n")

for pdf_file in sorted(pdf_files):
    pdf_path = os.path.join(INPUT_DIR, pdf_file)

    # Déterminer le type de document depuis le nom du fichier
    if pdf_file.startswith("FACTURE"):
        doc_type = "FACTURE"
    elif pdf_file.startswith("LETTRE"):
        doc_type = "LETTRE_DE_CREDIT"
    elif pdf_file.startswith("CONTRAT"):
        doc_type = "CONTRAT"
    else:
        doc_type = "INCONNU"

    try:
        text = extract_text_from_pdf(pdf_path)

        result = {
            "fichier"        : pdf_file,
            "type_document"  : doc_type,
            "texte_extrait"  : text,
            "nb_caracteres"  : len(text),
            "date_extraction": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "statut"         : "OK"
        }

        # Sauvegarder le texte brut dans un fichier .txt
        txt_filename = pdf_file.replace(".pdf", ".txt")
        txt_path = os.path.join(OUTPUT_DIR, txt_filename)
        with open(txt_path, "w", encoding="utf-8") as f:
            f.write(text)

        print(f"  ✅ {pdf_file} → {len(text)} caractères extraits")

    except Exception as e:
        result = {
            "fichier"        : pdf_file,
            "type_document"  : doc_type,
            "texte_extrait"  : "",
            "nb_caracteres"  : 0,
            "date_extraction": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "statut"         : f"ERREUR: {str(e)}"
        }
        print(f"  ❌ {pdf_file} → Erreur : {e}")

    results.append(result)

# ─────────────────────────────────────────
# SAUVEGARDE DU RÉSUMÉ EN JSON
# ─────────────────────────────────────────
summary_path = os.path.join(OUTPUT_DIR, "extraction_summary.json")
with open(summary_path, "w", encoding="utf-8") as f:
    json.dump(results, f, ensure_ascii=False, indent=2)

# ─────────────────────────────────────────
# RAPPORT FINAL
# ─────────────────────────────────────────
ok    = sum(1 for r in results if r["statut"] == "OK")
error = sum(1 for r in results if r["statut"] != "OK")

print(f"\n{'='*50}")
print(f"RAPPORT OCR")
print(f"{'='*50}")
print(f"  Total fichiers traités : {len(results)}")
print(f"  ✅ Succès              : {ok}")
print(f"  ❌ Erreurs             : {error}")
print(f"  📁 Textes sauvegardés  : data/extracted/")
print(f"  📊 Résumé JSON         : {summary_path}")