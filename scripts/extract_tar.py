import tarfile
from pathlib import Path

tar_dir = Path("data/raw")
output_dir = Path("data/extracted")
output_dir.mkdir(parents=True, exist_ok=True)

for tar_file in tar_dir.glob("*.tar"):
    print(f"Extracting {tar_file}")

    with tarfile.open(tar_file, "r") as tar:
        tar.extractall(output_dir)

print("Done")