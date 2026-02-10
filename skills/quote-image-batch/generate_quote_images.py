#!/usr/bin/env python3
"""
generate_quote_images.py

Dieses Skript liest eine CSV-Datei mit Zitaten, generiert optional Hintergründe
über die OpenAI-Image-API und rendert den Zitattext über dem Hintergrund.  Für
jedes Zitat wird eine PNG-Datei erzeugt und im Ordner `output/quote-images`
gespeichert.

Voraussetzungen:
    - Python 3.8+
    - Pakete: openai, pillow
    - Eine gültige OPENAI_API_KEY-Umgebungsvariable zum Generieren von
      Hintergründen (optional)

Beispielaufruf:
    python3 generate_quote_images.py --csv quotes.csv --font /path/to/font.ttf --size 1024x1024

Sie können Parameter wie Textfarbe, Hintergrundfarbe und Textposition anpassen.

Autor: Automatisch generiert durch ChatGPT Agent
"""
import argparse
import base64
import csv
import io
import os
import textwrap
from typing import List, Optional, Tuple

from PIL import Image, ImageDraw, ImageFont

try:
    import openai
except ImportError:
    openai = None


def parse_size(size_str: str) -> Tuple[int, int]:
    """Parst eine Größe im Format WIDTHxHEIGHT in ein Tupel."""
    try:
        width_str, height_str = size_str.lower().split("x")
        return int(width_str), int(height_str)
    except Exception as exc:
        raise argparse.ArgumentTypeError(f"Ungültiges Größenformat: {size_str}") from exc


def load_font(font_path: Optional[str], font_size: int) -> ImageFont.FreeTypeFont:
    """Lädt eine TrueType-Schriftart oder fällt auf die Standardschrift zurück."""
    if font_path and os.path.isfile(font_path):
        try:
            return ImageFont.truetype(font_path, font_size)
        except Exception:
            pass
    # Fall back to default font
    return ImageFont.load_default()


def generate_background(prompt: str, size: Tuple[int, int]) -> Optional[Image.Image]:
    """Ruft die OpenAI-Image-API auf, um einen Hintergrund zu generieren.

    Gibt ein PIL Image zurück oder None, wenn die API nicht verfügbar ist.
    """
    if openai is None or os.getenv("OPENAI_API_KEY") is None:
        return None
    # Konfiguriere Client (nutzt environment variable OPENAI_API_KEY)
    client = openai.OpenAI()
    width, height = size
    try:
        # Verwende die gpt-image-1.5 API für den Hintergrund; die Prompt
        # beschreibt nur den Hintergrund, nicht den Text. Der Text wird
        # anschließend mit Pillow gerendert.
        result = client.images.generate(
            model="gpt-image-1.5",
            prompt=prompt,
            size=f"{width}x{height}",
        )
        data = result.data[0].b64_json
        return Image.open(io.BytesIO(base64.b64decode(data))).convert("RGB")
    except Exception as exc:
        print(f"Fehler beim Generieren des Hintergrunds: {exc}")
        return None


def draw_text_on_image(
    img: Image.Image,
    text: str,
    font: ImageFont.FreeTypeFont,
    text_color: Tuple[int, int, int],
    position: str,
    margin: int = 50,
) -> Image.Image:
    """Zeichnet mehrzeiligen Text in ein Bild. Position: 'center', 'top', 'bottom'."""
    draw = ImageDraw.Draw(img)
    # Passe die Zeilenlänge dynamisch an die Bildbreite an
    max_width = img.width - 2 * margin
    # Experimentell: schätze Zeichen pro Zeile basierend auf Fontgröße
    approx_chars_per_line = max_width // (font.size // 2)
    wrapped = textwrap.fill(text, width=int(approx_chars_per_line))
    w, h = draw.multiline_textsize(wrapped, font=font)
    if position == "top":
        x = (img.width - w) // 2
        y = margin
    elif position == "bottom":
        x = (img.width - w) // 2
        y = img.height - h - margin
    else:  # center
        x = (img.width - w) // 2
        y = (img.height - h) // 2
    draw.multiline_text((x, y), wrapped, font=font, fill=text_color, align="center")
    return img


def hex_to_rgb(hex_color: str) -> Tuple[int, int, int]:
    """Wandelt einen Hex-Farbcode in einen RGB-Tupel um."""
    hex_color = hex_color.lstrip("#")
    if len(hex_color) == 6:
        r, g, b = hex_color[:2], hex_color[2:4], hex_color[4:6]
        return int(r, 16), int(g, 16), int(b, 16)
    raise ValueError(f"Ungültiger Hex-Farbcode: {hex_color}")


def main() -> None:
    parser = argparse.ArgumentParser(description="Generiert Zitatbilder in Batch.")
    parser.add_argument("--csv", required=True, help="Pfad zur CSV-Datei mit Zitaten.")
    parser.add_argument("--font", default=None, help="Pfad zur TrueType-Schriftdatei (.ttf).")
    parser.add_argument("--size", default="1024x1024", type=parse_size, help="Bildgröße (z. B. 1024x1024).")
    parser.add_argument("--text_color", default="#FFFFFF", help="Hex-Farbcode für den Text.")
    parser.add_argument("--bg_color", default="#000000", help="Hex-Farbcode für den Hintergrund (falls keine API benutzt wird).")
    parser.add_argument("--position", choices=["top", "center", "bottom"], default="bottom", help="Position des Textes im Bild.")
    parser.add_argument("--font_size", type=int, default=48, help="Schriftgröße in Punkten.")
    args = parser.parse_args()

    # Bereite Ausgabeordner vor
    output_dir = os.path.join(os.getcwd(), "output", "quote-images")
    os.makedirs(output_dir, exist_ok=True)

    # Lade Zitate aus CSV
    quotes: List[Tuple[str, Optional[str], Optional[str]]] = []
    with open(args.csv, "r", encoding="utf-8") as csvfile:
        reader = csv.DictReader(csvfile)
        for row in reader:
            quote = row.get("quote") or row.get("Zitat") or ""
            theme = row.get("theme") or row.get("Thema") or ""
            bg_path = row.get("background_image") or row.get("Hintergrund") or ""
            if quote:
                quotes.append((quote.strip(), theme.strip(), bg_path.strip()))

    # Lade Schriftart
    font = load_font(args.font, args.font_size)
    text_color = hex_to_rgb(args.text_color)
    bg_color = hex_to_rgb(args.bg_color)

    for idx, (quote, theme, bg_path) in enumerate(quotes, start=1):
        # Bestimme Prompt für Hintergrund
        background_prompt = ""
        if theme:
            background_prompt = f"A {theme} background image with soft lighting"
        else:
            background_prompt = "An abstract textured background image"
        # Generiere oder lade Hintergrund
        img = None
        if bg_path and os.path.isfile(bg_path):
            try:
                img = Image.open(bg_path).convert("RGB").resize(args.size)
            except Exception as exc:
                print(f"Fehler beim Laden von {bg_path}: {exc}")
                img = None
        if img is None:
            generated = generate_background(background_prompt, args.size)
            if generated is not None:
                img = generated
        # Wenn kein Hintergrund, erstelle einfarbiges Bild
        if img is None:
            img = Image.new("RGB", args.size, color=bg_color)
        # Text auf Bild zeichnen
        img_with_text = draw_text_on_image(img, quote, font, text_color, args.position)
        # Speichern
        filename = os.path.join(output_dir, f"quote_{idx:03d}.png")
        img_with_text.save(filename)
        print(f"Gespeichert: {filename}")


if __name__ == "__main__":
    main()
