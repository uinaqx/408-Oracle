"""Rebuild the five print originals and the local practice application."""

import sys
from pathlib import Path

root = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(root / "materials" / "src"))
sys.path.insert(0, str(root / "research" / "manuscript"))
from book import answers, build, paper, response
from online import build_app
from paper import study
from train import training

if __name__ == "__main__":
    build([paper(), response(), answers(), study(), training()])
    build_app()
