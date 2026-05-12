import os
import pandas as pd
from datetime import datetime

# ─────────────────────────────────────────
# CONFIG
# ─────────────────────────────────────────
INPUT_CSV  = "data/nlp/documents_nlp.csv"
OUTPUT_DIR = "data/powerbi"
os.makedirs(OUTPUT_DIR, exist_ok=True)

# ─────────────────────────────────────────
# CHARGEMENT
# ─────────────────────────────────────────
df = pd.read_csv(INPUT_CSV, encoding="utf-8-sig")
df["date_principale"] = pd.to_datetime(df["date_principale"], format="%d/%m/%Y", errors="coerce")
df["montant_eur"]     = pd.to_numeric(df["montant_eur"], errors="coerce")

print(f"✅ {len(df)} documents chargés\n")

# ─────────────────────────────────────────
# TABLE 1 — VUE GLOBALE DES DOCUMENTS
# ─────────────────────────────────────────
table_documents = df[[
    "fichier", "type_document", "reference",
    "date_principale", "montant_eur",
    "entreprises", "pays", "score_qualite"
]].copy()

table_documents["mois"]    = table_documents["date_principale"].dt.to_period("M").astype(str)
table_documents["trimestre"] = table_documents["date_principale"].dt.to_period("Q").astype(str)
table_documents["alerte"]  = table_documents["montant_eur"].apply(
    lambda x: "CRITIQUE" if x > 400000 else ("ATTENTION" if x > 200000 else "NORMAL")
)

path1 = os.path.join(OUTPUT_DIR, "01_vue_globale.csv")
table_documents.to_csv(path1, index=False, encoding="utf-8-sig")
print(f"✅ Table 1 exportée : {path1}")

# ─────────────────────────────────────────
# TABLE 2 — VOLUME ET MONTANTS PAR TYPE
# ─────────────────────────────────────────
table_type = df.groupby("type_document").agg(
    nb_documents  = ("fichier", "count"),
    montant_total = ("montant_eur", "sum"),
    montant_moyen = ("montant_eur", "mean"),
    montant_max   = ("montant_eur", "max"),
    montant_min   = ("montant_eur", "min"),
).reset_index().round(2)

table_type["part_volume_pct"] = (table_type["nb_documents"] / table_type["nb_documents"].sum() * 100).round(1)
table_type["part_montant_pct"] = (table_type["montant_total"] / table_type["montant_total"].sum() * 100).round(1)

path2 = os.path.join(OUTPUT_DIR, "02_volume_par_type.csv")
table_type.to_csv(path2, index=False, encoding="utf-8-sig")
print(f"✅ Table 2 exportée : {path2}")

# ─────────────────────────────────────────
# TABLE 3 — ANALYSE PAR ENTREPRISE
# ─────────────────────────────────────────
rows = []
for _, row in df.iterrows():
    if pd.notna(row["entreprises"]) and row["entreprises"] != "":
        for entreprise in row["entreprises"].split(" | "):
            entreprise = entreprise.strip()
            if entreprise:
                rows.append({
                    "entreprise"    : entreprise,
                    "type_document" : row["type_document"],
                    "montant_eur"   : row["montant_eur"],
                    "date"          : row["date_principale"],
                    "reference"     : row["reference"]
                })

df_entreprises = pd.DataFrame(rows)

table_entreprise = df_entreprises.groupby("entreprise").agg(
    nb_documents  = ("reference", "count"),
    montant_total = ("montant_eur", "sum"),
    montant_moyen = ("montant_eur", "mean"),
).reset_index().round(2).sort_values("montant_total", ascending=False)

path3 = os.path.join(OUTPUT_DIR, "03_analyse_entreprises.csv")
table_entreprise.to_csv(path3, index=False, encoding="utf-8-sig")
print(f"✅ Table 3 exportée : {path3}")

# ─────────────────────────────────────────
# TABLE 4 — EVOLUTION MENSUELLE
# ─────────────────────────────────────────
df["mois"] = df["date_principale"].dt.to_period("M").astype(str)

table_mensuelle = df.groupby(["mois", "type_document"]).agg(
    nb_documents  = ("fichier", "count"),
    montant_total = ("montant_eur", "sum"),
).reset_index().round(2).sort_values("mois")

path4 = os.path.join(OUTPUT_DIR, "04_evolution_mensuelle.csv")
table_mensuelle.to_csv(path4, index=False, encoding="utf-8-sig")
print(f"✅ Table 4 exportée : {path4}")

# ─────────────────────────────────────────
# TABLE 5 — KPIs OPÉRATIONNELS (pour carte KPI Power BI)
# ─────────────────────────────────────────
kpis = {
    "total_documents"      : len(df),
    "montant_total_eur"    : round(df["montant_eur"].sum(), 2),
    "montant_moyen_eur"    : round(df["montant_eur"].mean(), 2),
    "montant_max_eur"      : round(df["montant_eur"].max(), 2),
    "nb_alertes_critique"  : int((table_documents["alerte"] == "CRITIQUE").sum()),
    "nb_alertes_attention" : int((table_documents["alerte"] == "ATTENTION").sum()),
    "nb_alertes_normal"    : int((table_documents["alerte"] == "NORMAL").sum()),
    "score_qualite_moyen"  : round(df["score_qualite"].mean(), 1),
    "taux_extraction_pct"  : round(df["montant_eur"].notna().sum() / len(df) * 100, 1),
    "nb_entreprises_uniques": df_entreprises["entreprise"].nunique(),
    "periode_debut"        : str(df["date_principale"].min().date()),
    "periode_fin"          : str(df["date_principale"].max().date()),
    "date_generation"      : datetime.now().strftime("%Y-%m-%d %H:%M:%S")
}

df_kpis = pd.DataFrame([kpis])
path5 = os.path.join(OUTPUT_DIR, "05_kpis.csv")
df_kpis.to_csv(path5, index=False, encoding="utf-8-sig")
print(f"✅ Table 5 exportée : {path5}")

# ─────────────────────────────────────────
# RAPPORT FINAL
# ─────────────────────────────────────────
print(f"\n{'='*55}")
print(f"RAPPORT EXPORT POWER BI")
print(f"{'='*55}")
print(f"  📄 Documents total       : {kpis['total_documents']}")
print(f"  💶 Montant total         : {kpis['montant_total_eur']:,.2f} EUR")
print(f"  💶 Montant moyen         : {kpis['montant_moyen_eur']:,.2f} EUR")
print(f"  🚨 Alertes CRITIQUE      : {kpis['nb_alertes_critique']}")
print(f"  ⚠️  Alertes ATTENTION     : {kpis['nb_alertes_attention']}")
print(f"  ✅ Statut NORMAL         : {kpis['nb_alertes_normal']}")
print(f"  🏢 Entreprises uniques   : {kpis['nb_entreprises_uniques']}")
print(f"  📊 Taux extraction       : {kpis['taux_extraction_pct']}%")
print(f"  📁 Fichiers Power BI     : {OUTPUT_DIR}/")