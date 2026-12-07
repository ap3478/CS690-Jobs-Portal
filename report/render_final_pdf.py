"""Render report/FINAL_REPORT.md to a PDF in the handout's format (11 pt, one-inch margins).

Usage: python report/render_final_pdf.py [output.pdf]   (default: docs/final-report.pdf)
Needs: pip install markdown==3.7 weasyprint==63.1  (not part of requirements.txt;
only used to produce the submission PDF).
"""
import sys
from pathlib import Path

import markdown
from weasyprint import HTML

ROOT = Path(__file__).resolve().parent
out = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT.parent / "docs" / "final-report.pdf"
md = (ROOT / "FINAL_REPORT.md").read_text(encoding="utf-8")
body = markdown.markdown(md, extensions=["tables", "fenced_code", "attr_list"])

css = """
@page { size: Letter; margin: 1in; @bottom-center { content: counter(page); font-size: 9pt; color: #555; } }
body { font-family: 'DejaVu Serif', 'Times New Roman', serif; font-size: 11pt; line-height: 1.35; color: #111; }
h1 { font-size: 18pt; margin-top: 0; } h2 { font-size: 14pt; margin-top: 1.2em; border-bottom: 1px solid #999; }
table { border-collapse: collapse; width: 100%; margin: 0.5em 0; font-size: 10pt; }
th, td { border: 1px solid #bbb; padding: 3px 5px; vertical-align: top; text-align: left; }
th { background: #eee; }
code { font-family: 'DejaVu Sans Mono', monospace; font-size: 9.5pt; }
td code { overflow-wrap: anywhere; }
img { max-width: 100%; }
blockquote { border-left: 3px solid #c90; margin-left: 0; padding-left: 8px; color: #333; }
"""
HTML(string=f"<html><head><meta charset='utf-8'><style>{css}</style></head><body>{body}</body></html>",
     base_url=str(ROOT)).write_pdf(out)
print(out)
