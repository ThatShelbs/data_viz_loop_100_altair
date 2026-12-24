"""results/contact/sheet_NN.png: 20 labelled thumbnails per sheet, 4 across."""

from PIL import Image, ImageDraw, ImageFont, ImageOps

from tools.common import LEDGER, RESULTS, read_csv, round_dir

COLUMNS, PER_SHEET = 4, 20
CELL, LABEL, GAP = (560, 460), 34, 20


def font(size: int):
    for name in ("segoeuib.ttf", "arialbd.ttf", "DejaVuSans-Bold.ttf"):
        try:
            return ImageFont.truetype(name, size)
        except OSError:
            continue
    return ImageFont.load_default(size)


def build(only_round: int | None = None) -> None:
    """All sheets, or just the one that holds only_round. A cell is fixed by the round number."""
    rows = read_csv(LEDGER)
    out = RESULTS / "contact"
    out.mkdir(parents=True, exist_ok=True)
    pages: dict[int, list[dict]] = {}
    for row in rows:
        pages.setdefault(max(int(row["round"]) - 1, 0) // PER_SHEET + 1, []).append(row)
    label_font = font(18)
    for number, page in pages.items():
        if only_round is not None and number != max(only_round - 1, 0) // PER_SHEET + 1:
            continue
        lines = -(-len(page) // COLUMNS)
        step = (CELL[0] + GAP, CELL[1] + LABEL + GAP)
        sheet = Image.new("RGB", (COLUMNS * step[0] + GAP, lines * step[1] + GAP), "#E1E8F0")
        draw = ImageDraw.Draw(sheet)
        for i, row in enumerate(page):
            x, y = GAP + i % COLUMNS * step[0], GAP + i // COLUMNS * step[1]
            label = f"{int(row['round']):03d}  {row['chart_type']}"
            while draw.textlength(label, label_font) > CELL[0]:
                label = label[:-2].rstrip("…") + "…"
            draw.text((x, y), label, "#080F22", label_font)
            image = Image.open(round_dir(int(row["round"])) / "chart.png").convert("RGB")
            image = ImageOps.pad(image, CELL, Image.Resampling.LANCZOS, "#FFFFFF")
            sheet.paste(image, (x, y + LABEL))
        sheet.save(out / f"sheet_{number:02d}.png", optimize=True)


if __name__ == "__main__":
    build()
