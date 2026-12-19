#!/usr/bin/env python3
"""Convert a RenderCV YAML file into an ATS-friendly .docx backup."""

import argparse
import re
from pathlib import Path
from typing import Any, Dict, Iterable, List

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt, RGBColor
from ruamel.yaml import YAML

ACCENT_RGB = RGBColor(0, 79, 144)
MUTED_RGB = RGBColor(90, 90, 90)
BOLD_TOKEN_RE = re.compile(r"(\*\*.*?\*\*)")


def add_formatted_runs(paragraph: Any, text: str, font_size: int = 10, color: RGBColor | None = None) -> None:
    """Append text to a paragraph while rendering **bold** markdown spans."""
    for part in BOLD_TOKEN_RE.split(str(text)):
        if not part:
            continue
        is_bold = part.startswith("**") and part.endswith("**") and len(part) > 4
        clean = part[2:-2] if is_bold else part
        run = paragraph.add_run(clean)
        run.bold = is_bold
        run.font.name = "Calibri"
        run.font.size = Pt(font_size)
        if color is not None:
            run.font.color.rgb = color


def add_section_heading(doc: Document, title: str) -> None:
    """Add a styled section heading with a subtle bottom border."""
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(10)
    p.paragraph_format.space_after = Pt(4)
    run = p.add_run(title.upper())
    run.bold = True
    run.font.name = "Calibri"
    run.font.size = Pt(11)
    run.font.color.rgb = ACCENT_RGB

    p_pr = p._p.get_or_add_pPr()
    p_bdr = OxmlElement("w:pBdr")
    bottom = OxmlElement("w:bottom")
    bottom.set(qn("w:val"), "single")
    bottom.set(qn("w:sz"), "6")
    bottom.set(qn("w:space"), "2")
    bottom.set(qn("w:color"), "004F90")
    p_bdr.append(bottom)
    p_pr.append(p_bdr)


def format_date_range(entry: Dict[str, Any]) -> str:
    """Format start_date/end_date or single date field."""
    if entry.get("date"):
        return str(entry["date"])
    start = entry.get("start_date", "")
    end = entry.get("end_date", "")
    if start and end:
        return f"{start} – {end}"
    return str(start or end or "")


def render_header(doc: Document, cv: Dict[str, Any]) -> None:
    """Render candidate name, headline, and contact line."""
    name_p = doc.add_paragraph()
    name_p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    name_p.paragraph_format.space_before = Pt(0)
    name_p.paragraph_format.space_after = Pt(2)
    name_run = name_p.add_run(cv.get("name", ""))
    name_run.bold = True
    name_run.font.name = "Calibri"
    name_run.font.size = Pt(20)
    name_run.font.color.rgb = ACCENT_RGB

    if cv.get("headline"):
        head_p = doc.add_paragraph()
        head_p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        head_p.paragraph_format.space_after = Pt(2)
        head_run = head_p.add_run(str(cv["headline"]))
        head_run.font.name = "Calibri"
        head_run.font.size = Pt(10.5)
        head_run.font.color.rgb = MUTED_RGB

    contacts: List[str] = []
    for key in ("location", "phone", "email", "website"):
        if cv.get(key):
            contacts.append(str(cv[key]))
    for net in cv.get("social_networks") or []:
        if isinstance(net, dict) and net.get("network") and net.get("username"):
            if net["network"].lower() == "linkedin":
                contacts.append(f"linkedin.com/in/{net['username']}")
            else:
                contacts.append(f"{net['network']}: {net['username']}")

    if contacts:
        contact_p = doc.add_paragraph()
        contact_p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        contact_p.paragraph_format.space_after = Pt(6)
        c_run = contact_p.add_run("  |  ".join(contacts))
        c_run.font.name = "Calibri"
        c_run.font.size = Pt(9.5)
        c_run.font.color.rgb = MUTED_RGB


def render_bullets(doc: Document, items: Iterable[str]) -> None:
    """Render a sequence of bullet points."""
    for item in items:
        p = doc.add_paragraph(style="List Bullet")
        p.paragraph_format.space_before = Pt(1)
        p.paragraph_format.space_after = Pt(2)
        add_formatted_runs(p, str(item), font_size=10)


def render_section_entries(doc: Document, entries: List[Any]) -> None:
    """Render heterogeneous RenderCV section entries."""
    for entry in entries:
        if isinstance(entry, str):
            p = doc.add_paragraph()
            p.paragraph_format.space_before = Pt(1)
            p.paragraph_format.space_after = Pt(3)
            add_formatted_runs(p, entry, font_size=10)
        elif isinstance(entry, dict) and "label" in entry and "details" in entry:
            p = doc.add_paragraph()
            p.paragraph_format.space_before = Pt(1)
            p.paragraph_format.space_after = Pt(2)
            lbl = p.add_run(f"{entry['label']}: ")
            lbl.bold = True
            lbl.font.name = "Calibri"
            lbl.font.size = Pt(10)
            add_formatted_runs(p, str(entry["details"]), font_size=10)
        elif isinstance(entry, dict) and ("company" in entry or "institution" in entry or "name" in entry):
            title_left = entry.get("position") or entry.get("degree") or entry.get("name") or ""
            org = entry.get("company") or entry.get("institution") or ""
            dates = format_date_range(entry)
            header_parts = [part for part in (title_left, org, dates) if part]
            p = doc.add_paragraph()
            p.paragraph_format.space_before = Pt(5)
            p.paragraph_format.space_after = Pt(2)
            run = p.add_run("  |  ".join(header_parts))
            run.bold = True
            run.font.name = "Calibri"
            run.font.size = Pt(10.5)
            if entry.get("summary"):
                sp = doc.add_paragraph()
                sp.paragraph_format.space_after = Pt(2)
                add_formatted_runs(sp, str(entry["summary"]), font_size=10)
            if entry.get("highlights"):
                render_bullets(doc, entry["highlights"])
        elif isinstance(entry, dict) and "bullet" in entry:
            render_bullets(doc, [str(entry["bullet"])])


def convert_yaml_to_docx(yaml_path: Path, out_path: Path) -> Path:
    """Load RenderCV YAML and write a formatted .docx file."""
    safe_yaml = YAML(typ="safe")
    data = safe_yaml.load(yaml_path.read_text(encoding="utf-8"))
    cv = data.get("cv", {})

    doc = Document()
    for section in doc.sections:
        section.top_margin = Inches(0.6)
        section.bottom_margin = Inches(0.6)
        section.left_margin = Inches(0.65)
        section.right_margin = Inches(0.65)

    render_header(doc, cv)
    for title, entries in (cv.get("sections") or {}).items():
        add_section_heading(doc, str(title))
        if isinstance(entries, list):
            render_section_entries(doc, entries)

    out_path.parent.mkdir(parents=True, exist_ok=True)
    doc.save(str(out_path))
    return out_path


def main() -> int:
    parser = argparse.ArgumentParser(description="Export RenderCV YAML to a .docx backup.")
    parser.add_argument("yaml_file", type=Path, help="Path to RenderCV YAML file")
    parser.add_argument("-o", "--output", type=Path, default=None, help="Output .docx path")
    args = parser.parse_args()

    out_path = args.output or args.yaml_file.with_suffix(".docx")
    saved = convert_yaml_to_docx(args.yaml_file, out_path)
    print(f"Saved DOCX backup: {saved}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
