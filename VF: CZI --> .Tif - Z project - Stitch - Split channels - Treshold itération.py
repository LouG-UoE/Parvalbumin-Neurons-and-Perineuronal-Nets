# This script processes all .czi image files in a folder by splitting them into individual channels, performing a Z-projection if needed, and applying a high-intensity threshold to keep only the brightest 3% of pixels. It then saves each processed channel as a .tif file, placing PNN images and neuron images into separate output folders. Overall, it automates channel extraction, thresholding, and export for large batches of microscopy files.

import czifile
import tifffile as tiff
import numpy as np
import os
import glob

# --- Dossiers ---
input_dir = '/Users/nath/Desktop/CZI bruts'
neurones_dir = '/Users/nath/Desktop/Neuones tif Z project stitch treshold'
pnn_dir = '/Users/nath/Desktop/PNN tif Z project stitch treshold'

# Créer les dossiers de sortie s'ils n'existent pas
os.makedirs(neurones_dir, exist_ok=True)
os.makedirs(pnn_dir, exist_ok=True)

# --- Récupérer tous les fichiers CZI ---
czi_files = glob.glob(os.path.join(input_dir, '*.czi'))

print(f"Fichiers trouvés : {czi_files}")

# --- Boucle sur chaque fichier .czi ---
for czi_path in czi_files:

    print(f"\n=== Traitement du fichier : {czi_path} ===")

    # Extraire nom propre
    basename = os.path.basename(czi_path).replace('.czi', '').replace('/', '_')

    # Charger image
    with czifile.CziFile(czi_path) as czi:
        img = czi.asarray()
        axes = czi.axes

    print("Axes :", axes)
    print("Shape :", img.shape)

    # Indices axes
    c_index = axes.find('C')
    z_index = axes.find('Z')
    y_index = axes.find('Y')
    x_index = axes.find('X')

    if y_index == -1 or x_index == -1:
        raise ValueError("Axes Y et X non trouvés dans ce fichier.")

    # Fonction utilitaire
    def extract_slice(img, axes, c_idx=None):
        slicer = [0] * img.ndim
        if c_idx is not None:
            slicer[c_idx] = slice(None)
        for idx in [y_index, x_index, z_index]:
            if idx != -1:
                slicer[idx] = slice(None)
        return img[tuple(slicer)]

    # --- Séparer les channels ---
    if c_index != -1:
        for i in range(img.shape[c_index]):

            # Extraire channel i
            slicer = [0] * img.ndim
            slicer[c_index] = i
            for idx in [y_index, x_index, z_index]:
                if idx != -1:
                    slicer[idx] = slice(None)

            channel_img = img[tuple(slicer)]

            # --- Projection Z si nécessaire ---
            new_axes = ''.join([a for j, a in enumerate(axes) if slicer[j] == slice(None)])
            if 'Z' in new_axes:
                z_axis_new = new_axes.find('Z')
                channel_img = np.max(channel_img, axis=z_axis_new)

            # --- LOW THRESHOLD : garder 3 % les plus lumineux ---
            threshold_value = np.percentile(channel_img, 97)
            channel_img_thresh = np.where(channel_img >= threshold_value, channel_img, 0)

            # --- Enregistrement avec inversion des dossiers ---
            if i == 0:
                # Channel 0 -> PNN
                save_path = os.path.join(pnn_dir, f"PNN_{basename}.tif")
            elif i == 1:
                # Channel 1 -> Neurones
                save_path = os.path.join(neurones_dir, f"Neurones_{basename}.tif")
            else:
                save_path = f'/Users/nath/Desktop/channel_{i + 1}.tif'

            tiff.imwrite(save_path, channel_img_thresh.astype(np.uint16))

    else:
        # Cas improbable sans channels
        channel_img = extract_slice(img, axes)
        if 'Z' in axes:
            channel_img = np.max(channel_img, axis=axes.find('Z'))

        threshold_value = np.percentile(channel_img, 97)
        channel_img_thresh = np.where(channel_img >= threshold_value, channel_img, 0)

        save_path = os.path.join(neurones_dir, f"Neurones_{basename}.tif")
        tiff.imwrite(save_path, channel_img_thresh.astype(np.uint16))

    print(f"✔ Terminé pour : {basename}")

print("\n=== Tous les fichiers ont été traités ===")