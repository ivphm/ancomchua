"""Where the art pipeline reads and writes.

ROOT  — the repository root: the playable site lives here (index.html, *.js, img/).
BUILD — scratch space for intermediate files (gitignored); the big SVG layer file lives here.
"""
import os

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
BUILD = os.path.join(HERE, 'build')
IMG = os.path.join(ROOT, 'img')
ASSETS_JSON = os.path.join(BUILD, 'game_assets.json')

for d in (BUILD, IMG):
    os.makedirs(d, exist_ok=True)

def out(name):
    """Path of a generated file in the playable site."""
    return os.path.join(ROOT, name)
