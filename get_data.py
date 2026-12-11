"""Download the public dataset (Žagar & Mihelič 2022, figshare, CC BY 4.0) into data/raw/ and check it.

Usage:  python get_data.py
About 30 MB to download, about 330 MB after unzipping the press time series.
"""
import hashlib
import urllib.request
import zipfile
from pathlib import Path

RAW = Path(__file__).parent / "data" / "raw"
FILES = {  # name: (figshare file id, md5 published by figshare)
    "Laboratory.csv": (30966250, "74b091a88dc88e0fed44f79877b22b66"),
    "Process.csv": (30874192, "a7495d0cbdc1574f136ddc9a36d8e668"),
    "Normalization.csv": (30874189, "3c06181e00d544cd552fbe86f16314dc"),
    "Process.zip": (30874219, "0525b635081c2c29dc8d4b24aa1e4b09"),
}


def md5(path):
    h = hashlib.md5()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def main():
    RAW.mkdir(parents=True, exist_ok=True)
    for name, (file_id, checksum) in FILES.items():
        target = RAW / name
        if not (target.exists() and md5(target) == checksum):
            print(f"Downloading {name} ...")
            urllib.request.urlretrieve(f"https://ndownloader.figshare.com/files/{file_id}", target)
        if md5(target) != checksum:
            raise SystemExit(f"Checksum mismatch for {name}: delete it and run again.")
        print(f"{name}: OK")
    ts = RAW / "timeseries"
    if not (ts / "Process").exists():
        print("Unzipping press time series ...")
        with zipfile.ZipFile(RAW / "Process.zip") as z:
            z.extractall(ts)
    print("Data ready in", RAW)


if __name__ == "__main__":
    main()
