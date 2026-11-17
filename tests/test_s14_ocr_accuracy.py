"""S-14 R5 (D1): OCR accuracy on the synthetic measure set (docs/design/S-14.md §10).

Twelve synthetic resumes (fake names, @example.com emails) are drawn at test time with a fixed seed
and the DejaVu font, as a clean scan and as a typical phone photo, and OCR'd through Scribe's own
Tesseract call. Pass marks (decided by Aditya Pothuri, 2026-11-16): at least 95% of skills found on
clean scans, at least 90% on typical photos, pooled per tier. Skipped where Tesseract or the font is
missing; CI installs both.
"""
from __future__ import annotations

import io
import random
import shutil

import pytest

pytestmark = pytest.mark.skipif(shutil.which("tesseract") is None, reason="OCR: tesseract is not installed")

SKILLS = ["Java", "Python", "PostgreSQL", "Kubernetes", "Spring Boot", "C++", "C#", "kdb+", "SQL", "Docker",
          "Terraform", "React", "TypeScript", "Go", "Rust", "Kafka", "Airflow", "Pandas", "AWS", "Excel",
          "Tableau", "Power BI", "Machine Learning", "scikit-learn"]
NAMES = ["Avery Stone", "Blake Rivers", "Casey Moore", "Drew Lane", "Emery Hale", "Finley Park",
         "Gray Ellis", "Harper Quinn", "Indy Shaw", "Jules Reed", "Kai Morgan", "Logan West"]


def _font():
    from PIL import ImageFont

    try:
        return ImageFont.truetype("DejaVuSans.ttf", 30)
    except OSError:
        pytest.skip("OCR accuracy: the DejaVu font is not installed")


def _render(lines: list[str]):
    from PIL import Image, ImageDraw

    img = Image.new("L", (1700, 2200), 255)
    draw = ImageDraw.Draw(img)
    font = _font()
    for i, line in enumerate(lines):
        draw.text((120, 120 + 52 * i), line, fill=0, font=font)
    return img


def _typical_photo(img, rng: random.Random):
    """S-14 §10's typical phone photo: about 2° tilt, light blur, contrast 0.8, JPEG quality 70."""
    from PIL import Image, ImageEnhance, ImageFilter

    img = img.rotate(rng.uniform(-2, 2), expand=True, fillcolor=245)
    img = img.filter(ImageFilter.GaussianBlur(0.8))
    img = ImageEnhance.Contrast(img).enhance(0.8)
    buf = io.BytesIO()
    img.save(buf, "JPEG", quality=70)
    return Image.open(io.BytesIO(buf.getvalue()))


def test_ocr_accuracy_meets_the_pass_marks(capsys):
    import pytesseract

    from jobsboard.agents.extraction import _tesseract
    from jobsboard.scoring import find_skills

    rng = random.Random(14)
    tally = {"clean": [0, 0], "typical": [0, 0]}
    for name in NAMES:
        skills = rng.sample(SKILLS, rng.randint(6, 8))
        lines = [name, f"Email: {name.split()[0].lower()}@example.com", "", "Experience",
                 "Senior Engineer, Example Group (2021-2026)", f"Built services with {', '.join(skills[:3])}.",
                 f"Also used {', '.join(skills[3:5])} daily.", "", "Skills", ", ".join(skills)]
        clean = _render(lines)
        for tier, img in (("clean", clean), ("typical", _typical_photo(clean, rng))):
            found = find_skills(_tesseract(img), skills)
            tally[tier][0] += len(found)
            tally[tier][1] += len(skills)
    rates = {tier: found / total for tier, (found, total) in tally.items()}
    with capsys.disabled():
        print(f"\nOCR accuracy with tesseract {pytesseract.get_tesseract_version()}: "
              + ", ".join(f"{t} {tally[t][0]}/{tally[t][1]} = {r:.0%}" for t, r in rates.items()))
    assert rates["clean"] >= 0.95
    assert rates["typical"] >= 0.90
