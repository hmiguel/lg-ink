from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

from lg_ac_ink.i18n import Language, month_name, translate
from lg_ac_ink.models import MonthlyCostSummary
from lg_ac_ink.palette import CARD_ACCENT_COLORS, DisplayMode

BACKGROUND = "white"
FOREGROUND = "black"

FONTS_DIR = Path(__file__).resolve().parent.parent / "assets" / "fonts"
REGULAR_FONT_PATH = FONTS_DIR / "Ubuntu-Regular.ttf"
BOLD_FONT_PATH = FONTS_DIR / "Ubuntu-Bold.ttf"

ICONS_DIR = Path(__file__).resolve().parent.parent / "assets" / "icons"
AC_ICON_PATH = ICONS_DIR / "ac.png"


def _load_font(path: Path, size: int) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    if path.exists():
        return ImageFont.truetype(str(path), size)
    return ImageFont.load_default(size=size)


def _load_icon(path: Path, target_size: int) -> Image.Image | None:
    if not path.exists():
        return None
    icon = Image.open(path).convert("RGBA")
    return icon.resize((target_size, target_size), Image.LANCZOS)


def _fit_total_font(
    draw: ImageDraw.ImageDraw, text: str, max_width: int, max_size: int = 150, min_size: int = 60
) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    size = max_size
    while size > min_size:
        font = _load_font(BOLD_FONT_PATH, size)
        if draw.textlength(text, font=font) <= max_width:
            return font
        size -= 4
    return _load_font(BOLD_FONT_PATH, min_size)


def render(
    summary: MonthlyCostSummary,
    size: tuple[int, int],
    language: Language = Language.EN,
    mode: DisplayMode = DisplayMode.MONOCHROME,
) -> Image.Image:
    image = Image.new("RGB", size, BACKGROUND)
    draw = ImageDraw.Draw(image)
    font_header = _load_font(REGULAR_FONT_PATH, 30)
    font_total_label = _load_font(REGULAR_FONT_PATH, 22)
    font_card_name = _load_font(REGULAR_FONT_PATH, 24)
    font_card_cost = _load_font(BOLD_FONT_PATH, 48)
    font_card_kwh = _load_font(REGULAR_FONT_PATH, 20)
    font_footer = _load_font(REGULAR_FONT_PATH, 20)

    margin = 40
    month_label = f"{month_name(language, summary.month)} {summary.year}"

    draw.text(
        (margin, 32),
        f"{translate(language, 'title')} - {month_label}",
        fill=FOREGROUND,
        font=font_header,
    )

    icon = _load_icon(AC_ICON_PATH, 190)
    icon_x = size[0] - margin - (icon.width if icon is not None else 0)

    total_text = f"{summary.total_cost:.2f} €"
    total_max_width = icon_x - margin - 20
    font_total = _fit_total_font(draw, total_text, total_max_width)
    total_bbox = draw.textbbox((margin, 55), total_text, font=font_total)
    draw.text((margin, 55), total_text, fill=FOREGROUND, font=font_total)

    total_label_text = f"({translate(language, 'total')})"
    total_label_width = draw.textlength(total_label_text, font=font_total_label)
    total_width = total_bbox[2] - total_bbox[0]
    total_label_x = margin + (total_width - total_label_width) / 2
    total_label_y = total_bbox[3] + 20
    total_label_bbox = draw.textbbox(
        (total_label_x, total_label_y), total_label_text, font=font_total_label
    )
    draw.text(
        (total_label_x, total_label_y),
        total_label_text,
        fill=FOREGROUND,
        font=font_total_label,
    )

    icon_bottom = 32
    if icon is not None:
        image.paste(icon, (icon_x, 32), icon)
        icon_bottom = 32 + icon.height

    footer_top = size[1] - 32 - 10
    card_y = max(total_label_bbox[3] + 20, icon_bottom + 15)
    card_height = footer_top - card_y
    gap = 24
    card_count = len(summary.costs)
    card_width = (size[0] - margin * 2 - gap * (card_count - 1)) // card_count

    x = margin
    for i, c in enumerate(summary.costs):
        if mode is DisplayMode.COLOR:
            outline_color = CARD_ACCENT_COLORS[i % len(CARD_ACCENT_COLORS)]
        else:
            outline_color = FOREGROUND
        draw.rounded_rectangle(
            [x, card_y, x + card_width, card_y + card_height],
            radius=18,
            outline=outline_color,
            width=4,
        )
        name_text = c.device.name
        name_width = draw.textlength(name_text, font=font_card_name)
        draw.text(
            (x + (card_width - name_width) / 2, card_y + 14),
            name_text,
            fill=FOREGROUND,
            font=font_card_name,
        )

        cost_text = f"{c.cost:.2f} €"
        cost_width = draw.textlength(cost_text, font=font_card_cost)
        draw.text(
            (x + (card_width - cost_width) / 2, card_y + 58),
            cost_text,
            fill=FOREGROUND,
            font=font_card_cost,
        )

        kwh_text = f"{c.kwh:.1f} kWh"
        kwh_width = draw.textlength(kwh_text, font=font_card_kwh)
        draw.text(
            (x + (card_width - kwh_width) / 2, card_y + 128),
            kwh_text,
            fill=FOREGROUND,
            font=font_card_kwh,
        )
        x += card_width + gap

    last_month_label = (
        f"{translate(language, 'last_month')}: {summary.previous_month_total_cost:.2f} €"
    )
    draw.text((margin, size[1] - 32), last_month_label, fill=FOREGROUND, font=font_footer)

    updated_label = f"{translate(language, 'updated')}: {summary.retrieved_at.strftime('%d/%m/%Y %H:%M')}"
    label_width = draw.textlength(updated_label, font=font_footer)
    draw.text((size[0] - margin - label_width, size[1] - 32), updated_label, fill=FOREGROUND, font=font_footer)

    return image
