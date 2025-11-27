# This script automatically scans a folder containing paired mask files (C=0 for PNNs and C=1 for neurons), matches them by filename, and computes how many neurons are surrounded by PNN signal. For each valid pair, it loads the masks, checks colocalization by label, calculates the percentage of PV neurons wrapped by PNNs, and logs the results. Finally, it saves all quantified data into an Excel file for downstream analysis.

import numpy as np
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
import os
from openpyxl import Workbook, load_workbook

# -------------------------------------
# Dossiers d'entrée / sortie
# -------------------------------------
input_folder = '/Users/nath/Desktop/Masques bruts'
output_folder = '/Users/nath/Desktop/Proportions PV entourés'
os.makedirs(output_folder, exist_ok=True)

excel_path = os.path.join(output_folder, 'resultats_PNN_neurones.xlsx')

# -------------------------------------
# Préparer Excel : créer si n'existe pas
# -------------------------------------
if not os.path.exists(excel_path):
    wb = Workbook()
    ws = wb.active
    ws.title = "Résultats"
    ws.append(["Nom base", "Nb neurones", "Nb coloc", "Pourcentage (%)"])
    wb.save(excel_path)

wb = load_workbook(excel_path)
ws = wb.active

# -------------------------------------
# Parcourir tous les fichiers du dossier
# -------------------------------------
files = [f for f in os.listdir(input_folder) if f.endswith(".npy")]

ignored_files = []
pairs = {}

# --- Identifier les fichiers C=0 et C=1 ---
for f in files:

    if "C=0" in f:
        base = f.replace("C=0", "")
        pairs.setdefault(base, {})["C0"] = f

    elif "C=1" in f:
        base = f.replace("C=1", "")
        pairs.setdefault(base, {})["C1"] = f

    else:
        ignored_files.append(f)

# Affiche les fichiers ignorés
if len(ignored_files) > 0:
    print("\n❌ Fichiers ignorés (pas de C=0 ou C=1) :")
    for f in ignored_files:
        print("   -", f)

print("\n🔍 Paires trouvées :")
for base,p in pairs.items():
    print(base, ":", p)

# -------------------------------------
# TRAITEMENT DE CHAQUE PAIRE
# -------------------------------------
for base_name, p in pairs.items():

    if "C0" not in p or "C1" not in p:
        print(f"\n⚠️ Paire incomplète ignorée : {base_name}")
        continue

    file_C0 = os.path.join(input_folder, p["C0"])   # PNN
    file_C1 = os.path.join(input_folder, p["C1"])   # Neurones

    print(f"\n➡️ Traitement : {base_name}")

    # Charger les masques
    mask_C1 = np.load(file_C0, allow_pickle=True).item()['masks']  # PNN
    mask_C2 = np.load(file_C1, allow_pickle=True).item()['masks']  # neurones

    # Vérifier compatibilité
    if mask_C1.shape != mask_C2.shape:
        print(f"❌ Taille incompatible entre {p['C0']} et {p['C1']} — ignoré")
        continue

    # Binarisation
    mask_C1_bin = mask_C1 > 0
    mask_C2_bin = mask_C2 > 0

    # --- Compter neurones (labels uniques) ---
    unique_neurons = np.unique(mask_C2)
    unique_neurons = unique_neurons[unique_neurons != 0]
    nb_neurones = len(unique_neurons)

    # --- Compter colocalisation ---
    nb_coloc = 0
    for label in unique_neurons:
        neuron_mask = (mask_C2 == label)
        if np.any(neuron_mask & mask_C1_bin):
            nb_coloc += 1

    # Pourcentage
    pourcentage = (nb_coloc / nb_neurones) * 100 if nb_neurones > 0 else 0

    print(f"   Neurones : {nb_neurones}")
    print(f"   Coloc    : {nb_coloc}")
    print(f"   %        : {pourcentage:.2f}%")

    # -------------------------------------
    # Sauvegarde dans Excel
    # -------------------------------------
    ws.append([base_name, nb_neurones, nb_coloc, round(pourcentage, 2)])
    wb.save(excel_path)

print("\n✅ Analyse terminée.")
print(f"📁 Résultats Excel disponibles dans : {excel_path}")