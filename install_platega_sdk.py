"""Fetch the pinned Platega SDK and install only its Python package files."""

import hashlib
import io
import sys
import urllib.request
import zipfile
from pathlib import Path


URL = "https://sdk-s.plategadrive.com/platega-sdk-python.zip"
SHA256 = "21365faef794fa22b82c63818ae876eb95cb5aa9440d58df8519e693b7f6bc64"
FILES = {"__init__.py", "callback.py", "exceptions.py", "platega.py"}


def main():
    with urllib.request.urlopen(URL, timeout=30) as response:
        data = response.read(2_000_001)
    if len(data) > 2_000_000 or hashlib.sha256(data).hexdigest() != SHA256:
        raise SystemExit("Контрольная сумма Platega SDK не совпала")
    destination = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).parent / "platega"
    destination.mkdir(parents=True, exist_ok=True)
    found = set()
    with zipfile.ZipFile(io.BytesIO(data)) as archive:
        for member in archive.infolist():
            parts = member.filename.replace("\\", "/").split("/")
            if len(parts) == 3 and parts[1] == "platega" and parts[2] in FILES:
                target = destination / parts[2]
                target.write_bytes(archive.read(member))
                target.chmod(0o644)
                found.add(parts[2])
    if found != FILES:
        raise SystemExit("В архиве Platega SDK не найдены ожидаемые файлы")


if __name__ == "__main__":
    main()
