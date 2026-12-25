"""Automated Top-Company Python DSA PDF Generator with Questions, Answers & Clickable LeetCode Links."""

import html
from pathlib import Path
from typing import List, Optional

from playwright.sync_api import sync_playwright
from pygments import highlight
from pygments.formatters import HtmlFormatter
from pygments.lexers import PythonLexer

from backend.app.core.logging import logger
from backend.app.dsa.curriculum import CLOSING_CAPTION_TELUGU, get_all_dsa_problems, get_dsa_problem
from backend.app.dsa.models import DSAProblemPackage
from backend.app.dsa.video_engine import get_dsa_dir


_PY_FMT = HtmlFormatter(noclasses=True, style="monokai")


def _problem_card_html(pkg: DSAProblemPackage, page_break_before: bool = False) -> str:
    code_html = highlight(pkg.python_code, PythonLexer(), _PY_FMT)
    comps = " • ".join(pkg.companies)
    diff_col = "#10b981" if pkg.difficulty == "Easy" else ("#f59e0b" if pkg.difficulty == "Medium" else "#ef4444")
    brk = "page-break-before: always;" if page_break_before else ""
    lc_url = pkg.leetcode_url or f"https://leetcode.com/problemset/?search={pkg.leetcode_number}"
    return f"""
    <section class="problem-card" style="{brk}">
      <div class="card-header">
        <div>
          <span class="badge-num">#{pkg.problem_index:02d} • DAY {pkg.slot_day:02d} (SLOT {pkg.slot_number})</span>
          <span class="badge-diff" style="background:{diff_col};">{html.escape(pkg.difficulty.upper())}</span>
          <span class="badge-pat">{html.escape(pkg.pattern)}</span>
        </div>
        <a class="lc-btn" href="{html.escape(lc_url)}" target="_blank">
          Solve LeetCode #{pkg.leetcode_number} &rarr;
        </a>
      </div>

      <h2>{html.escape(pkg.title)}</h2>
      <div class="meta-line">
        <strong>Asked At:</strong> {html.escape(comps)} &nbsp;|&nbsp;
        <strong>Time:</strong> <code>{html.escape(pkg.time_complexity)}</code> &nbsp;|&nbsp;
        <strong>Space:</strong> <code>{html.escape(pkg.space_complexity)}</code>
      </div>

      <div class="box statement">
        <div class="box-title">QUESTION</div>
        <p>{html.escape(pkg.problem_statement_simple)}</p>
        <p class="sample-line"><strong>LeetCode Link:</strong> <a href="{html.escape(lc_url)}">{html.escape(lc_url)}</a></p>
      </div>

      <div class="box intuition">
        <div class="box-title">CORE INTUITION &amp; SOLUTION LOGIC (TELUGU-ENGLISH)</div>
        <p>{html.escape(pkg.intuition_summary)}</p>
      </div>

      <div class="code-wrap">
        <div class="code-title">OPTIMAL PYTHON ANSWER (lc_{pkg.leetcode_number}.py)</div>
        {code_html}
        <div class="io-bar">
          <span><strong>Input:</strong> {html.escape(pkg.sample_input_repr or pkg.sample_python_call)}</span>
          <span><strong>Expected Output:</strong> <code>{html.escape(pkg.expected_output)}</code></span>
        </div>
      </div>

      <div class="box challenge">
        <div class="box-title">PRACTICE CHALLENGE &amp; VERIFIED ANSWER</div>
        <p><strong>Challenge:</strong> {html.escape(pkg.challenge_question)}</p>
        <p><strong>Verified Answer:</strong> <code class="ans-pill">{html.escape(pkg.challenge_answer)}</code></p>
      </div>
    </section>
    """


def _wrap_pdf_html(title: str, subtitle: str, body_html: str) -> str:
    return f"""<!DOCTYPE html>
<html>
<head>
<meta charset="utf-8" />
<style>
  @page {{
    size: A4 portrait;
    margin: 13mm 12mm 15mm 12mm;
  }}
  * {{ box-sizing: border-box; }}
  body {{
    font-family: 'Segoe UI', Arial, sans-serif;
    color: #0f172a;
    background: #ffffff;
    margin: 0;
    font-size: 11.5px;
    line-height: 1.48;
  }}
  .hero {{
    background: linear-gradient(135deg, #04122e 0%, #0a2558 100%);
    color: #f8fafc;
    padding: 20px 22px;
    border-radius: 12px;
    border-bottom: 4px solid #facc15;
    margin-bottom: 14px;
  }}
  .hero-brand {{
    color: #facc15;
    font-size: 10px;
    font-weight: 800;
    letter-spacing: 1.4px;
    text-transform: uppercase;
  }}
  .hero h1 {{
    margin: 6px 0 4px 0;
    font-size: 20px;
    color: #ffffff;
  }}
  .hero p {{
    margin: 0;
    color: #bae6fd;
    font-size: 11px;
  }}
  .toc-box {{
    background: #f8fafc;
    border: 1px solid #cbd5e1;
    border-radius: 8px;
    padding: 10px 14px;
    margin-bottom: 14px;
  }}
  .toc-title {{
    font-size: 11px;
    font-weight: 800;
    color: #0a2558;
    margin-bottom: 6px;
  }}
  .toc-table {{
    width: 100%;
    border-collapse: collapse;
    font-size: 9.5px;
  }}
  .toc-table th, .toc-table td {{
    border-bottom: 1px solid #e2e8f0;
    padding: 3px 5px;
    text-align: left;
  }}
  .toc-table th {{
    background: #e2e8f0;
    color: #0f172a;
  }}
  .problem-card {{
    border: 1.5px solid #cbd5e1;
    border-radius: 10px;
    padding: 13px 15px;
    margin-bottom: 14px;
    background: #ffffff;
    page-break-inside: avoid;
  }}
  .card-header {{
    display: flex;
    justify-content: space-between;
    align-items: center;
    gap: 8px;
    margin-bottom: 6px;
  }}
  .badge-num {{
    background: #04122e;
    color: #facc15;
    padding: 3px 8px;
    border-radius: 99px;
    font-weight: 800;
    font-size: 9.5px;
  }}
  .badge-diff {{
    color: #ffffff;
    padding: 3px 8px;
    border-radius: 99px;
    font-weight: 800;
    font-size: 9.5px;
    margin-left: 4px;
  }}
  .badge-pat {{
    background: #e0f2fe;
    color: #0369a1;
    padding: 3px 8px;
    border-radius: 99px;
    font-weight: 700;
    font-size: 9.5px;
    margin-left: 4px;
  }}
  .lc-btn {{
    background: #f59e0b;
    color: #0f172a;
    text-decoration: none;
    padding: 4px 10px;
    border-radius: 6px;
    font-weight: 800;
    font-size: 10px;
  }}
  h2 {{
    margin: 4px 0;
    font-size: 15.5px;
    color: #04122e;
  }}
  .meta-line {{
    font-size: 10.5px;
    color: #334155;
    margin-bottom: 8px;
  }}
  .box {{
    border-radius: 8px;
    padding: 8px 11px;
    margin-bottom: 8px;
  }}
  .box p {{ margin: 3px 0; }}
  .box-title {{
    font-size: 9.5px;
    font-weight: 800;
    letter-spacing: 0.7px;
    margin-bottom: 3px;
  }}
  .statement {{ background: #f8fafc; border-left: 4px solid #0284c7; }}
  .statement .box-title {{ color: #0369a1; }}
  .intuition {{ background: #ecfdf5; border-left: 4px solid #10b981; }}
  .intuition .box-title {{ color: #047857; }}
  .challenge {{ background: #fefce8; border-left: 4px solid #eab308; }}
  .challenge .box-title {{ color: #a16207; }}
  .code-wrap {{
    background: #0b1120;
    border-radius: 8px;
    overflow: hidden;
    margin-bottom: 8px;
    border: 1px solid #334155;
  }}
  .code-title {{
    background: #1e293b;
    color: #facc15;
    font-family: Consolas, monospace;
    font-size: 9.5px;
    font-weight: 700;
    padding: 5px 10px;
  }}
  .code-wrap pre {{
    margin: 0 !important;
    padding: 9px 11px !important;
    font-family: Consolas, monospace !important;
    font-size: 10px !important;
    line-height: 1.42 !important;
    background: #0b1120 !important;
    color: #f8fafc !important;
    white-space: pre-wrap;
  }}
  .io-bar {{
    background: #062820;
    color: #6ee7b7;
    padding: 5px 10px;
    font-size: 10px;
    display: flex;
    justify-content: space-between;
    gap: 10px;
  }}
  .ans-pill {{
    background: #04122e;
    color: #facc15;
    padding: 2px 7px;
    border-radius: 4px;
    font-weight: 800;
  }}
  .sample-line a {{
    color: #0284c7;
    word-break: break-all;
  }}
</style>
</head>
<body>
  <div class="hero">
    <div class="hero-brand">PYTHON DECODED • TOP-COMPANY DSA SERIES (@the_python_master)</div>
    <h1>{html.escape(title)}</h1>
    <p>{html.escape(subtitle)}</p>
  </div>
  {body_html}
</body>
</html>"""


def _render_html_to_pdf(full_html: str, out_pdf: Path) -> Path:
    out_pdf.parent.mkdir(parents=True, exist_ok=True)
    with sync_playwright() as pw:
        browser = pw.chromium.launch(
            args=["--no-sandbox", "--disable-dev-shm-usage", "--disable-setuid-sandbox", "--disable-gpu"]
        )
        page = browser.new_page()
        page.set_content(full_html, wait_until="load")
        page.pdf(
            path=str(out_pdf),
            format="A4",
            print_background=True,
            display_header_footer=True,
            header_template='<div style="font-size:8px;color:#64748b;width:100%;text-align:right;padding-right:12mm;">Python Top-Company DSA Notes (@the_python_master)</div>',
            footer_template='<div style="font-size:8px;color:#64748b;width:100%;text-align:center;">Page <span class="pageNumber"></span> of <span class="totalPages"></span> &nbsp;|&nbsp; Follow @the_python_master for Daily 2 DSA Reels</div>',
        )
        browser.close()
    if not out_pdf.exists() or out_pdf.stat().st_size < 2000:
        raise RuntimeError(f"Generated PDF appears invalid: {out_pdf}")
    logger.info(f"[DSAPDF] Generated PDF ({round(out_pdf.stat().st_size / 1024, 1)} KB): {out_pdf.name}")
    return out_pdf


def generate_single_problem_pdf(problem_index: int, base_dir: Optional[Path] = None) -> Path:
    """Build a dedicated 1-page PDF for one DSA problem with code, answer & clickable LeetCode URL."""
    root = get_dsa_dir(base_dir)
    pkg = get_dsa_problem(problem_index)
    out_pdf = root / "pdfs" / f"DSA_Problem_{pkg.problem_index:02d}_LC{pkg.leetcode_number}.pdf"
    body = _problem_card_html(pkg, page_break_before=False)
    full_html = _wrap_pdf_html(
        title=f"Problem #{pkg.problem_index:02d}: {pkg.title} (LeetCode #{pkg.leetcode_number})",
        subtitle=f"Google • Amazon • Netflix Top-Company Interview Series | Time {pkg.time_complexity} | Space {pkg.space_complexity}",
        body_html=body,
    )
    return _render_html_to_pdf(full_html, out_pdf)


def generate_master_dsa_pdf(
    max_problem_index: Optional[int] = None,
    base_dir: Optional[Path] = None,
) -> Path:
    """Build the complete Top-Company Python DSA Handbook PDF (questions, code, answers & LeetCode links)."""
    root = get_dsa_dir(base_dir)
    all_pkgs = get_all_dsa_problems()
    pkgs: List[DSAProblemPackage] = [
        p for p in all_pkgs if (max_problem_index is None or p.problem_index <= max_problem_index)
    ]
    out_pdf = root / "pdfs" / "Top_Company_DSA_All_Questions_Python.pdf"

    toc_rows = "".join(
        f"<tr><td>#{p.problem_index:02d}</td><td>{html.escape(p.title)}</td><td>{html.escape(p.difficulty)}</td>"
        f"<td>{html.escape(p.pattern)}</td><td><a href='{html.escape(p.leetcode_url)}'>LC #{p.leetcode_number}</a></td>"
        f"<td><code>{html.escape(p.challenge_answer)}</code></td></tr>"
        for p in pkgs
    )
    toc_html = (
        f'<div class="toc-box">'
        f'<div class="toc-title">COMPLETE {len(pkgs)}-QUESTION INDEX (WITH CLICKABLE LEETCODE LINKS &amp; ANSWERS)</div>'
        f'<table class="toc-table"><thead><tr><th>#</th><th>Problem Title</th><th>Level</th><th>Pattern</th><th>LeetCode</th><th>Challenge Ans</th></tr></thead>'
        f'<tbody>{toc_rows}</tbody></table></div>'
    )
    cards = "".join(_problem_card_html(p, page_break_before=(i > 0 and i % 2 == 0)) for i, p in enumerate(pkgs))
    cta_footer = f'<div class="box intuition"><div class="box-title">JOIN DAILY LEARNING</div><p>{html.escape(CLOSING_CAPTION_TELUGU).replace(chr(10), "<br>")}</p></div>'
    full_html = _wrap_pdf_html(
        title=f"Top-Company Python DSA Master Sheet ({len(pkgs)} Solved Questions)",
        subtitle="Asked at Google, Amazon, Netflix, Meta & Microsoft • Optimal Python Code, Verified Outputs & LeetCode Links",
        body_html=toc_html + cards + cta_footer,
    )
    return _render_html_to_pdf(full_html, out_pdf)
