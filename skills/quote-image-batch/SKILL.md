---
name: quote-image-batch
description: Erzeugt Zitatbilder in Serie mit einem generierten oder vorhandenen Hintergrund und platziert den Zitattext typografisch korrekt.  Verwenden Sie diesen Skill, wenn Sie viele Zitatbilder erstellen wollen.
---

# Quote‑Image‑Batch

Dieser Skill dient dazu, eine Liste von Zitaten in ansprechende Bilder zu verwandeln und in einem Lauf auszugeben.  Er nutzt die OpenAI‑Image‑API zum Erzeugen passender Hintergründe (optional) und das Python‑Paket Pillow, um den Text sauber auf dem Bild zu platzieren.  Wenn Sie bereits eigene Hintergründe haben, können Sie diese verwenden und den Schritt zur Hintergrundgenerierung überspringen.

## Wann dieser Skill verwendet werden soll

* Wenn der Nutzer mehrere Zitatbilder in einem Durchgang erstellen möchte.
* Wenn der Nutzer für jedes Zitat einen passenden Hintergrund generieren oder einen vorhandenen Hintergrund verwenden will.
* Wenn der Nutzer Schriftdetails (z. B. Farbe, Schriftart, Position) vorgeben möchte.

## Voraussetzungen

* Python‑Pakete `openai` und `pillow` müssen installiert sein【669793921774392†L54-L64】.
* Die Umgebungsvariable `OPENAI_API_KEY` muss gesetzt sein, wenn Hintergründe per OpenAI‑Image‑API generiert werden【669793921774392†L66-L74】.  Ohne Schlüssel verwendet das Skript einfarbige Hintergründe.
* Eine CSV‑Datei `quotes.csv` mit mindestens einer Spalte `quote`.  Optional können zusätzliche Spalten wie `theme` (z. B. „Natur“, „Mauer“) enthalten sein.

## Eingaben

* **quotes.csv** – CSV‑Datei mit Zitaten; erste Spalte `quote`, optionale zweite Spalte `theme` oder `background_image` für individuelle Hintergründe.
* **Schriftart** – Pfad zu einer TrueType‑Schriftdatei (`.ttf`). Falls keine Angabe erfolgt, wird die Systemschrift verwendet.
* **Farben und Position** – Optional: Textfarbe (RGB‑Hex), Hintergrundfarbe, Position (zentriert, unten, oben).  Diese Parameter werden dem Skript übergeben.
* **Bildgröße** – Optional: gewünschte Breite x Höhe (z. B. `1024x1024`).

## Ablauf

1. **Eingaben sammeln:**  Stellen Sie sicher, dass `quotes.csv` vorhanden ist.  Prüfen Sie, ob ein API‑Schlüssel gesetzt ist, um Hintergründe generieren zu können.
2. **Hintergrund generieren oder laden:**  
   * Wenn die CSV‑Datei eine Spalte `background_image` enthält, laden Sie diese Bilder aus dem Dateisystem.
   * Wenn keine Hintergrundbilder vorhanden sind, generiert das Skript für jede Zeile einen Hintergrund.  Der Prompt setzt sich zusammen aus der optionalen `theme`‑Angabe plus einer Standardbeschreibung (z. B. „stimmungsvolles Naturbild“).  Der wörtliche Zitattext wird in Anführungszeichen gesetzt und typografische Details werden als Constraints angegeben【837936382169532†L293-L297】.
3. **Text platzieren:**  Der Text wird auf dem Hintergrund zentriert oder an anderer Stelle positioniert.  Lange Zitate werden mittels Zeilenumbruch (`textwrap`) über mehrere Zeilen verteilt.  Schrifteinstellungen und Farbe können angepasst werden.
4. **Bilder speichern:**  Die fertigen Bilder werden im Unterordner `output/quote-images` gespeichert.  Die Dateinamen orientieren sich an der Zeilennummer (`quote_001.png` usw.).
5. **Rückgabe:**  Am Ende wird eine Übersicht der generierten Dateien ausgegeben.

## Aufruf

Führen Sie das Skript `scripts/generate_quote_images.py` aus diesem Skill-Verzeichnis aus:

```bash
python3 scripts/generate_quote_images.py --csv quotes.csv --font path/to/font.ttf --size 1024x1024 --text_color "#FFFFFF" --bg_color "#000000"
```

Verfügbare Parameter:

* `--csv` – Pfad zur Eingabe‑CSV.
* `--font` – (optional) Pfad zu einer `.ttf`‑Schriftdatei.
* `--size` – (optional) Bildgröße im Format `BreitexHöhe` (Standard `1024x1024`).
* `--text_color` – (optional) Hex‑Farbcode für den Text (Standard weiß).
* `--bg_color` – (optional) Hex‑Farbcode für den Hintergrund, falls keine API genutzt wird.

## Hinweise zur Promptgestaltung

* Text im Bild sollte wörtlich und in Anführungszeichen angegeben werden und mit Typografie‑Angaben wie Schriftstil, Größe, Farbe und Platzierung ergänzt werden【837936382169532†L293-L297】.
* Bei ungewöhnlichen oder langen Wörtern kann buchstabiertes Schreiben die Genauigkeit der Texterkennung verbessern【837936382169532†L293-L297】.
* Für Batch‑Generierung von Hintergründen kann der Imagegen‑Skill verwendet werden; das Skript vereinfacht diese Funktionalität, indem es den Aufruf automatisiert【669793921774392†L17-L22】.
