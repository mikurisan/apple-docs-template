"""Replace the output directory only after a complete, validated build."""

import shutil
import tempfile
from pathlib import Path

from . import build
from .content import ROOT

if __name__ == "__main__":
    dist = ROOT / "dist"
    with tempfile.TemporaryDirectory(dir=ROOT) as temp:
        staged = Path(temp) / "site"
        pages, previews = build(ROOT / "docs", staged)
        if dist.exists():
            shutil.rmtree(dist)
        staged.rename(dist)
    print(f"Built dist/index.html, {pages} chapters, {previews} source previews. Local links OK.")
