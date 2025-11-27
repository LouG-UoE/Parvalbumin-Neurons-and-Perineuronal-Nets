import subprocess
from pathlib import Path
from tqdm import tqdm   # pip install tqdm
import shutil

# --------- USER PARAMETERS ---------
IMAGE_DIR = Path("/home/joanis/Bureau/Pycharm_test/")    # Folder with input images
SAVE_DIR  = Path("/home/joanis/Bureau/Pycharm_test/")    # Root folder for outputs
MODEL     = "cyto"        # Cellpose model: cyto, nuclei, or path to .pth
DIAMETER  = "50"          # Typical cell diameter in pixels ("0" = auto)
CHAN      = "0"           # Channel for cytoplasm (0 for grayscale)
CHAN2     = "0"           # Channel for nucleus (0 for grayscale)
FLOW_THRESHOLD    = "0.4" # Segmentation strictness
CELPROB_THRESHOLD = "1.0" # Cell probability cutoff
EXTENSIONS = [".tif", ".tiff", ".png", ".jpg", ".jpeg"]  # Allowed formats

# chemin de l'interpréteur de l'environnement cellpose
PYTHON_EXE = "/home/joanis/.anaconda3/envs/cellpose/bin/python"
# -----------------------------------


def run_cellpose_batch():
    SAVE_DIR.mkdir(parents=True, exist_ok=True)

    # List eligible images in the folder
    images = [p for ext in EXTENSIONS for p in IMAGE_DIR.glob(f"*{ext}")]
    print("Found images:", images)
    if not images:
        raise FileNotFoundError(f"No images found in {IMAGE_DIR}")

    # Processing loop with progress bar
    for img_path in tqdm(images, desc="Cellpose segmentation"):
        cmd = [
            PYTHON_EXE, "-m", "cellpose",
            "--dir", str(img_path.parent),
            "--pretrained_model", MODEL,
            "--diameter", DIAMETER,
            "--chan", CHAN,
            "--chan2", CHAN2,
            "--flow_threshold", FLOW_THRESHOLD,
            "--cellprob_threshold", CELPROB_THRESHOLD,
            "--save_tif",
            "--save_flows",
            "--verbose",
            "--use_gpu",
            "--gpu_device", "0",
        ]

        print("Running command:", " ".join(cmd))

        subprocess.run(cmd, check=True)

        # Log finished filenames for manual restart
        with open(SAVE_DIR / "processed_files.txt", "a") as f:
            f.write(str(img_path.name) + "\n")


def organize_outputs():
    """Move Cellpose outputs into subfolders inside SAVE_DIR."""
    masks_dir = SAVE_DIR / "masks_tif"
    flows_dir = SAVE_DIR / "flows_tif"
    seg_dir   = SAVE_DIR / "seg_npy"
    logs_dir  = SAVE_DIR / "logs"

    for d in (masks_dir, flows_dir, seg_dir, logs_dir):
        d.mkdir(parents=True, exist_ok=True)

    # 2D labeled mask images
    for f in SAVE_DIR.glob("*_cp_masks.tif"):
        shutil.move(str(f), masks_dir / f.name)

    # Flow and dP visualizations
    for f in SAVE_DIR.glob("*_flows_cp_masks.tif"):
        shutil.move(str(f), flows_dir / f.name)
    for f in SAVE_DIR.glob("*_dP_cp_masks.tif"):
        shutil.move(str(f), flows_dir / f.name)

    # NumPy segmentation arrays
    for f in SAVE_DIR.glob("*_seg.npy"):
        shutil.move(str(f), seg_dir / f.name)

    # Log of processed files
    pf = SAVE_DIR / "processed_files.txt"
    if pf.exists():
        shutil.move(str(pf), logs_dir / pf.name)


if __name__ == "__main__":
    run_cellpose_batch()
    organize_outputs()
    print("Done. Results in:", SAVE_DIR)
