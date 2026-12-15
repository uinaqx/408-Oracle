"""Assemble a self-contained release. Leave out the supplied PDF and working files."""

import hashlib
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile

root = Path(__file__).resolve().parents[1]


def eligible(p):
    return (
        p.is_file()
        and "__pycache__" not in p.parts
        and not any(t.startswith(".") for t in p.relative_to(root).parts)
        and p.suffix not in (".pyc", ".zip", ".log")
    )


if __name__ == "__main__":
    paths = [
        root / n
        for n in ["README.md", "START-HERE.html", "verification.md", "requirements-publish.txt"]
    ]
    for top in ["research", "materials", "outputs", "output"]:
        paths.extend(p for p in sorted((root / top).rglob("*")) if eligible(p))
    index = [
        f"{hashlib.sha256(p.read_bytes()).hexdigest()}  {p.relative_to(root).as_posix()}"
        for p in paths
    ]
    archive = root / "output" / "408-2027-research.zip"
    with ZipFile(archive, "w", compression=ZIP_DEFLATED, compresslevel=8) as z:
        for p in paths:
            z.write(p, "408-2027/" + p.relative_to(root).as_posix())
        z.writestr("408-2027/SHA256SUMS.txt", "\n".join(index) + "\n")
    with ZipFile(archive, "r") as z:
        assert z.testzip() is None
        print(len(z.namelist()), "files;", archive.stat().st_size, "bytes")
