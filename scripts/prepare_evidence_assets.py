"""Prepare public-safe evidence images from local review documents.

Original files remain outside the served workspace. Personal identifiers,
mail headers, TOEIC portrait/registration details, and certificate QR codes
are masked in the derived images written under assets/img/evidence/.
"""
from __future__ import annotations

import json
import shutil
from pathlib import Path

from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[1]
WORKSPACE = ROOT.parent
SOURCE_ROOT = WORKSPACE / ".sources" / "submission-review"
INVENTORY = json.loads((SOURCE_ROOT / "inventory-redacted.json").read_text(encoding="utf-8"))
MEDIA = Path(INVENTORY["docx"][1]["text_file"]).parent / "media"
OUT = ROOT / "assets" / "img" / "evidence"
OUT.mkdir(parents=True, exist_ok=True)


def copy_image(source: Path, name: str, crop: tuple[int, int, int, int] | None = None) -> None:
    image = Image.open(source).convert("RGB")
    if crop:
        image = image.crop(crop)
    image.save(OUT / name, quality=92, optimize=True) if name.lower().endswith((".jpg", ".jpeg")) else image.save(OUT / name, optimize=True)


def mask(source: Path, name: str, boxes: list[tuple[int, int, int, int]], crop: tuple[int, int, int, int] | None = None) -> None:
    image = Image.open(source).convert("RGB")
    if crop:
        image = image.crop(crop)
    draw = ImageDraw.Draw(image)
    for box in boxes:
        draw.rectangle(box, fill="white")
        x0, y0, x1, y1 = box
        if x1 - x0 >= 110 and y1 - y0 >= 20:
            draw.text((x0 + 5, y0 + 3), "redacted", fill="#555555")
    image.save(OUT / name, optimize=True)


# Award, presentation, and training proofs (the source images themselves carry
# no student number, birth date, validation code, or private email header).
for src, name in [
    ("image2.jpeg", "itaoi-2025-award.jpg"),
    ("image3.jpeg", "app-competition-2024.jpg"),
    ("image11.png", "twsc2-gps-recycling-2024.png"),
    ("image12.png", "twsc2-smart-nutrition-2024.png"),
    ("image13.png", "ai-forum-2024.png"),
    ("image15.png", "itaoi-presentation-2024.png"),
]:
    copy_image(MEDIA / src, name)

# Keep the acceptance proof and paper title; hide Gmail sender / recipient rows.
for src, name, redact in [
    ("image9.png", "iet-iceta-acceptance-2024.png", [(0, 118, 950, 212)]),
    ("image10.png", "mlpr-acceptance-2024.png", [(0, 98, 1050, 193)]),
    ("image14.png", "tanet-acceptance-2024.png", [(0, 0, 882, 58)]),
]:
    mask(MEDIA / src, name, redact)

# TOEIC: retain name/date/score for context, mask portrait, DOB, registration,
# and institution/address block; use the 2021 date in the site caption.
mask(
    MEDIA / "image16.png",
    "toeic-2021-redacted.png",
    [(28, 95, 169, 286), (170, 150, 385, 198), (170, 207, 385, 268), (570, 0, 783, 72)],
    crop=(0, 0, 783, 350),
)

# Fortinet certifications: hide validation codes and QR codes, while retaining
# certificate name and validity dates. Their 2025 expiry is stated on the site.
for src, name in [
    ("image17.png", "fortinet-associate-expired-redacted.png"),
    ("image18.png", "fortinet-fundamentals-expired-redacted.png"),
]:
    mask(MEDIA / src, name, [(338, 468, 785, 513), (65, 695, 143, 772)])

# Crop official book-award proofs from the student packet, avoiding the separate
# rank certificates and transcript that contain student/certificate identifiers.
page23 = Image.open(SOURCE_ROOT / "featured-pages" / "page-23.png").convert("RGB")
for name, crop in [
    ("book-award-2022.png", (522, 525, 744, 829)),
    ("book-award-2023.png", (162, 874, 373, 1160)),
    ("book-award-2024.png", (523, 874, 744, 1160)),
]:
    page23.crop(crop).save(OUT / name, optimize=True)

# Kaggle result and IET course certificate: cropped from a larger packet page.
page27 = Image.open(SOURCE_ROOT / "featured-pages" / "page-27.png").convert("RGB")
page27.crop((78, 90, 808, 548)).save(OUT / "kaggle-rank-86-2740.png", optimize=True)
page30 = Image.open(SOURCE_ROOT / "featured-pages" / "page-30.png").convert("RGB")
page30.crop((111, 145, 778, 1110)).save(OUT / "iet-autumn-school.png", optimize=True)

# User-supplied media and repository evidence. Keep source files unchanged.
attachments = Path(r"C:\Users\user\Downloads")
shutil.copy2(ROOT / "assets" / "img" / "nycu-honor-certificate.png", OUT / "nycu-honor-certificate.png")
for src, name in [
    (attachments / "IMG_20241029_012601_463.webp", "research-talk.webp"),
    (attachments / "paperbanana-diagram.png", "evidence-admission-proposal.png"),
]:
    shutil.copy2(src, OUT / name)

shutil.copy2(WORKSPACE / ".sources" / "animal-rag-ui.png", OUT / "animal-rag-ui.png")
shutil.copy2(
    WORKSPACE / ".sources" / "repos" / "lgx-audit" / "docs" / "paper" / "figure1_lgx_audit_compact.png",
    OUT / "lgx-audit-results.png",
)

print(f"Prepared {len(list(OUT.iterdir()))} evidence/media assets in {OUT}")
