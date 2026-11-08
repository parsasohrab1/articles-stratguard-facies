#!/usr/bin/env python3
"""Download FORCE 2020 well-log lithology dataset.

The FORCE 2020 Machine Learning Competition dataset contains well logs and lithology labels
from the Norwegian Continental Shelf. This script downloads the training data.

Dataset citation:
Bormann, P., Aursand, P., Dilib, F., Dischington, P., & Manral, S. (2020). 
FORCE 2020 Well well log and lithofacies dataset for machine learning competition [Data set]. 
Zenodo. https://doi.org/10.5281/zenodo.4351156

License: CC BY 4.0
"""
import os
import sys
import urllib.request
import zipfile
from pathlib import Path


# Direct download links from Zenodo record
ZENODO_RECORD = "https://zenodo.org/records/4351156"
LAS_ZIP_URL = "https://zenodo.org/records/4351156/files/LAS_files_Force_2020_all_wells_train_test_blind_hidden_final.zip?download=1"

# Google Drive backup with CSV data
GDRIVE_CSV_TRAIN = "https://drive.google.com/uc?export=download&id=1y1Kj9qVkRCDd6B4mwpw6j6VLlmQvzw6N"  # CSV_train.csv

DATASET_CHECKSUM = None  # We'll verify by checking expected files


def download_force_2020(data_dir="data", use_csv=True):
    """Download and extract FORCE 2020 dataset.
    
    Args:
        data_dir: Directory to store dataset
        use_csv: If True, download CSV files; if False, download LAS files
    """
    data_path = Path(data_dir)
    data_path.mkdir(exist_ok=True)
    
    extract_path = data_path / "force_2020"
    extract_path.mkdir(exist_ok=True)
    
    if use_csv:
        csv_path = extract_path / "train.csv"
        if csv_path.exists():
            print(f"✓ Dataset already exists at {csv_path}")
            return extract_path
        
        print(f"Downloading FORCE 2020 CSV training data...")
        print(f"Note: This dataset is from Zenodo record {ZENODO_RECORD}")
        print(f"For manual download, visit the Google Drive:")
        print(f"https://drive.google.com/drive/folders/1GIkjq4fwgwbiqVQxYwoJnOJWVobZ91pL")
        
        # Try direct download (may require manual intervention for large Google Drive files)
        return _download_csv_manual(extract_path)
    else:
        zip_path = data_path / "force_2020_las.zip"
        if (extract_path / "15_9-13.las").exists():
            print(f"✓ LAS files already exist at {extract_path}")
            return extract_path
        
        print(f"Downloading FORCE 2020 LAS files from Zenodo...")
        print(f"URL: {LAS_ZIP_URL}")
    
        try:
            _download_with_progress(LAS_ZIP_URL, zip_path)
            
            # Extract
            print(f"Extracting to {extract_path}...")
            with zipfile.ZipFile(zip_path, 'r') as zip_ref:
                zip_ref.extractall(extract_path)
            
            print("✓ Extraction complete")
            
            # Clean up zip
            zip_path.unlink()
            print(f"✓ Dataset ready at {extract_path}")
            
            return extract_path
            
        except Exception as e:
            print(f"\n✗ Error downloading dataset: {e}")
            if zip_path.exists():
                zip_path.unlink()
            raise


def _download_with_progress(url, output_path):
    """Download file with progress bar."""
    def report_hook(block_num, block_size, total_size):
        downloaded = block_num * block_size
        if total_size > 0:
            percent = min(100, downloaded * 100 / total_size)
            mb_downloaded = downloaded / (1024 * 1024)
            mb_total = total_size / (1024 * 1024)
            sys.stdout.write(f"\rDownloading: {mb_downloaded:.1f}/{mb_total:.1f} MB ({percent:.1f}%)")
            sys.stdout.flush()
    
    urllib.request.urlretrieve(url, output_path, reporthook=report_hook)
    print("\n✓ Download complete")


def _download_csv_manual(extract_path):
    """Provide instructions for manual CSV download."""
    print("\n" + "="*70)
    print("MANUAL DOWNLOAD REQUIRED")
    print("="*70)
    print("\nThe FORCE 2020 CSV files are large and hosted on Google Drive.")
    print("Please download manually:")
    print("\n1. Visit: https://drive.google.com/drive/folders/1GIkjq4fwgwbiqVQxYwoJnOJWVobZ91pL")
    print("2. Download: CSV_train.csv (267.5 MB)")
    print(f"3. Save it to: {extract_path}/train.csv")
    print("\nAlternatively, use wget or curl:")
    print(f"\n  cd {extract_path}")
    print("  # Download from alternative source or use gdown:")
    print("  pip install gdown")
    print("  gdown --id 1pJF0GYtByfYe3oFOXFdKULwlvBCnKxkJ -O train.csv")
    print("\n" + "="*70)
    
    # Check if file was manually placed
    csv_path = extract_path / "train.csv"
    if csv_path.exists():
        print(f"\n✓ Found train.csv at {csv_path}")
        return extract_path
    
    raise FileNotFoundError(
        f"Please download train.csv manually and place it in {extract_path}/"
    )


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description="Download FORCE 2020 well-log dataset")
    parser.add_argument("--data-dir", default="data", help="Directory to store dataset")
    parser.add_argument("--las", action="store_true", help="Download LAS files instead of CSV")
    args = parser.parse_args()
    
    download_force_2020(args.data_dir, use_csv=not args.las)
