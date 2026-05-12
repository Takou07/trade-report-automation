import os
import re
import json
import pandas as pd
from datetime import datetime

# ─────────────────────────────────────────
# CONFIG
# ─────────────────────────────────────────
INPUT_DIR  = "data/extracted"
OUTPUT_DIR = "data/nlp"
os.makedirs(OUTPUT_DIR, exist_ok=True)

ENTREPRISES = [
    "Societe Generale", "Société Générale",
    "BNP Paribas", "AXA France",
    "TotalEnergies", "Airbus Group",
    "Renault SA", "Carrefour International",
    "Danone SA", "L'Oreal Group", "L'Oréal Group"
]

PAYS = [
    "France", "Allemagne", "Espagne", "Italie",
    "Royaume-Uni", "Maroc", "Cote d'Ivoire", "Côte d'Ivoire"
]

# ─────────────────────────────────────────
# FONCTIONS D'EXTRACTION
# ─────────────────────────────────────────

def classifier_document(text, filename):
    """Classifie le document selon son contenu ou son nom de fichier."""
    text_upper = text.upper()
    if "FACTURE" in text_upper or filename.startswith("FACTURE"):
        return "FACTURE"
    elif "LETTRE DE CREDIT" in text_upper or "LETTRE_DE_CREDIT" in filename:
        return "LETTRE_DE_CREDIT"
    elif "CONTRAT" in text_upper or filename.startswith("CONTRAT"):
        return "CONTRAT"
    return "INCONNU"


def extraire_reference(text):
    """Extrait la référence du document (REF-XXXXXX)."""
    patterns = [
        r"R[eé]f[eé]rence\s*(?:LC\s*)?:?\s*(REF-\d+)",
        r"(REF-\d{6})",
        r"Contrat\s*:?\s*(REF-\d+)"
    ]
    for pattern in patterns:
        match = re.search(pattern, text, re.IGNORECASE)
        if match:
            return match.group(1)
    return None


def extraire_dates(text):
    """Extrait toutes les dates au format DD/MM/YYYY."""
    pattern = r"\b(\d{2}/\d{2}/\d{4})\b"
    dates = re.findall(pattern, text)
    return dates if dates else []


def extraire_montant(text):
    """Extrait le montant principal du document."""
    patterns = [
        r"TOTAL\s*:\s*([\d\s,\.]+)\s*EUR",
        r"Montant\s+autoris[eé]\s*:\s*([\d\s,\.]+)\s*EUR",
        r"Valeur\s+totale\s+du\s+contrat\s*:\s*([\d\s,\.]+)\s*EUR",
        r"([\d]{1,3}(?:[,\s]\d{3})*(?:\.\d{2})?)\s*EUR"
    ]
    for pattern in patterns:
        match = re.search(pattern, text, re.IGNORECASE)
        if match:
            raw = match.group(1).replace(" ", "").replace(",", "")
            try:
                return float(raw)
            except:
                continue
    return None


def extraire_entreprises(text):
    """Extrait les entreprises mentionnées dans le texte."""
    found = []
    for entreprise in ENTREPRISES:
        if entreprise.lower() in text.lower():
            found.append(entreprise)
    return list(set(found))


def extraire_pays(text):
    """Extrait les pays mentionnés dans le texte."""
    found = []
    for pays in PAYS:
        if pays.lower() in text.lower():
            found.append(pays)
    return list(set(found))


def evaluer_qualite(reference, montant, dates, entreprises):
    """Calcule un score de qualité d'extraction (0-100)."""
    score = 0
    if reference:   score += 25
    if montant:     score += 35
    if dates:       score += 20
    if entreprises: score += 20
    return score


# ─────────────────────────────────────────
# TRAITEMENT DE TOUS LES FICHIERS TXT
# ─────────────────────────────────────────
txt_files = [f for f in os.listdir(INPUT_DIR) if f.endswith(".txt")]
records = []

print(f"Traitement NLP de {len(txt_files)} fichiers...\n")

for txt_file in sorted(txt_files):
    txt_path = os.path.join(INPUT_DIR, txt_file)

    with open(txt_path, "r", encoding="utf-8") as f:
        text = f.read()

    filename_pdf = txt_file.replace(".txt", ".pdf")

    # Extraction des entités
    doc_type    = classifier_document(text, filename_pdf)
    reference   = extraire_reference(text)
    dates       = extraire_dates(text)
    montant     = extraire_montant(text)
    entreprises = extraire_entreprises(text)
    pays        = extraire_pays(text)
    qualite     = evaluer_qualite(reference, montant, dates, entreprises)

    record = {
        "fichier"          : filename_pdf,
        "type_document"    : doc_type,
        "reference"        : reference,
        "date_principale"  : dates[0] if dates else None,
        "toutes_les_dates" : " | ".join(dates),
        "montant_eur"      : montant,
        "entreprises"      : " | ".join(entreprises),
        "pays"             : " | ".join(pays),
        "score_qualite"    : qualite,
        "nb_caracteres"    : len(text),
        "date_traitement"  : datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    }

    records.append(record)

    statut = "✅" if qualite >= 50 else "⚠️"
    print(f"  {statut} {filename_pdf} | Type: {doc_type} | Montant: {montant} | Qualité: {qualite}/100")

# ─────────────────────────────────────────
# EXPORT CSV
# ─────────────────────────────────────────
df = pd.DataFrame(records)
csv_path = os.path.join(OUTPUT_DIR, "documents_nlp.csv")
df.to_csv(csv_path, index=False, encoding="utf-8-sig")

# ─────────────────────────────────────────
# RAPPORT FINAL
# ─────────────────────────────────────────
print(f"\n{'='*55}")
print(f"RAPPORT NLP")
print(f"{'='*55}")
print(f"  Total documents traités  : {len(df)}")
print(f"  Types détectés           : {df['type_document'].value_counts().to_dict()}")
print(f"  Montants extraits        : {df['montant_eur'].notna().sum()}/{len(df)}")
print(f"  Références extraites     : {df['reference'].notna().sum()}/{len(df)}")
print(f"  Score qualité moyen      : {df['score_qualite'].mean():.1f}/100")
print(f"  📊 CSV exporté           : {csv_path}")