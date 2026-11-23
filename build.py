import importlib.metadata
import shutil
import subprocess
import sys
from pathlib import Path


def main(compiler):
    root = Path(__file__).resolve().parent
    subprocess.run(
        [sys.executable, "-m", "PyInstaller", "--noconfirm", "--name", "pic", "pic.py"],
        cwd=root,
        check=True,
    )

    notices = root / "build" / "notices"
    notices.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(Path(sys.base_prefix) / "LICENSE.txt", notices / "Python.txt")
    for package in ("Pillow", "PyInstaller"):
        wheel = importlib.metadata.distribution(package)
        for file in wheel.files:
            if "licenses" in file.parts:
                shutil.copyfile(wheel.locate_file(file), notices / f"{package}-{file.stem}.txt")

    subprocess.run([str(Path(compiler).resolve()), "/Qp", "installer.iss"], cwd=root, check=True)


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit("Usage: python build.py <path to ISCC.exe>")
    main(sys.argv[1])
