import os
import urllib.request
import zipfile

URL = "https://www.ncbi.nlm.nih.gov/CBBresearch/Dogan/DISEASE/NCBI_corpus.zip"
DATA_DIR = "data/raw"

def download_and_extract():
    os.makedirs(DATA_DIR, exist_ok=True)
    zip_path = os.path.join(DATA_DIR, "NCBI_corpus.zip")
    
    print(f"Downloading {URL}...")
    urllib.request.urlretrieve(URL, zip_path)
    print("Download complete.")
    
    print("Extracting files...")
    with zipfile.ZipFile(zip_path, 'r') as zip_ref:
        zip_ref.extractall(DATA_DIR)
        
    # Clean up the zip file
    os.remove(zip_path)
    print(f"Extracted to {DATA_DIR}")

if __name__ == "__main__":
    download_and_extract()
