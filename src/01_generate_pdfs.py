import os
import random
from datetime import datetime, timedelta
from fpdf import FPDF

# ─────────────────────────────────────────
# CONFIG
# ─────────────────────────────────────────
OUTPUT_DIR = "data/raw_pdfs"
os.makedirs(OUTPUT_DIR, exist_ok=True)

# ─────────────────────────────────────────
# DONNÉES FICTIVES
# ─────────────────────────────────────────
entreprises = [
    "Société Générale", "BNP Paribas", "AXA France",
    "TotalEnergies", "Airbus Group", "Renault SA",
    "Carrefour International", "Danone SA", "L'Oréal Group"
]

pays = ["France", "Allemagne", "Espagne", "Italie", "Royaume-Uni", "Maroc", "Côte d'Ivoire"]

types_docs = ["FACTURE", "LETTRE_DE_CREDIT", "CONTRAT"]


def random_date():
    start = datetime(2024, 1, 1)
    delta = timedelta(days=random.randint(0, 365))
    return (start + delta).strftime("%d/%m/%Y")


def random_montant():
    return round(random.uniform(5000, 500000), 2)


def random_ref():
    return f"REF-{random.randint(100000, 999999)}"


# ─────────────────────────────────────────
# GÉNÉRATEURS DE DOCUMENTS
# ─────────────────────────────────────────

def generate_facture(pdf, index):
    emetteur = random.choice(entreprises)
    destinataire = random.choice([e for e in entreprises if e != emetteur])
    montant = random_montant()
    date = random_date()
    ref = random_ref()
    pays_dest = random.choice(pays)

    pdf.set_font("Arial", "B", 16)
    pdf.cell(0, 10, "FACTURE COMMERCIALE", ln=True, align="C")
    pdf.ln(5)

    pdf.set_font("Arial", "", 11)
    pdf.cell(0, 8, f"Référence : {ref}", ln=True)
    pdf.cell(0, 8, f"Date : {date}", ln=True)
    pdf.ln(5)

    pdf.set_font("Arial", "B", 11)
    pdf.cell(0, 8, "Émetteur :", ln=True)
    pdf.set_font("Arial", "", 11)
    pdf.cell(0, 8, f"  {emetteur}", ln=True)
    pdf.cell(0, 8, f"  Pays : France", ln=True)
    pdf.ln(3)

    pdf.set_font("Arial", "B", 11)
    pdf.cell(0, 8, "Destinataire :", ln=True)
    pdf.set_font("Arial", "", 11)
    pdf.cell(0, 8, f"  {destinataire}", ln=True)
    pdf.cell(0, 8, f"  Pays : {pays_dest}", ln=True)
    pdf.ln(5)

    pdf.set_font("Arial", "B", 11)
    pdf.cell(95, 8, "Description", border=1)
    pdf.cell(50, 8, "Quantité", border=1)
    pdf.cell(45, 8, "Montant (EUR)", border=1, ln=True)

    pdf.set_font("Arial", "", 11)
    pdf.cell(95, 8, "Prestation de services financiers", border=1)
    pdf.cell(50, 8, "1", border=1)
    pdf.cell(45, 8, f"{montant:,.2f}", border=1, ln=True)
    pdf.ln(5)

    pdf.set_font("Arial", "B", 12)
    pdf.cell(0, 10, f"TOTAL : {montant:,.2f} EUR", ln=True, align="R")
    pdf.ln(3)
    pdf.set_font("Arial", "I", 10)
    pdf.cell(0, 8, "Paiement sous 30 jours. Merci de votre confiance.", ln=True)


def generate_lettre_credit(pdf, index):
    emetteur = random.choice(entreprises)
    beneficiaire = random.choice([e for e in entreprises if e != emetteur])
    montant = random_montant()
    date = random_date()
    ref = random_ref()
    pays_dest = random.choice(pays)

    pdf.set_font("Arial", "B", 16)
    pdf.cell(0, 10, "LETTRE DE CRÉDIT DOCUMENTAIRE", ln=True, align="C")
    pdf.ln(5)

    pdf.set_font("Arial", "", 11)
    pdf.cell(0, 8, f"Référence LC : {ref}", ln=True)
    pdf.cell(0, 8, f"Date d'émission : {date}", ln=True)
    pdf.cell(0, 8, f"Date d'expiration : {random_date()}", ln=True)
    pdf.ln(5)

    pdf.set_font("Arial", "B", 11)
    pdf.cell(0, 8, "Donneur d'ordre :", ln=True)
    pdf.set_font("Arial", "", 11)
    pdf.cell(0, 8, f"  {emetteur} - France", ln=True)
    pdf.ln(3)

    pdf.set_font("Arial", "B", 11)
    pdf.cell(0, 8, "Bénéficiaire :", ln=True)
    pdf.set_font("Arial", "", 11)
    pdf.cell(0, 8, f"  {beneficiaire} - {pays_dest}", ln=True)
    pdf.ln(5)

    pdf.set_font("Arial", "B", 12)
    pdf.cell(0, 10, f"Montant autorisé : {montant:,.2f} EUR", ln=True)
    pdf.ln(3)

    pdf.set_font("Arial", "", 11)
    pdf.multi_cell(0, 8,
        "La présente lettre de crédit est émise conformément aux Règles et Usances "
        "Uniformes relatives aux Crédits Documentaires (RUU 600). Le paiement sera "
        "effectué contre présentation des documents requis dans les délais impartis."
    )


def generate_contrat(pdf, index):
    partie_a = random.choice(entreprises)
    partie_b = random.choice([e for e in entreprises if e != partie_a])
    montant = random_montant()
    date = random_date()
    ref = random_ref()
    duree = random.randint(6, 36)

    pdf.set_font("Arial", "B", 16)
    pdf.cell(0, 10, "CONTRAT DE PRESTATION DE SERVICES", ln=True, align="C")
    pdf.ln(5)

    pdf.set_font("Arial", "", 11)
    pdf.cell(0, 8, f"Référence contrat : {ref}", ln=True)
    pdf.cell(0, 8, f"Date de signature : {date}", ln=True)
    pdf.cell(0, 8, f"Durée : {duree} mois", ln=True)
    pdf.ln(5)

    pdf.set_font("Arial", "B", 11)
    pdf.cell(0, 8, "Partie A :", ln=True)
    pdf.set_font("Arial", "", 11)
    pdf.cell(0, 8, f"  {partie_a}", ln=True)
    pdf.ln(3)

    pdf.set_font("Arial", "B", 11)
    pdf.cell(0, 8, "Partie B :", ln=True)
    pdf.set_font("Arial", "", 11)
    pdf.cell(0, 8, f"  {partie_b}", ln=True)
    pdf.ln(5)

    pdf.set_font("Arial", "B", 12)
    pdf.cell(0, 10, f"Valeur totale du contrat : {montant:,.2f} EUR", ln=True)
    pdf.ln(3)

    pdf.set_font("Arial", "", 11)
    pdf.multi_cell(0, 8,
        "Les parties s'engagent à respecter les termes et conditions définis dans le "
        "présent contrat. Toute modification devra faire l'objet d'un avenant signé "
        "par les deux parties. Ce contrat est régi par le droit français."
    )


# ─────────────────────────────────────────
# GÉNÉRATION
# ─────────────────────────────────────────
generators = {
    "FACTURE": generate_facture,
    "LETTRE_DE_CREDIT": generate_lettre_credit,
    "CONTRAT": generate_contrat,
}

N_PAR_TYPE = 10  # 10 docs par type = 30 docs au total

print("Génération des documents PDF...\n")

for doc_type, generator_fn in generators.items():
    for i in range(1, N_PAR_TYPE + 1):
        pdf = FPDF()
        pdf.add_page()
        pdf.set_margins(20, 20, 20)
        generator_fn(pdf, i)

        filename = f"{doc_type}_{i:03d}.pdf"
        filepath = os.path.join(OUTPUT_DIR, filename)
        pdf.output(filepath)
        print(f"  ✅ Généré : {filename}")

print(f"\n✅ {N_PAR_TYPE * 3} documents générés dans '{OUTPUT_DIR}/'")