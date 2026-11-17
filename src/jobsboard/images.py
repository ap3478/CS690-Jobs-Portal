"""Shared image limits (S-14 D3; AG-2 R5d, AG-3 R8). Importing this module sets Pillow's
decompression-bomb limit to the same 40,000,000 pixels that Sentinel enforces."""
from __future__ import annotations

from PIL import Image

MAX_PIXELS = 40_000_000
Image.MAX_IMAGE_PIXELS = MAX_PIXELS
PILLOW_FORMATS = {"jpeg": {"JPEG", "MPO"}, "png": {"PNG"}}
