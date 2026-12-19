"""Download the Cricsheet IPL ball-by-ball archive (ODC-By 1.0 licence)."""
import io
import pathlib
import sys
import urllib.request
import zipfile

URL = "https://cricsheet.org/downloads/ipl_json.zip"
RAW = pathlib.Path("data/raw/ipl")


def main():
    RAW.mkdir(parents=True, exist_ok=True)
    existing = list(RAW.glob("*.json"))
    if len(existing) > 1000:
        print(f"data already present: {len(existing)} match files in {RAW}")
        return
    print(f"downloading {URL}")
    with urllib.request.urlopen(URL, timeout=180) as response:
        blob = response.read()
    zipfile.ZipFile(io.BytesIO(blob)).extractall(RAW)
    files = list(RAW.glob("*.json"))
    print(f"extracted {len(files)} match files ({len(blob)/1e6:.1f} MB download)")
    if len(files) < 1000:
        sys.exit("download looks incomplete")


if __name__ == "__main__":
    main()
