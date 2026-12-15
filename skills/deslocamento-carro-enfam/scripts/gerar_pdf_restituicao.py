#!/usr/bin/env python3
"""Gera PDF organizado de comprovantes de deslocamento em veículo próprio (IN Enfam n. 4/2025, art. 7º).

Uso:
    python3 gerar_pdf_restituicao.py --manifest manifest.json

O arquivo manifest.json deve conter:
{
  "output_pdf": "/caminho/para/comprovantes.pdf",
  "title": "Comprovantes de Deslocamento em Veículo Próprio — Disciplina SIGLA",
  "meta_lines": ["<b>Disciplina:</b> ...", ...],
  "pedagio_section_title": "1. Comprovantes de Pedágio (...)",
  "pedagio_rows": [["Data / Hora", "Sentido", "Praça de Pedágio", "Valor"], ...],
  "pedagio_total": "R$ ...",
  "combustivel_section_title": "2. Cupons Fiscais de Abastecimento Anexos",
  "combustivel_rows": [["Data / Hora", "Estabelecimento / Local", "NFC-e / Combustível", "Valor"], ...],
  "combustivel_total": "R$ ...",
  "note_text": "Nota: ...",
  "toll_images": [{"label": "...", "path": "/caminho/img.jpg"}, ...],
  "fuel_images": [{"label": "...", "path": "/caminho/cupom.heic"}, ...]
}
"""

import argparse
import json
import subprocess
import tempfile
from pathlib import Path

from PIL import Image, ImageOps
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.platypus import (
    Image as RLImage,
    PageBreak,
    Paragraph,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)


def ensure_jpeg(src_path: Path, work_dir: Path) -> Path:
    """Converte HEIC para JPEG via sips (macOS) quando necessário."""
    if src_path.suffix.lower() in {".heic", ".heif"}:
        converted = work_dir / f"{src_path.stem}_conv.jpg"
        subprocess.run(
            ["sips", "-s", "format", "jpeg", str(src_path), "--out", str(converted)],
            check=True,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
        return converted
    return src_path


def prep_image(src_path: Path, work_dir: Path, force_portrait: bool = False, max_px: int = 1800) -> Path:
    """Normaliza EXIF, força retrato quando solicitado e redimensiona para o PDF."""
    jpeg_src = ensure_jpeg(src_path, work_dir)
    out_path = work_dir / f"{src_path.stem}_prep.jpg"
    with Image.open(jpeg_src) as im:
        im = ImageOps.exif_transpose(im)
        if force_portrait and im.width > im.height:
            im = im.rotate(-90, expand=True)
        if im.mode != "RGB":
            im = im.convert("RGB")
        im.thumbnail((max_px, max_px), Image.Resampling.LANCZOS)
        im.save(out_path, "JPEG", quality=88)
    return out_path


def fit_rl_image(img_path: Path, max_w: float, max_h: float) -> RLImage:
    with Image.open(img_path) as im:
        w, h = im.size
    scale = min(max_w / w, max_h / h)
    return RLImage(str(img_path), width=w * scale, height=h * scale)


def build_pdf(manifest: dict) -> Path:
    out_pdf = Path(manifest["output_pdf"])
    out_pdf.parent.mkdir(parents=True, exist_ok=True)

    styles = getSampleStyleSheet()
    style_title = ParagraphStyle(
        "TitleCustom", parent=styles["Heading1"], fontSize=14, leading=18,
        spaceAfter=6, textColor=colors.HexColor("#1B365D"),
    )
    style_sub = ParagraphStyle("SubCustom", parent=styles["Normal"], fontSize=10, leading=14, spaceAfter=4)
    style_h2 = ParagraphStyle(
        "H2Custom", parent=styles["Heading2"], fontSize=11, leading=14,
        spaceBefore=10, spaceAfter=6, textColor=colors.HexColor("#1B365D"),
    )
    style_note = ParagraphStyle(
        "NoteCustom", parent=styles["Normal"], fontSize=8.5, leading=11.5,
        textColor=colors.HexColor("#444444"),
    )

    doc = SimpleDocTemplate(
        str(out_pdf), pagesize=A4,
        leftMargin=16 * mm, rightMargin=16 * mm, topMargin=15 * mm, bottomMargin=15 * mm,
    )
    story = [Paragraph(manifest["title"], style_title)]
    for line in manifest.get("meta_lines", []):
        story.append(Paragraph(line, style_sub))
    story.append(Spacer(1, 6))

    if manifest.get("pedagio_rows"):
        story.append(Paragraph(manifest.get("pedagio_section_title", "1. Comprovantes de Pedágio"), style_h2))
        t_ped = Table(manifest["pedagio_rows"], colWidths=[26 * mm, 24 * mm, 92 * mm, 32 * mm])
        t_ped.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#1B365D")),
            ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
            ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
            ("FONTSIZE", (0, 0), (-1, -1), 8.5),
            ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#CCCCCC")),
            ("ALIGN", (3, 0), (3, -1), "RIGHT"),
            ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#F5F7FA")]),
            ("TOPPADDING", (0, 0), (-1, -1), 4),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
        ]))
        story.append(t_ped)
        story.append(Spacer(1, 4))
        if manifest.get("pedagio_total"):
            story.append(Paragraph(f"<b>Total de pedágios comprovados:</b> {manifest['pedagio_total']}", style_sub))

    if manifest.get("combustivel_rows"):
        story.append(Paragraph(manifest.get("combustivel_section_title", "2. Cupons Fiscais de Abastecimento"), style_h2))
        t_comb = Table(manifest["combustivel_rows"], colWidths=[24 * mm, 54 * mm, 68 * mm, 28 * mm])
        t_comb.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#1B365D")),
            ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
            ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
            ("FONTSIZE", (0, 0), (-1, -1), 8.5),
            ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#CCCCCC")),
            ("ALIGN", (3, 0), (3, -1), "RIGHT"),
            ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#F5F7FA")]),
            ("TOPPADDING", (0, 0), (-1, -1), 4),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
        ]))
        story.append(t_comb)
        story.append(Spacer(1, 4))
        if manifest.get("combustivel_total"):
            story.append(Paragraph(f"<b>Total em combustível nos cupons anexos:</b> {manifest['combustivel_total']}", style_sub))

    if manifest.get("note_text"):
        story.append(Spacer(1, 4))
        story.append(Paragraph(manifest["note_text"], style_note))

    with tempfile.TemporaryDirectory() as tmp:
        work_dir = Path(tmp)
        toll_imgs = manifest.get("toll_images", [])
        if toll_imgs:
            for i in range(0, len(toll_imgs), 2):
                story.append(PageBreak())
                story.append(Paragraph("Anexo I — Comprovantes de Pedágio", style_h2))
                chunk = toll_imgs[i:i + 2]
                labels = [Paragraph(f"<b>{item['label']}</b>", style_sub) for item in chunk]
                cells = [
                    fit_rl_image(prep_image(Path(item["path"]), work_dir, force_portrait=False, max_px=1400), 84 * mm, 215 * mm)
                    for item in chunk
                ]
                col_w = [88 * mm] * len(chunk)
                t_imgs = Table([labels, cells], colWidths=col_w)
                t_imgs.setStyle(TableStyle([
                    ("ALIGN", (0, 0), (-1, -1), "CENTER"),
                    ("VALIGN", (0, 0), (-1, -1), "TOP"),
                ]))
                story.append(t_imgs)

        for idx, item in enumerate(manifest.get("fuel_images", []), start=1):
            story.append(PageBreak())
            story.append(Paragraph(f"Anexo II.{idx} — {item['label']}", style_h2))
            prepped = prep_image(Path(item["path"]), work_dir, force_portrait=True, max_px=1800)
            story.append(fit_rl_image(prepped, 174 * mm, 240 * mm))

        doc.build(story)

    return out_pdf


def main() -> None:
    parser = argparse.ArgumentParser(description="Gera PDF de comprovantes de deslocamento em veículo próprio.")
    parser.add_argument("--manifest", required=True, help="Caminho para o arquivo JSON de configuração.")
    args = parser.parse_args()

    manifest = json.loads(Path(args.manifest).read_text(encoding="utf-8"))
    out_pdf = build_pdf(manifest)
    print(f"PDF gerado: {out_pdf}")


if __name__ == "__main__":
    main()
