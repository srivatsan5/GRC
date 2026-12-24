"""
Project Lab Examination write-up (Word + PDF): abstract, objectives, methodology,
system architecture, conclusion, future enhancements.

    node docs/exam/arch_figure.cjs            (architecture diagram)
    python3 -I docs/exam/build_writeup.py
    soffice --headless --convert-to pdf --outdir docs/exam docs/exam/ERMA-GRC_Exam_Writeup.docx
"""
import re
from pathlib import Path
import docx
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt, RGBColor

HERE = Path(__file__).resolve().parent
OUT = HERE / 'ERMA-GRC_Exam_Writeup.docx'
FONT = 'Calibri'
GREEN = RGBColor(0x0E, 0x5A, 0x3E)
GREY = RGBColor(0x55, 0x55, 0x55)

d = docx.Document()
for s in d.sections:
    s.page_width, s.page_height = Inches(8.27), Inches(11.69)
    s.left_margin = s.right_margin = Inches(0.85)
    s.top_margin = s.bottom_margin = Inches(0.75)
st = d.styles['Normal']
st.font.name, st.font.size = FONT, Pt(11)
st.element.get_or_add_rPr().get_or_add_rFonts().set(qn('w:eastAsia'), FONT)
st.paragraph_format.space_after = Pt(3)
st.paragraph_format.line_spacing = 1.12


def run(p, text, bold=False, italic=False, size=None, color=None):
    r = p.add_run(text)
    r.bold, r.italic = bold, italic
    r.font.name = FONT
    if size:
        r.font.size = Pt(size)
    if color:
        r.font.color.rgb = color
    return r


def rich(p, text, size=None):
    for part in re.split(r'(\*\*[^*]+\*\*)', text):
        if part.startswith('**'):
            run(p, part[2:-2], bold=True, size=size)
        elif part:
            run(p, part, size=size)


def shade(cell, hex_):
    tcPr = cell._tc.get_or_add_tcPr()
    sh = OxmlElement('w:shd'); sh.set(qn('w:val'), 'clear'); sh.set(qn('w:color'), 'auto'); sh.set(qn('w:fill'), hex_)
    tcPr.append(sh)


def h1(num, text):
    """Section heading with a green rule under it."""
    p = d.add_paragraph()
    p.paragraph_format.space_before = Pt(12)
    p.paragraph_format.space_after = Pt(5)
    p.paragraph_format.keep_with_next = True
    run(p, f'{num}.  {text}', bold=True, size=15, color=GREEN)
    pPr = p._p.get_or_add_pPr()
    b = OxmlElement('w:pBdr'); bt = OxmlElement('w:bottom')
    for k, v in (('val', 'single'), ('sz', '8'), ('space', '1'), ('color', '0E5A3E')):
        bt.set(qn(f'w:{k}'), v)
    b.append(bt); pPr.append(b)


def h2(text):
    p = d.add_paragraph()
    p.paragraph_format.space_before = Pt(6)
    p.paragraph_format.space_after = Pt(2)
    p.paragraph_format.keep_with_next = True
    run(p, text, bold=True, size=11.5)


def items(lst, numbered=False, indent=0.3):
    for i, t in enumerate(lst, 1):
        p = d.add_paragraph()
        p.paragraph_format.left_indent = Inches(indent)
        p.paragraph_format.first_line_indent = Inches(-0.22)
        p.paragraph_format.space_after = Pt(2)
        rich(p, (f'{i}.  ' if numbered else '•  ') + t)


def table(rows, widths, size=10, head='E3EFE8'):
    t = d.add_table(rows=len(rows), cols=len(rows[0]))
    t.style = 'Table Grid'
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    t.autofit = False
    lay = OxmlElement('w:tblLayout'); lay.set(qn('w:type'), 'fixed'); t._tbl.tblPr.append(lay)
    for j, w in enumerate(widths):
        t.columns[j].width = Inches(w)
    for i, r in enumerate(rows):
        for j, c in enumerate(r):
            cell = t.cell(i, j)
            cell.width = Inches(widths[j])
            p = cell.paragraphs[0]
            p.paragraph_format.space_after = Pt(1)
            if i == 0:
                run(p, c, bold=True, size=size); shade(cell, head)
            else:
                rich(p, c, size)
    for r in t.rows:
        trPr = r._tr.get_or_add_trPr()
        cs = OxmlElement('w:cantSplit'); cs.set(qn('w:val'), 'true'); trPr.append(cs)
    d.add_paragraph().paragraph_format.space_after = Pt(2)


def note(text):
    t = d.add_table(rows=1, cols=1); t.alignment = WD_TABLE_ALIGNMENT.CENTER
    c = t.cell(0, 0); c.width = Inches(6.5); shade(c, 'F6F1E6')
    rich(c.paragraphs[0], text, 10)
    d.add_paragraph().paragraph_format.space_after = Pt(2)


# ================================================================ title block
p = d.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER; p.paragraph_format.space_after = Pt(0)
run(p, 'ERMA-GRC', bold=True, size=26, color=GREEN)
p = d.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER; p.paragraph_format.space_after = Pt(2)
run(p, 'A Trustworthy Governance, Risk and Compliance (GRC) System', size=14)
p = d.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER; p.paragraph_format.space_after = Pt(6)
run(p, 'Project Lab Examination: write-up notes  ·  BCG786 Project Phase II  ·  Dept. of CSE, Atria Institute of Technology', size=9.5, color=GREY)
table([
    ['Team member', 'USN'],
    ['Srivatsan B', '1AT23CG104'],
    ['Raja Vishnu', '1AT23CG080'],
    ['Rithvik R', '1AT23CG084'],
    ['Niranthar M Javagal', '1AT23CG071'],
], [3.0, 2.0], size=10)

# ================================================================ 1 abstract
h1(1, 'Abstract')
items([
    '**Context:** GRC (governance, risk and compliance) systems hold the evidence that boards, auditors and regulators use to judge whether risks are controlled: risk ratings, approvals and audit trails.',
    '**Problem:** an audit of an existing GRC application showed that it invented risk ratings, overwrote approvals, trusted self-declared administrator headers, kept an editable audit trail in the browser and reported failed database saves as successes.',
    '**Approach:** from the audit we identified **seven failure modes (F1–F7)** and derived **seven design principles (DP1–DP7)** from established security and audit theory.',
    '**Solution:** we built **ERMA-GRC**, a full-stack risk management system on these principles: a Next.js web app, a Node.js API and an Oracle Autonomous Database.',
    '**Evaluation:** both systems were tested on **23 scenarios** over identical stored data.',
    '**Result:** the old system prevented **4 of 18** audit-derived failures; ERMA-GRC prevented **all 18**, and **3 of 4** further scenarios beyond the audit.',
    '**Honest limitations:** a KRI status could still be declared by a client calling the API directly, and an insider holding the audit key could rewrite the audit trail.',
    '**Keywords:** assurance integrity; GRC; enterprise risk management; separation of duties; tamper-evident audit trail; design science.',
])
h2('Results at a glance')
table([
    ['Scenario group', 'Old system prevented', 'ERMA-GRC prevented'],
    ['18 audit-derived scenarios', '4 / 18', '**18 / 18**'],
    ['4 scenarios beyond the audit', '0 / 4', '**3 / 4**'],
    ['1 boundary scenario (expected to fail)', '0 / 1', '0 / 1'],
    ['All 23 scenarios', '4', '**21**'],
], [3.2, 1.6, 1.6])

# ================================================================ 2 objectives
h1(2, 'Objectives')
items([
    '**Audit** an existing GRC application\u2019s code and runtime behaviour, and identify the design failures that corrupt assurance evidence.',
    '**Derive design principles** that prevent each failure, grounded in established theory.',
    '**Design and build ERMA-GRC**, a secure, full-lifecycle risk management (RCSA) system.',
    '**Enforce on the server:** sign-in, role-based access, maker-checker approval and separation of duties.',
    '**Keep a tamper-evident audit trail** that records the real signed-in user for every action.',
    '**Never show invented values:** display \u201cNot rated\u201d instead of guessed ratings, and show errors instead of false success.',
    '**Store all records in one database** (Oracle Autonomous Database) instead of the browser.',
    '**Evaluate** the old and new systems on the same data, and report both results and limitations.',
], numbered=True)

# ================================================================ 3 methodology
h1(3, 'Methodology')
h2('3.1 Research method: design science research (six steps)')
items([
    '**Problem identification:** a code and runtime audit of the existing system, which found 7 failure modes.',
    '**Objectives:** what a trustworthy GRC system must guarantee.',
    '**Design:** 7 design principles (DP1–DP7), each linked to a failure mode and a theory.',
    '**Development:** ERMA-GRC built in five phases (3.2).',
    '**Demonstration:** deployed on Oracle Autonomous Database (216 tables, 247 enforced foreign keys).',
    '**Evaluation and communication:** 23 scenarios under a protocol time-stamped in the repository before the run; results communicated through the research paper.',
], numbered=True)
h2('3.2 Development phases')
table([
    ['Phase', 'Work done'],
    ['Phase 0', 'Removed secrets from the code and locked down configuration'],
    ['Phase 1', 'New authenticated API: sessions, roles, validation, audit chain'],
    ['Phase 2', 'All screens on real database data; nothing invented or stored only in the browser'],
    ['Phase 3', 'Complete UI redesign (Charter design system)'],
    ['Phase 4', 'Production engineering: Docker, CI pipeline, automated tests, structured logs'],
], [1.1, 5.3])
h2('3.3 Failure modes and the design principles that fix them')
table([
    ['Failure mode (old system)', 'Design principle (ERMA-GRC)'],
    ['F1  Fabricated values', 'DP1  Evidence provenance'],
    ['F2  Decisions overwritten by defaults', 'DP2  Decision preservation'],
    ['F3  Client-side or absent enforcement', 'DP3  Server-enforced separation of duties'],
    ['F4  Forgeable audit trail', 'DP4  Tamper-evident, actor-bound trail'],
    ['F5  Silent failure reported as success', 'DP5  Fail-visible operation'],
    ['F6  Fragmented system of record', 'DP6  Single system of record'],
    ['F7  Destructive actions on invented records', 'DP1  Evidence provenance (no placeholder rows)'],
    ['Metric status declared by the client', 'DP7  Computed, not declared, metrics'],
], [3.2, 3.2])
h2('3.4 Testing')
items([
    '**94** API tests, **21** web unit tests and **49** end-to-end browser checks.',
    'All run in a **GitHub Actions CI pipeline** on every push, together with lint, type checks and npm audit (dependency security scan).',
])

# ================================================================ 4 architecture
h1(4, 'System Architecture')
para = d.add_paragraph(); para.alignment = WD_ALIGN_PARAGRAPH.CENTER
para.add_run().add_picture(str(HERE / 'architecture.png'), width=Inches(6.3))
p = d.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
run(p, 'Fig. 1. Three-tier architecture of ERMA-GRC (draw this diagram in the answer sheet).', italic=True, size=9.5, color=GREY)
h2('4.1 Presentation tier (web app)')
items([
    '**Technology:** Next.js, React, TypeScript, Tailwind CSS.',
    '**Dashboard and analytics:** dashboard, heatmaps, KRIs, reports.',
    '**RCSA lifecycle:** assessment cycles, risk register, inherent assessment, controls and mitigation, monitoring.',
    '**Controls and policy:** control library, risk appetite, policies, approvals.',
    '**Enterprise risk:** vendors, incidents, business continuity, scenarios.',
    '**Administration:** users, settings, audit trail.',
])
h2('4.2 Application tier (API)')
items([
    '**Authentication:** passwords hashed with scrypt; the account locks for 15 minutes after 5 failed attempts.',
    '**Sessions:** a JWT in an httpOnly cookie, valid for 8 hours.',
    '**Five roles:** Administrator, Risk Manager, Assessor, Auditor, Viewer.',
    '**Maker-checker:** the creator of a record cannot approve it.',
    '**Validation:** every request is checked with zod; only allow-listed tables and columns can be reached.',
    '**Audit trail:** each entry is HMAC-SHA-256 hash-chained to the one before, so any edit or deletion is detected.',
])
h2('4.3 Data tier (database)')
items([
    '**Oracle Autonomous Database (23ai)**, reached through ORDS REST with OAuth2 client credentials.',
    'The API never holds database passwords.',
])
h2('4.4 Deployment and risk model')
items([
    '**Deployment:** two Docker images (web and API), health and readiness checks, structured JSON logs.',
    '**Risk score** = likelihood (1–5) × impact (1–5), giving 1–25.',
    '**Bands:** Low below 7 · Moderate 7–11 · High 12–15 · Critical 16 and above.',
    '**SLE** (single loss expectancy) is entered by the assessor, never derived.',
])

# ================================================================ 5 conclusion
h1(5, 'Conclusion')
items([
    'A GRC system\u2019s own design can **fabricate assurance evidence**, even without any attacker.',
    'Ordinary design choices made the old system **a source of risk instead of a control**.',
    'ERMA-GRC, built on seven design principles, **prevented all 18 audit-derived failures**; the old system prevented 4.',
    '**The principles depend on each other:** separation of duties is only as reliable as the audit trail it reads.',
    'A rule checked only in the browser gives no assurance; **enforcement must sit on the server**.',
    'Reporting the system\u2019s own two failures honestly is **part of the contribution**.',
])

# ================================================================ 6 future
h1(6, 'Future Enhancements')
items([
    '**Server-side metrics:** compute every metric on the server, including KRI status (fixes limitation G4).',
    '**External anchoring:** anchor the audit trail outside the system, for example by publishing periodic hashes (fixes limitation L1).',
    '**Accounts in Oracle:** move user accounts and the audit chain from the API server into the database.',
    '**Single sign-on:** SAML or OpenID Connect with the organisation\u2019s identity provider.',
    '**Alerts:** email and in-app alerts for KRI breaches and pending approvals.',
    '**Quantitative risk:** FAIR and Monte Carlo simulation alongside the likelihood × impact matrix.',
    '**Real-world evaluation:** studies with practitioners in an organisation, and comparison with other GRC products.',
    '**Reach:** mobile-friendly views and multi-organisation support.',
], numbered=True)

# ================================================================ research paper
h1(7, 'Research Paper (mention during the demonstration)')
items([
    '**Title:** \u201cWhen Software Fabricates Assurance: Seven Design Principles for Trustworthy Governance, Risk and Compliance Systems\u201d.',
    '**Conference:** LEAD-2027, IIM Shillong (20–22 January 2027), Track 1: Information Systems: Theory and Practice.',
    '**Status:** full paper submitted. ____________________ (write the current status: under review / accepted).',
])
note('**Tip for the answer sheet:** write each heading, then 5–8 points under it. Draw Fig. 1 neatly with the three tiers and the labelled arrows. Learn the numbers by heart: **7 failure modes, 7 principles, 23 scenarios, 4/18 vs 18/18, 3/4, 94 + 21 + 49 tests, 216 tables.**')

d.core_properties.title = 'ERMA-GRC: Project Lab Examination write-up'
d.core_properties.author = ''
d.save(OUT)
print('written', OUT)
