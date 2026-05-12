# Trade Report Automation Pipeline
>
> Automatisation du traitement de documents financiers bancaires via OCR, NLP et Power BI

![Python](https://img.shields.io/badge/Python-3.10+-blue)
![Tesseract](https://img.shields.io/badge/OCR-Tesseract%205.5-green)
![spaCy](https://img.shields.io/badge/NLP-Regex%20%2B%20spaCy-orange)
![Power BI](https://img.shields.io/badge/BI-Power%20BI-yellow)
![Status](https://img.shields.io/badge/Status-Complete-brightgreen)

---

## Contexte Métier

Dans les grandes institutions financières (banques, assurances, Trade Finance), les équipes opérationnelles traitent quotidiennement des centaines de documents hétérogènes : **factures commerciales**, **lettres de crédit documentaires**, **contrats de prestation**. Ces documents arrivent sous format PDF, souvent scannés, et nécessitent une extraction manuelle chronophage et source d'erreurs.

Ce projet simule et automatise ce pipeline de traitement documentaire de bout en bout, tel qu'il existe dans les pôles **Process Change Management (PCM)** ou **Contrôle Interne** de groupes comme Crédit Agricole CIB, BNP Paribas ou Société Générale.

**Problème résolu :**

| Sans automatisation | Avec ce pipeline |
|---|---|
| Saisie manuelle des documents | Extraction automatique via OCR |
| Aucune classification systématique | Classification NLP instantanée |
| Données dispersées dans des fichiers | CSV structurés consolidés |
| Reporting manuel hebdomadaire | Dashboards Power BI temps réel |
| Risque d'erreur humain élevé | Score de qualité automatique par document |

---

## Architecture du Pipeline

```
┌─────────────────────────────────────────────────────────────┐
│                   TRADE REPORT AUTOMATION                    │
├─────────────┬──────────────┬──────────────┬─────────────────┤
│   ÉTAPE 1   │   ÉTAPE 2    │   ÉTAPE 3    │    ÉTAPE 4      │
│  Génération │     OCR      │     NLP      │   Power BI      │
│  PDF fictifs│  Extraction  │  Extraction  │   Dashboard     │
│             │   de texte   │  d'entités   │   décisionnel   │
│  fpdf2      │  Tesseract   │  Regex +     │   5 tables      │
│  30 docs    │  pdf2image   │  spaCy       │   analytiques   │
└─────────────┴──────────────┴──────────────┴─────────────────┘
        │             │              │               │
        ▼             ▼              ▼               ▼
   raw_pdfs/      extracted/      nlp/           powerbi/
   30 PDFs        30 TXTs       documents      5 CSV prêts
                  + JSON        _nlp.csv       Power BI
```

---

## Stack Technique

| Couche | Technologie | Rôle |
|---|---|---|
| Génération | `fpdf2` | Création de documents PDF fictifs réalistes |
| OCR | `Tesseract 5.5` + `pdf2image` | Extraction de texte depuis les PDFs scannés |
| NLP | `Regex` + `spaCy` | Extraction d'entités, classification documentaire |
| Structuration | `Pandas` | Nettoyage, transformation, scoring qualité |
| Reporting | `Power BI Desktop` | Dashboards décisionnels multi-pages |
| Versionning | `Git` + `GitHub` | Suivi du code et documentation |

---

## Structure du Projet

```
trade-report-automation/
│
├── data/
│   ├── raw_pdfs/              # 30 PDFs générés (factures, contrats, lettres de crédit)
│   ├── extracted/             # Textes bruts extraits par OCR (.txt + JSON résumé)
│   ├── nlp/                   # CSV structuré après extraction NLP
│   └── powerbi/               # 5 tables analytiques prêtes pour Power BI
│
├── src/
│   ├── 01_generate_pdfs.py    # Génération de documents PDF fictifs réalistes
│   ├── 02_ocr_extraction.py   # OCR : PDF → texte brut via Tesseract
│   ├── 03_nlp_processing.py   # NLP : extraction d'entités + classification
│   └── 04_export_powerbi.py   # Structuration des tables analytiques Power BI
│
└── README.md
```

---

## Détail des Étapes

### Étape 1 — Génération de Documents PDF Fictifs

Simulation de 30 documents bancaires réalistes :

- **10 Factures commerciales** : émetteur, destinataire, montant, TVA, conditions de paiement
- **10 Lettres de crédit documentaires** : donneur d'ordre, bénéficiaire, montant autorisé, dates d'expiration
- **10 Contrats de prestation** : parties, durée, valeur totale, clauses juridiques

Les données sont aléatoires mais réalistes : entreprises françaises réelles (BNP Paribas, AXA, TotalEnergies...), montants bancaires entre 5K et 500K EUR, pays européens et africains.

```python
# Exemple de génération d'une facture
def generate_facture(pdf, index):
    emetteur    = random.choice(entreprises)
    destinataire = random.choice(entreprises)
    montant     = round(random.uniform(5000, 500000), 2)
    ...
```

---

### Étape 2 — OCR : Extraction de Texte

Chaque PDF est converti en image haute résolution (300 DPI) puis analysé par **Tesseract 5.5** pour en extraire le texte brut.

```python
def extract_text_from_pdf(pdf_path):
    images   = convert_from_path(pdf_path, dpi=300, poppler_path=POPPLER_PATH)
    full_text = ""
    for img in images:
        text = pytesseract.image_to_string(img, lang="eng")
        full_text += text + "\n"
    return full_text.strip()
```

**Résultats obtenus :**

- 30/30 documents traités avec succès
- Texte extrait sauvegardé en `.txt` + résumé JSON
- Traitement en batch automatisé

---

### Étape 3 — NLP : Extraction d'Entités & Classification

Le moteur NLP extrait automatiquement les informations clés de chaque document :

| Entité | Méthode | Exemple |
|---|---|---|
| **Référence** | Regex `REF-\d{6}` | `REF-531420` |
| **Dates** | Regex `DD/MM/YYYY` | `26/12/2024` |
| **Montant** | Regex multi-patterns | `465 822,85 EUR` |
| **Entreprises** | Matching dictionnaire | `Danone SA`, `Airbus Group` |
| **Pays** | Matching dictionnaire | `France`, `Côte d'Ivoire` |
| **Type document** | Classification par mots-clés | `FACTURE` / `CONTRAT` / `LETTRE_DE_CREDIT` |

Un **score de qualité** (0-100) est calculé automatiquement pour chaque document :

- +25 points si référence extraite
- +35 points si montant extrait
- +20 points si date extraite
- +20 points si entreprise identifiée

**Résultats obtenus :**

- Score qualité moyen : **100/100**
- Taux d'extraction des montants : **100%**
- Classification correcte : **100%**

---

### Étape 4 — Export Power BI

5 tables analytiques sont générées et prêtes à être connectées dans Power BI :

| Table | Granularité | Usage Dashboard |
|---|---|---|
| `01_vue_globale.csv` | 1 ligne / document | Vue d'ensemble + alertes |
| `02_volume_par_type.csv` | 1 ligne / type | Répartition volumétrique |
| `03_analyse_entreprises.csv` | 1 ligne / entreprise | Classement contreparties |
| `04_evolution_mensuelle.csv` | 1 ligne / mois / type | Tendances temporelles |
| `05_kpis.csv` | 1 ligne (KPIs agrégés) | Cartes KPI du dashboard |

**Système d'alertes financières automatique :**

```python
alerte = "CRITIQUE" if montant > 400 000 EUR
alerte = "ATTENTION" if montant > 200 000 EUR
alerte = "NORMAL"   sinon
```

---

## Résultats Clés

| Métrique | Valeur |
|---|---|
| Documents traités | 30 |
| Types de documents | 3 (Facture, Contrat, Lettre de crédit) |
| Taux d'extraction | 100% |
| Score qualité moyen | 100/100 |
| Montant total traité | ~7,5M EUR |
| Entreprises identifiées | 9 contreparties uniques |
| Alertes CRITIQUE détectées | 6 documents > 400K EUR |
| Tables Power BI générées | 5 |

---

## Installation & Lancement

### Prérequis

- Python 3.10+
- [Tesseract 5.5](https://github.com/UB-Mannheim/tesseract/wiki) installé sur Windows
- [Poppler pour Windows](https://github.com/oschwartz10612/poppler-windows/releases)
- Power BI Desktop (gratuit)

### Installation

```bash
# 1. Cloner le repo
git clone https://github.com/TON_USERNAME/trade-report-automation.git
cd trade-report-automation

# 2. Créer l'environnement virtuel
python -m venv venv
venv\Scripts\activate

# 3. Installer les dépendances
pip install fpdf2 pytesseract pdf2image pandas
```

### Configuration des chemins (Windows)

Dans `src/02_ocr_extraction.py`, adapter :

```python
pytesseract.pytesseract.tesseract_cmd = r"C:\Program Files\Tesseract-OCR\tesseract.exe"
POPPLER_PATH = r"C:\poppler-26.02.0\Library\bin"  # adapter selon ta version
```

### Lancement du pipeline complet

```bash
python src/01_generate_pdfs.py    # Génère 30 PDFs
python src/02_ocr_extraction.py   # OCR → 30 fichiers TXT
python src/03_nlp_processing.py   # NLP → documents_nlp.csv
python src/04_export_powerbi.py   # Export → 5 tables Power BI
```

---

## Concepts Démontrés

✅ **Pipeline de traitement documentaire de bout en bout** — de la génération au dashboard  
✅ **OCR** — extraction automatique de texte depuis des PDFs via Tesseract  
✅ **NLP** — extraction d'entités nommées (montants, dates, entreprises, pays)  
✅ **Classification documentaire** — FACTURE / CONTRAT / LETTRE_DE_CREDIT  
✅ **Data Quality** — scoring automatique de la qualité d'extraction  
✅ **Alerting financier** — détection automatique des transactions à risque  
✅ **Master Data Management** — réconciliation des entités avec un référentiel  
✅ **Reporting décisionnel** — tables structurées pour Power BI  
✅ **Automatisation batch** — traitement de masse sans intervention humaine  

---

## Pertinence Métier

Ce projet reproduit des cas d'usage réels rencontrés dans les pôles **Trade Finance**, **Contrôle Interne** et **Process Change Management** des grands groupes bancaires :

- **Crédit Agricole CIB** — automatisation des contrôles documentaires DGO/PCM
- **BNP Paribas** — traitement des lettres de crédit et documents d'import/export
- **Société Générale** — pilotage de l'activité via dashboards opérationnels

L'approche combine expertise technique (OCR, NLP, Python) et compréhension des enjeux métiers (conformité, qualité de données, pilotage du risque).

---

## Auteur

**Boris TAKOU KENNE**  
Étudiant ingénieur DATA & IA — ECE Paris  
[LinkedIn](https://linkedin.com/in/boris-takou-kenne) | [Portfolio](https://takoukenne.com)
