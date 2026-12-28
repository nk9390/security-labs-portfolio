"""Builds incident-report.pdf from incident-report.md. Needs: pip install markdown weasyprint"""
from pathlib import Path
import markdown
from weasyprint import HTML
here = Path(__file__).parent
css = """@page{size:A4;margin:18mm 17mm;@bottom-right{content:counter(page) " / " counter(pages);font:9pt sans-serif;color:#666}}
body{font:11pt/1.45 'DejaVu Sans',Arial,sans-serif;font-size:10.5pt;color:#1c2430}h1{font-size:19pt;line-height:1.2;margin:0 0 10pt}
h2{font-size:14pt;margin:18pt 0 6pt;border-bottom:1px solid #ccd3db;padding-bottom:3pt;break-after:avoid}h3{font-size:11.5pt;margin:12pt 0 4pt;break-after:avoid}
table{border-collapse:collapse;width:100%;margin:6pt 0 10pt}td,th{border:1px solid #d5dbe2;padding:4pt 6pt;text-align:left;vertical-align:top;font-size:10pt}
th{background:#eef1f5}thead:has(th:empty){display:none}tr{break-inside:avoid}code{font-family:'DejaVu Sans Mono',monospace;font-size:9pt;overflow-wrap:anywhere}
img{max-width:100%;max-height:95mm;border:1px solid #d5dbe2;margin:4pt 0}a{color:#1a5fb4;text-decoration:none}li{margin:2pt 0}"""
body = markdown.markdown((here / "incident-report.md").read_text(), extensions=["tables", "sane_lists"])
repo = "https://github.com/nk9390/security-labs-portfolio/blob/azure-vm-setup/azure-honeypot/"
body = body.replace('href="../', f'href="{repo}').replace('href="attack-origins.csv', f'href="{repo}reports/attack-origins.csv')
HTML(string=f"<html lang='en'><head><title>Incident report: CORP-NA01-FS02</title><style>{css}</style></head><body>{body}</body></html>", base_url=str(here)).write_pdf(here / "incident-report.pdf")
