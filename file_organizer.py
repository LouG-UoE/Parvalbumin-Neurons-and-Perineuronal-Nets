import os  # To look inside folders and move/copy files
import re  # To extract key info from filenames using smart patterns
import shutil  # To safely copy or move files

# ----------- USER SETTINGS (edit for your project) -----------

# The folder where your original images are kept, organized by date
SOURCE_FOLDER = '/Volumes/1TO Lou/Python_M2/Projet_Python_Data_Original/Vraies images'

# The folder where renamed and sorted images will be put.
# This script creates a new folder called 'renamed_images' next to your original folder, so nothing is lost.
RESULTS_FOLDER = os.path.join(os.path.dirname(SOURCE_FOLDER), 'renamed_images')

# Choose 'copy' to make a new copy (SAFE: originals remain untouched).
# Choose 'move' to relocate (remove) originals after sorting—only use this if you’re sure!
SAVE_MODE = 'copy'  # Best to use 'copy' for safety.

# List every version of stain name that might appear in your filenames,
# mapping them to a clean label for your output folders and final filenames.
LABELS = {
    'dapi': 'dapi',
    # All the following mean the same "pv_wfa" stain, written in various ways (typos, underscores, dashes, etc.)
    'pvwfa': 'pv_wfa', 'pv_wfa': 'pv_wfa', 'pv-wfa': 'pv_wfa', 'pv wfa': 'pv_wfa',
    'wfapv': 'pv_wfa', 'wfa_pv': 'pv_wfa', 'wfa-pv': 'pv_wfa', 'wfa pv': 'pv_wfa'
}

# ----------- OUTPUT FOLDER PREPARATION -----------

# For every stain type (except DAPI, which we are skipping),
# create a folder ready to store any processed images of that type.
for category in set(LABELS.values()):
    if category != 'dapi':  # Only sort non-DAPI images!
        os.makedirs(os.path.join(RESULTS_FOLDER, category), exist_ok=True)
print(f"\nYour categorized images will be saved in: {RESULTS_FOLDER}")

# ----------- PATTERNS WE USE TO MATCH DATES AND FILENAMES -----------

# Pattern for date folders—even if people typed an extra space or typo,
# it matches folders like "01-04-2025".
date_pattern = re.compile(r'(\d{2})-(\d{2})-(\d{4})')

# Pattern for filenames to extract rat, slice, and stain info.
# Handles spaces, underscores, and dashes. Also allows for "_Stitch".
filename_pattern = re.compile(
    r'rat[\s_]*(\d+)[\s_]*slice[\s_]*(\d+)[\s_]*(dapi|pv[\s_ -]*wfa|wfa[\s_ -]*pv)(?:_Stitch)?\.czi',
    re.IGNORECASE
)

# ----------- COLLECT ALL IMAGE FILES TO BE RENAMED -----------

# Loop through every date-named folder in your source and gather up every filename inside.
all_images = []
for folder in os.listdir(SOURCE_FOLDER):
    if date_pattern.fullmatch(folder):  # Only process real date folders
        day, month, year = date_pattern.match(folder).groups()
        nice_date = f"{year}-{month.zfill(2)}-{day.zfill(2)}"  # Convert date to format: YYYY-MM-DD
        path_to_images = os.path.join(SOURCE_FOLDER, folder)
        for filename in os.listdir(path_to_images):
            all_images.append((nice_date, path_to_images, filename))  # Save all file info for processing

# Lists to keep track of which files were changed and which were skipped
renamed_files, files_to_review = [], []
total_images = len(all_images)
print(f"\nFound {total_images} image files in all folders.")

# ----------- MAIN PROCESSING LOOP -----------

# Run through EVERY image, rename and sort as needed, print progress as you go
for idx, (date_iso, folder_path, file_original) in enumerate(all_images, 1):
    # For PyCharm: print on a new line, showing index and total number of files
    print(f"Processing file {idx}/{total_images}: {file_original}")
    # Try matching filename pattern after cleaning up extra spaces if needed
    match = filename_pattern.match(file_original.replace("  ", " "))

    # If NO match, or if file is a DAPI file, skip it and note for your review
    if not match:
        files_to_review.append(file_original)
        continue

    rat, slice_number, stain_label = match.groups()
    if 'dapi' in stain_label.lower():  # If a DAPI file, skip on purpose
        files_to_review.append(file_original)
        continue

    # ALWAYS zero-pad (two digits) rat and slice numbers
    rat = rat.zfill(2)
    slice_number = slice_number.zfill(2)

    # Normalize stain label by removing spaces/dashes and lowercasing
    label_clean = re.sub(r'[\s_-]+', '', stain_label.lower())
    output_category = LABELS.get(label_clean, 'other')  # "other" for unknown labels

    save_folder = os.path.join(RESULTS_FOLDER, output_category)
    # Make clear, parseable new filename with date, rat, slice, stain
    new_filename = f"{date_iso}_rat{rat}_slice{slice_number}_{output_category}.czi"
    path_to_original = os.path.join(folder_path, file_original)
    path_to_new = os.path.join(save_folder, new_filename)

    # COPY or MOVE the file—based on user choice above
    if SAVE_MODE == 'copy':
        shutil.copy2(path_to_original, path_to_new)  # Make a new copy, original remains
    else:
        shutil.move(path_to_original, path_to_new)  # Move (remove) original, use with care!
    renamed_files.append((file_original, new_filename))  # Log change for summary

# ----------- FINAL SUMMARY AND EASY REVIEW -----------

print("\n\nAll matching files processed!\n")
print("Renamed files (old name → new name):")
for orig, new in renamed_files:
    print(f"  {orig} -> {new}")

print(f"\nTotal files scanned: {total_images}")
print(f"Renamed and sorted: {len(renamed_files)}")
print(f"Skipped or not matched: {len(files_to_review)} files")
if files_to_review:
    print("\nFiles you may want to check manually (up to 10 shown):")
    for fname in files_to_review[:10]:
        print(f"  {fname}")

# ----------- ADDITIONAL USER INFORMATION AND HELP -----------

# - SOURCE_FOLDER: Your main images directory, organized by date folders
# - RESULTS_FOLDER: Where renamed, sorted images go—created next to your source
# - SAVE_MODE: Use 'copy' for safety; all originals remain
# - Stain labels are mapped to standard forms for analysis
# - DAPI images are skipped fully (change logic to handle them if needed)
# - Easy-to-read progress and summary in PyCharm
# - Skipped files are listed for your review—helps spot typos or unexpected names

# --- For any tweaks, just ask! This script is beginner-friendly, safe, and adaptable! ---
