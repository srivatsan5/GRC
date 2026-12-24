"""
Build the team presentation guide for the Project Lab Examination (Word + PDF).

    python3 -I docs/exam/build_team_guide.py
    soffice --headless --convert-to pdf --outdir docs/exam docs/exam/ERMA-GRC_Team_Presentation_Guide.docx
"""
import re
from pathlib import Path
import docx
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt, RGBColor

HERE = Path(__file__).resolve().parent
REPO = HERE.parent.parent
OUT = HERE / 'ERMA-GRC_Team_Presentation_Guide.docx'
IMG = REPO / 'docs/demo/examiner-guide'
FONT = 'Calibri'
GREEN = RGBColor(0x0E, 0x5A, 0x3E)
GREY = RGBColor(0x55, 0x55, 0x55)

# name -> (text colour, background colour, short name)
SPK = {
    'Srivatsan B': ('1F4E79', 'E8EEF6', 'Srivatsan'),
    'Raja Vishnu': ('7A4A00', 'FBF1E2', 'Raja'),
    'Rithvik R': ('5B2C6F', 'F1E9F5', 'Rithvik'),
    'Niranthar M Javagal': ('0E5A3E', 'E8F2EC', 'Niranthar'),
}
SHORT = {v[2]: k for k, v in SPK.items()}

d = docx.Document()
for s in d.sections:
    s.page_width, s.page_height = Inches(8.27), Inches(11.69)
    s.left_margin = s.right_margin = Inches(0.85)
    s.top_margin = s.bottom_margin = Inches(0.75)
st = d.styles['Normal']
st.font.name, st.font.size = FONT, Pt(10.5)
st.element.get_or_add_rPr().get_or_add_rFonts().set(qn('w:eastAsia'), FONT)
st.paragraph_format.space_after = Pt(4)
st.paragraph_format.line_spacing = 1.1

fp = d.sections[0].footer.paragraphs[0]
fp.alignment = WD_ALIGN_PARAGRAPH.CENTER
for tag, attr in (('w:fldChar', 'begin'), ('w:instrText', None), ('w:fldChar', 'separate'), ('w:t', None), ('w:fldChar', 'end')):
    r = fp.add_run(); r.font.size = Pt(9); r.font.color.rgb = GREY
    el = OxmlElement(tag)
    if tag == 'w:fldChar':
        el.set(qn('w:fldCharType'), attr)
    elif tag == 'w:instrText':
        el.set(qn('xml:space'), 'preserve'); el.text = ' PAGE '
    else:
        el.text = '1'
    r._r.append(el)


# ------------------------------------------------------------------ helpers
def rgb(h):
    return RGBColor(int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


def run(p, text, bold=False, italic=False, size=None, color=None, mono=False):
    r = p.add_run(text)
    r.bold, r.italic = bold, italic
    r.font.name = 'Consolas' if mono else FONT
    if size:
        r.font.size = Pt(size)
    if color is not None:
        r.font.color.rgb = color
    return r


def rich(p, text, size=None, color=None):
    for part in re.split(r'(\*\*[^*]+\*\*|`[^`]+`)', text):
        if not part:
            continue
        if part.startswith('**'):
            run(p, part[2:-2], bold=True, size=size, color=color)
        elif part.startswith('`'):
            run(p, part[1:-1], mono=True, size=(size or 10.5) - 1)
        else:
            run(p, part, size=size, color=color)


def para(text, size=None, after=4, italic=False, align=None):
    p = d.add_paragraph()
    p.paragraph_format.space_after = Pt(after)
    if align is not None:
        p.alignment = align
    if italic:
        for part in re.split(r'(\*\*[^*]+\*\*|`[^`]+`)', text):
            if not part:
                continue
            if part.startswith('**'):
                run(p, part[2:-2], bold=True, italic=True, size=size, color=GREY)
            elif part.startswith('`'):
                run(p, part[1:-1], mono=True, size=(size or 10.5) - 1, color=GREY)
            else:
                run(p, part, italic=True, size=size, color=GREY)
    else:
        rich(p, text, size)
    return p


BREAK = {'next': False}


def page_break():
    # The next heading starts a new page ("page break before"), so a page that is
    # already full never gets an extra blank page after it.
    BREAK['next'] = True


def h1(text, color=GREEN):
    p = d.add_paragraph()
    if BREAK['next']:
        p.paragraph_format.page_break_before = True
        BREAK['next'] = False
    p.paragraph_format.space_before = Pt(8)
    p.paragraph_format.space_after = Pt(6)
    p.paragraph_format.keep_with_next = True
    run(p, text, bold=True, size=17, color=color)


def h2(text, color=None):
    p = d.add_paragraph()
    p.paragraph_format.space_before = Pt(8)
    p.paragraph_format.space_after = Pt(3)
    p.paragraph_format.keep_with_next = True
    run(p, text, bold=True, size=12.5, color=color)


def bullets(items, numbered=False, indent=0.3):
    for i, t in enumerate(items, 1):
        p = d.add_paragraph()
        p.paragraph_format.left_indent = Inches(indent)
        p.paragraph_format.first_line_indent = Inches(-0.2)
        p.paragraph_format.space_after = Pt(2)
        rich(p, (f'{i}. ' if numbered else '•  ') + t)


def shade(cell, hex_):
    tcPr = cell._tc.get_or_add_tcPr()
    sh = OxmlElement('w:shd'); sh.set(qn('w:val'), 'clear'); sh.set(qn('w:color'), 'auto'); sh.set(qn('w:fill'), hex_)
    tcPr.append(sh)


def fixed(t, widths):
    t.autofit = False
    lay = OxmlElement('w:tblLayout'); lay.set(qn('w:type'), 'fixed'); t._tbl.tblPr.append(lay)
    for j, gc in enumerate(t._tbl.tblGrid.findall(qn('w:gridCol'))):
        gc.set(qn('w:w'), str(int(widths[j] * 1440)))
    for j, col in enumerate(t.columns):
        col.width = Inches(widths[j])
    for r in t.rows:
        for j, c in enumerate(r.cells):
            c.width = Inches(widths[j])


def no_split(t):
    for r in t.rows:
        trPr = r._tr.get_or_add_trPr()
        cs = OxmlElement('w:cantSplit'); cs.set(qn('w:val'), 'true'); trPr.append(cs)


def table(rows, widths, size=9.5, head='E8EFEA', row_fill=None):
    """row_fill: optional function(row_index, row) -> hex colour or None."""
    t = d.add_table(rows=len(rows), cols=len(rows[0]))
    t.style = 'Table Grid'
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    fixed(t, widths)
    for i, r in enumerate(rows):
        fill = row_fill(i, r) if (row_fill and i) else None
        for j, c in enumerate(r):
            cell = t.cell(i, j)
            p = cell.paragraphs[0]
            p.paragraph_format.space_after = Pt(1)
            if i == 0:
                run(p, c, bold=True, size=size)
                shade(cell, head)
            else:
                rich(p, c, size)
                if fill:
                    shade(cell, fill)
    no_split(t)
    trPr = t.rows[0]._tr.get_or_add_trPr()
    hdr = OxmlElement('w:tblHeader'); hdr.set(qn('w:val'), 'true'); trPr.append(hdr)
    d.add_paragraph().paragraph_format.space_after = Pt(2)


def box(title, lines, fill='F4F1EA', title_color=GREEN):
    t = d.add_table(rows=1, cols=1)
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    fixed(t, [6.55])
    c = t.cell(0, 0)
    shade(c, fill)
    p = c.paragraphs[0]
    run(p, title, bold=True, size=9.5, color=title_color)
    for ln in lines:
        q = c.add_paragraph()
        q.paragraph_format.space_after = Pt(2)
        rich(q, ln, 10)
    no_split(t)
    d.add_paragraph().paragraph_format.space_after = Pt(1)


def image(name, width=5.4, folder=IMG):
    p = d.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.keep_with_next = False
    p.add_run().add_picture(str(folder / name), width=Inches(width))


def code(lines):
    t = d.add_table(rows=1, cols=1)
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    fixed(t, [6.55])
    c = t.cell(0, 0); shade(c, 'F2F2F2')
    for k, ln in enumerate(lines):
        q = c.paragraphs[0] if k == 0 else c.add_paragraph()
        q.paragraph_format.space_after = Pt(0)
        run(q, ln, mono=True, size=9.5)
    no_split(t)
    d.add_paragraph().paragraph_format.space_after = Pt(1)


def speaker_fill(col):
    def f(i, r):
        for name, (fg, bg, short) in SPK.items():
            if short in r[col]:
                return bg
        return None
    return f


def segment(speaker, num, title, minutes, window, clicks, say, point=None, ask=None, img=None):
    fg, bg, _ = SPK[speaker]
    h2(f'{num}  {title}   ·   {minutes}', rgb(fg))
    if window:
        para(f'**Screen:** {window}', size=9.5, after=2)
    if clicks:
        box('DO', clicks, 'EEF3F0', rgb(fg))
    box('SAY', [f'“{s}”' for s in say], bg, rgb(fg))
    if point:
        box('POINT AT', point, 'F2F2F2', rgb(fg))
    if ask:
        box('IF ASKED', ask, 'FBF0EE', rgb(fg))
    if img:
        image(img, 5.0)


def role_card(name, role, total, owns_speak, owns_screens, owns_questions, setup_job, backup, start, end, handover):
    fg, bg, short = SPK[name]
    t = d.add_table(rows=1, cols=1)
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    fixed(t, [6.55])
    c = t.cell(0, 0); shade(c, bg)
    p = c.paragraphs[0]
    run(p, name, bold=True, size=18, color=rgb(fg))
    run(p, f'   ·   {role}   ·   {total}', size=11, color=GREY)
    rows = [
        ('You speak about', owns_speak),
        ('You control', owns_screens),
        ('You answer questions on', owns_questions),
        ('Your set-up job', setup_job),
        ('You cover for', backup),
        ('You start on', start),
        ('You end on', end),
        ('Your hand-over line', handover),
    ]
    for k, v in rows:
        q = c.add_paragraph(); q.paragraph_format.space_after = Pt(1)
        run(q, k + ':  ', bold=True, size=10, color=rgb(fg)); rich(q, v, 10)
    no_split(t)
    d.add_paragraph().paragraph_format.space_after = Pt(2)


# ============================================================================ COVER
p = d.add_paragraph(); p.paragraph_format.space_before = Pt(40)
run(p, 'ERMA-GRC', bold=True, size=34, color=GREEN)
p = d.add_paragraph(); run(p, 'Team presentation and demonstration guide', size=18)
p = d.add_paragraph(); run(p, 'Project Lab Examination  ·  BCG786 Project Phase II', size=12, color=GREY)
d.add_paragraph()
table([
    ['Member', 'USN', 'Part', 'Time'],
    ['**Srivatsan B** (team leader)', '1AT23CG104', 'Opening, problem, objectives, method, architecture · results, limitations and closing', '8½ min'],
    ['**Raja Vishnu**', '1AT23CG080', 'Demo 1: the risk lifecycle (dashboard → add, rate and submit a risk)', '4 min'],
    ['**Rithvik R**', '1AT23CG084', 'Security design + Demo 2: approvals and security (maker-checker, blocked self-approval, users, audit trail)', '5 min'],
    ['**Niranthar M Javagal**', '1AT23CG071', 'Demo 3: analytics and reliability (heatmaps, KRIs, modules, reports, database outage)', '4 min'],
], [1.75, 0.95, 3.15, 0.7], row_fill=speaker_fill(0))
para('Total: **22 minutes** of presentation, then questions. Every click in this guide was tested on the running application.', italic=True)

h2('What is in this guide')
table([
    ['Part', 'Contents', 'Read by'],
    ['1', 'The plan on one page: the run sheet and the seven team rules', 'Everyone (learn it)'],
    ['2', 'Role cards: what each person owns, so nobody overlaps', 'Everyone'],
    ['3', 'Preparation: days before, night before, exam morning, with an owner for every task', 'Everyone'],
    ['4', 'Set-up after the write-up (5 minutes)', 'Everyone'],
    ['5–8', 'The script: one part per speaker, with what to do, say and point at', 'Each speaker: own part by heart, others once'],
    ['9', 'Questions: everyone answers; who takes which topic; how to add to a teammate’s answer without clashing', 'Everyone'],
    ['10', 'The code map for “show me the code” questions', 'Srivatsan, Rithvik'],
    ['11', 'If something goes wrong: the fix and who does it', 'Everyone'],
    ['12', 'Short versions (10 minutes) and what to do if someone is absent', 'Everyone'],
    ['13', 'Personal checklists, key numbers and terms', 'Each person'],
], [0.55, 4.4, 1.6])

# ============================================================================ PART 1 PLAN
page_break()
h1('Part 1. The plan on one page')
para('Print this page and keep it next to the laptop. It answers the three questions that cause confusion in a group demo: **who is speaking, who has the mouse, and which window is on screen.**')
table([
    ['Time', 'Segment', 'Speaker = mouse', 'Window on screen'],
    ['0:00', 'S1 Greeting and team', 'Srivatsan', 'Chrome · Admin · Dashboard'],
    ['0:30', 'S2 What GRC is', 'Srivatsan', 'Chrome · Admin · Dashboard'],
    ['1:30', 'S3 The problem we found', 'Srivatsan', 'Chrome · Admin · Dashboard'],
    ['3:00', 'S4 Objectives and method', 'Srivatsan', 'Answer sheet / board'],
    ['4:30', 'S5 Architecture', 'Srivatsan', 'Diagram on sheet or board'],
    ['6:30', 'R1 Dashboard', 'Raja', 'Chrome · Admin · Dashboard'],
    ['7:30', 'R2 Lifecycle and register', 'Raja', 'Incognito · Assessor · Risk register'],
    ['8:15', 'R3 Add and rate a risk', 'Raja', 'Incognito · Assessor'],
    ['9:45', 'R4 Detail panel and submit', 'Raja', 'Incognito · Assessor'],
    ['10:45', 'K0 Security design', 'Rithvik', 'Diagram (Edge stays open behind)'],
    ['11:45', 'K1 Approve (maker-checker)', 'Rithvik', 'Edge · Risk Manager'],
    ['12:45', 'K2 Self-approval blocked', 'Rithvik', 'Edge · Risk Manager'],
    ['13:45', 'K3 Users and roles', 'Rithvik', 'Chrome · Admin · Users'],
    ['14:30', 'K4 Audit trail', 'Rithvik', 'Chrome · Admin · Audit trail'],
    ['15:45', 'N1 Heatmaps', 'Niranthar', 'Chrome · Admin · Heatmaps'],
    ['16:30', 'N2 Key risk indicators', 'Niranthar', 'Chrome · Admin · KRIs'],
    ['17:15', 'N3 Controls and modules', 'Niranthar', 'Chrome · Admin'],
    ['18:00', 'N4 Reports and settings', 'Niranthar', 'Chrome · Admin'],
    ['18:30', 'N5 Database offline (Wi-Fi off)', 'Niranthar', 'Chrome · Admin · Risk register'],
    ['19:30', 'N6 How we tested', 'Niranthar', 'Chrome · Admin'],
    ['20:00', 'S7–S9 Results, limits, future, close', 'Srivatsan', 'Chrome · Admin · Dashboard'],
    ['22:00', 'Questions', 'Whoever is asked (topic owner, Part 9)', 'Whatever is asked'],
], [0.6, 2.5, 1.35, 2.1], size=9, row_fill=speaker_fill(2))

h2('The seven team rules (this is what keeps it smooth)')
bullets([
    '**One voice, one mouse.** Only the person speaking touches the laptop. Everyone else keeps their hands off the keyboard and mouse.',
    '**Where to stand.** The speaker stands at the laptop. The **next** speaker stands just to the right, ready. The other two stand behind, facing the examiner.',
    '**Hand over with a sentence, not silence.** Each speaker ends with their hand-over line (it names the next person and topic), steps aside, and the next person steps in and starts at once.',
    '**Leave the screen ready.** Each speaker ends on the exact window the next speaker needs (Part 1 table, last column). Nobody has to search for a window.',
    '**Nobody corrects a teammate in front of the examiner.** A small slip: let it go. A wrong fact: the **owner of that topic** (Part 9.2) adds one calm sentence when the speaker has finished: “May I add one point? …”.',
    '**Everyone answers questions.** Whoever the examiner asks, answers. An open question is taken by the owner of that topic, who speaks up on their own. Nobody answers for someone else, and only one person speaks at a time (Part 9).',
    '**One set of facts.** Everyone quotes the same numbers and words (Part 13): ERMA-GRC, “the old system”, “tamper-evident” (never “tamper-proof” or “hack-proof”), 4 of 18 vs 18 of 18.',
], numbered=True)

# ============================================================================ PART 2 ROLE CARDS
page_break()
h1('Part 2. Role cards (who owns what)')
para('Each card lists everything that person owns. If something is not on your card, it belongs to someone else, so there are no overlaps and no conflicts.', italic=True)
role_card('Srivatsan B', 'Team leader', '8½ minutes',
          'Greeting, what GRC is, the problem, objectives and method, architecture, results, limitations, future enhancements, closing.',
          'The laptop during S1–S5 and S7–S9. Starts and stops the application. Keeps time.',
          'The problem and the audit, objectives, method and phases, architecture, Oracle and technology choices, results, limitations, future work.',
          'Start the API and the web app; check `/ready`.',
          'Rithvik (if Rithvik is absent, Srivatsan does Part 7).',
          'Chrome · Administrator · Dashboard.',
          'Chrome · Administrator · Dashboard (after S5), and again after S9.',
          '“Now Raja will show how a risk moves through the system.” At the very end: “Thank you. We are happy to answer your questions.”')
role_card('Raja Vishnu', 'Risk lifecycle', '4 minutes',
          'Dashboard, the RCSA lifecycle, the risk register, adding and rating a risk, the risk detail panel, submitting for approval.',
          'The laptop during R1–R4. The **Chrome Incognito** window (Assessor).',
          'GRC and RCSA ideas, risk scoring and bands, inherent and residual risk, SLE, the risk register, “Not rated”, the web app (Next.js / React) and how the dashboard gets its numbers.',
          'Open the three browser windows and sign in; zoom to 90%.',
          'Niranthar.',
          'Chrome · Administrator · Dashboard.',
          '**Edge** window (Risk Manager) brought to the front, on the Risk register.',
          '“I’ve submitted it, and as an Assessor I can’t approve it. Rithvik will show how approval works.”')
role_card('Rithvik R', 'Security and approvals', '5 minutes',
          'The security design (passwords, sessions, roles, audit chain), maker-checker approval, the blocked self-approval, users and roles, the tamper-evident audit trail.',
          'The laptop during K1–K4. The **Edge** window (Risk Manager), then Chrome (Admin).',
          'Security design, maker-checker, roles, sign-in and passwords, sessions, CSRF, the audit hash chain, simultaneous approvals, “show me the code” for these.',
          'Open the code tabs in VS Code; close the `api\\.env` tab; minimise the terminals.',
          'Srivatsan.',
          'Edge · Risk Manager · Risk register.',
          'Chrome · Administrator · Heatmaps (opened for Niranthar).',
          '“Now Niranthar will show the analytics, and what the system does when something fails.”')
role_card('Niranthar M Javagal', 'Analytics and reliability', '4 minutes',
          'Heatmaps, key risk indicators, controls and other modules, reports and settings, the database-offline demo, testing.',
          'The laptop during N1–N6. Chrome (Admin). The laptop **Wi-Fi switch**.',
          'KRIs, heatmaps, risk appetite, reports, the other modules, error handling, the Oracle connection, testing and CI, deployment, protection against common web attacks.',
          'Check the internet and that the Oracle database is Available; keep the hotspot ready.',
          'Raja.',
          'Chrome · Administrator · Heatmaps.',
          'Chrome · Administrator · Dashboard (Wi-Fi back on, data reloaded).',
          '“That’s how we tested it. Back to Srivatsan for the results.”')

# ============================================================================ PART 3 PREP
page_break()
h1('Part 3. Preparation')
h2('3.1 The days before (owner in brackets)')
table([
    ['Task', 'Owner', '☐'],
    ['**5 project reports** signed by the guide, for the external examiner', 'Srivatsan', '☐'],
    ['**1 group copy** of the report to the lab instructor', 'Raja', '☐'],
    ['**Google Drive** (compulsory): report PDF + code ZIP into your batch-number folder. Code: GitHub → branch `feature/production-grade-refactor` → **Code → Download ZIP** (it contains no secrets). **Never** upload `api\\.env` or `api\\data`.', 'Srivatsan', '☐'],
    ['Demo laptop ready: latest code, `npm install` and `npm --prefix api install` done; `api\\.env` points at Oracle (`…/ords/peri_erm`); `npm --prefix api run check:db` shows three ✓', 'Srivatsan', '☐'],
    ['Laptop: **Power → sleep: Never** (plugged in), **pause Windows Update** for a week', 'Srivatsan', '☐'],
    ['Three demo accounts created (table below); logins written on a slip of paper', 'Rithvik', '☐'],
    ['`db/install/11_align_appetite_categories.sql` run once in Database Actions (as PERI_ERM)', 'Niranthar', '☐'],
    ['**Backup video**: a 5-minute screen recording of the whole demo (Win + Alt + R), on the laptop and a pen drive', 'Niranthar', '☐'],
    ['Phone hotspot with mobile data ready', 'Niranthar', '☐'],
    ['Uniform, ID card, hall ticket', 'Each person', '☐'],
], [4.6, 1.2, 0.75], size=9.5)
table([
    ['Account', 'Email (example)', 'Role', 'Window'],
    ['Srivatsan B', 'srivatsan359@gmail.com', 'Administrator', 'Chrome (normal)'],
    ['Arun Assessor', 'assessor@demo.local', 'Assessor', 'Chrome Incognito'],
    ['Riya Manager', 'manager@demo.local', 'Risk Manager', 'Microsoft Edge'],
], [1.4, 1.95, 1.3, 1.9])
para('Create them as the Administrator: **Administration → Users → Add user**. Passwords: 12+ characters with letters and numbers, for example `DemoPassword2026`.')

h2('3.2 Rehearsals (do all four)')
table([
    ['Rehearsal', 'What', 'Success when'],
    ['1. Read-through', 'Sit together. Each person reads their part aloud while Srivatsan clicks.', 'Everyone knows the order'],
    ['2. Full run', 'Stand as in Part 1. Each person drives their own part. Srivatsan keeps time.', 'About 22 minutes, smooth hand-overs'],
    ['3. Questions', 'Full run, then Srivatsan asks 10 questions from Part 9; he passes them by name.', 'Only one person answers each'],
    ['4. Night before', 'Full run on the exam laptop, then delete the practice risks.', 'No surprises'],
], [1.4, 3.55, 1.6])
box('AFTER EVERY REHEARSAL (Raja)', ['Delete the practice risks (“Ransomware…”, “Test risk…”) so the examiner sees clean data: **Risk register → open the risk → ⋯ → Delete** (as Administrator).'], 'FBF1E2', rgb('7A4A00'))

h2('3.3 The night before')
bullets([
    '**Niranthar:** OCI console → Autonomous Database → if **Stopped**, click **Start** and wait for **Available** (2–5 min). A free database stops by itself after about a week without use.',
    '**Srivatsan:** `npm --prefix api run check:db` → three ✓. Rehearsal 4. Laptop charged to 100%.',
    '**Everyone:** bag ready: uniform, ID, hall ticket, charger, pen drive, signed reports, group copy, logins slip, pen and ruler.',
])
h2('3.4 Exam morning (report 30 minutes early)')
bullets([
    '**Niranthar:** connect the laptop to the internet (college Wi-Fi or hotspot); confirm the database is **Available**.',
    '**Srivatsan:** `npm --prefix api run check:db` → three ✓. If not, see Part 11.',
    'Do **not** start the app yet. Write the exam first.',
])
box('THE WRITTEN PART (everyone)', ['Write the six topics from `docs/exam/ERMA-GRC_Exam_Writeup.pdf`: **Abstract, Objectives, Methodology, System Architecture** (draw the diagram with a ruler), **Conclusion, Future Enhancements.** Include the key numbers: 7 failures, 7 rules, 23 scenarios, old system 4 of 18, ERMA-GRC 18 of 18, 216 tables, 5 roles.'])

# ============================================================================ PART 4 SETUP
h1('Part 4. Set-up after the write-up (5 minutes)')
para('Everyone works at the same time, each on their own job. Srivatsan says “ready” only when all four jobs are done.', italic=True)
table([
    ['Order', 'Who', 'Job', 'Done when'],
    ['1', 'Niranthar', 'Internet on; OCI database **Available**; hotspot ready on the table', 'Database Available'],
    ['2', 'Srivatsan', 'Start terminal 1 (API) and terminal 2 (web app), see 4.1; open `localhost:5000/ready`', '`"database":"ok"`'],
    ['3', 'Raja', 'Open the three browser windows, sign in, zoom 90% (see 4.2); Chrome Admin on the **Dashboard**, in front', 'Three users signed in'],
    ['4', 'Rithvik', 'VS Code: open the code tabs (Part 10); **close the `api\\.env` tab**; minimise the terminals', 'Code tabs ready'],
], [0.55, 1.0, 3.6, 1.4], row_fill=speaker_fill(1))
h2('4.1 Start the application (Srivatsan)')
code(['Terminal 1 (API):      npm --prefix api run dev',
      '                       wait for  "ERMA-GRC API listening"  "port":5000',
      '',
      'Terminal 2 (web app):  npm run dev',
      '                       wait for  "Ready"  and  http://localhost:3000'])
bullets([
    '**Do not** start `dev:fake-db`: you are using the real Oracle database.',
    '**http://localhost:5000/ready** must show `{"status":"ready","database":"ok"}`.',
    'Minimise the terminals. The examiner should only see the browser.',
])
h2('4.2 The three browser windows (Raja)')
table([
    ['Window', 'Signed in as', 'Used by'],
    ['**Chrome** (normal)', 'Administrator', 'Srivatsan, Raja (R1), Rithvik (K3–K4), Niranthar'],
    ['**Chrome Incognito** (Ctrl + Shift + N)', 'Assessor', 'Raja (R2–R4)'],
    ['**Microsoft Edge**', 'Risk Manager', 'Rithvik (K1–K2)'],
], [2.6, 1.4, 2.55])
para('Why three windows: one browser keeps one sign-in, so each role needs its own window. Switching windows (Alt + Tab) is faster and safer than signing out and in.')

# ============================================================================ PART 5 SRIVATSAN OPENING
page_break()
h1('Part 5. Srivatsan: opening (6½ minutes)', rgb('1F4E79'))
para('Goal: in six and a half minutes the examiner understands **what GRC is, what was wrong with the old system, what you set out to do, how you did it, and how ERMA-GRC is built.** Speak slowly; look at the examiner, not the screen.', italic=True)
segment('Srivatsan B', 'S1', 'Greeting and team', '30 s', 'Chrome · Admin · Dashboard', None, [
    'Good morning, sir/madam. We are batch [number]. I am Srivatsan, the team leader, with Raja Vishnu, Rithvik and Niranthar.',
    'Our project is **ERMA-GRC**, a secure, full-lifecycle enterprise risk management system built on the governance, risk and compliance model.',
    'I will explain the problem and the design. Then Raja will show the risk lifecycle, Rithvik our security design and approvals, and Niranthar analytics and reliability. I will close with the results.',
])
segment('Srivatsan B', 'S2', 'What GRC is, and why it matters', '1 min', 'Chrome · Admin · Dashboard', None, [
    'Every organisation has risks: cyber attacks, fraud, supplier failure, new regulations. **Enterprise risk management** means identifying these risks, rating them, controlling them and monitoring them.',
    '**GRC software** keeps the records: the risk register, the ratings, the approvals and the audit trail. Boards, auditors and regulators trust what it shows.',
    'So the software itself must be trustworthy. If it shows a wrong rating or loses an approval, management takes wrong decisions.',
])
segment('Srivatsan B', 'S3', 'The problem we found', '1.5 min', 'Chrome · Admin · Dashboard', None, [
    'We started by auditing an existing GRC application, its code and its behaviour while running. It looked finished, but it had serious design failures.',
    'It **invented ratings** for risks nobody had rated. Every save **reset approvals back to draft**. The server **trusted anyone who claimed to be an administrator**. The audit trail was kept **in the browser**, where anyone could edit it. And when the database was down it still said **“saved successfully”**, and the data was lost.',
    'No hacker was needed. Ordinary design decisions turned the system into a source of risk instead of a control.',
])
segment('Srivatsan B', 'S4', 'Objectives and method', '1.5 min', 'Point at your answer sheet', None, [
    'Our objectives: find these design failures, define a design rule for each one, build a new secure system on those rules, and test the old and the new system on the same data.',
    'We followed the **design science** method: **audit, rules, build, deploy, test**. The audit gave us **seven failure modes**; for each we defined a **design principle**.',
    'We built ERMA-GRC in five phases: locking down secrets, a new authenticated API, real data on every screen, a complete interface redesign, and production engineering with Docker, automated tests and a CI pipeline.',
])
box('LEARN THIS TABLE (for S4 and for questions)', [
    'Fake ratings → show only recorded data (“Not rated”)',
    'Approvals overwritten → decisions change only through approval',
    'Security only in the browser → every check on the server',
    'Editable audit trail → tamper-evident, hash-chained audit trail',
    '“Saved” when the save failed → errors shown honestly',
    'Data scattered in the browser → one database for everything',
    'Delete buttons on fake rows → no placeholder rows',
    'Status typed in by the client → status calculated by rules',
], 'E8EEF6', rgb('1F4E79'))
segment('Srivatsan B', 'S5', 'System architecture', '2 min', 'Your drawn diagram (or the figure below)', None, [
    'ERMA-GRC has **three tiers**.',
    'The **presentation tier** is a Next.js and React web app. It only shows data; it decides nothing about security.',
    'The **application tier** is a Node.js and Express API, the brain. It signs users in, checks the role on every request, validates every input, runs the approval workflow and writes every action to the audit trail.',
    'The **data tier** is **Oracle Autonomous Database** in the cloud, reached through Oracle REST Data Services with OAuth2. The app never holds the database password, only a client key.',
    'Everything you will see today is live data from our Oracle database.',
])
image('architecture.png', 5.4, HERE)
box('HAND-OVER → RAJA', ['Say: “**Now Raja will show how a risk moves through the system.**”', 'Leave Chrome (Admin) on the Dashboard. Step to the side; Raja steps in.'], 'E8EEF6', rgb('1F4E79'))

# ============================================================================ PART 6 RAJA
page_break()
h1('Part 6. Raja: the risk lifecycle (4 minutes)', rgb('7A4A00'))
para('Goal: show how a risk is recorded, rated and submitted, through the eyes of an **Assessor**. Speak while you click; never click in silence.', italic=True)
segment('Raja Vishnu', 'R1', 'The dashboard', '1 min', 'Chrome · Admin · Dashboard', [
    'Point to the four figures at the top: Active risks, High & critical, Control coverage, Approvals waiting.',
    'Point to the risk matrix and the **Needs attention** panel.',
], [
    'This is the executive dashboard: active risks, high and critical risks, control coverage and approvals waiting.',
    'Every number is calculated from the Oracle database through the API; nothing is hard-coded.',
    'Where a risk has no rating, the system says **“Not rated”**. The old system invented a number here. No rating is better than a false rating.',
], img='dashboard.png')
segment('Raja Vishnu', 'R2', 'The lifecycle and the register', '45 s', 'Switch to Chrome Incognito · Assessor', [
    'Alt + Tab to the **Incognito** window. Click **RCSA lifecycle → Risk register**.',
    'Point to the step bar: 1 Assessment cycles → 2 Risk register → 3 Inherent assessment → 4 Controls & mitigation → 5 Monitoring.',
    'Point to the tabs: All risks, Needs rating, Awaiting approval, Draft, Approved; and the search and filters.',
], [
    'RCSA means risk and control self-assessment. A risk moves through five steps: the assessment cycle, the register, the inherent rating, the controls, and monitoring.',
    'I am signed in as an **Assessor**, the person who records and rates risks.',
])
segment('Raja Vishnu', 'R3', 'Add and rate a new risk', '1.5 min', 'Chrome Incognito · Assessor', [
    'Click **Add risk**.',
    'Risk statement: `Ransomware attack encrypts the ERP database and halts order processing`',
    'Category `Technology` · Business process `Order to cash` · Risk owner `CIO`',
    'Likelihood **4 – Likely** · Impact **5 – Severe** · Single loss expectancy `250000`',
    'Click **Add risk** → **“Risk added to the register”**.',
], [
    'The score is likelihood times impact: four times five is **twenty**, which is **Critical**. The bands are Low below seven, Moderate seven to eleven, High twelve to fifteen, and Critical sixteen and above.',
    'Single loss expectancy is the money lost if the risk happens once, two hundred and fifty thousand here. A person enters it; the system never invents it.',
    'The record is now saved in Oracle, and the server has recorded that I created it.',
])
segment('Raja Vishnu', 'R4', 'The detail panel and submission', '1 min', 'Chrome Incognito · Assessor', [
    'Click the new risk; the detail panel opens on the right.',
    'Point to **Inherent → residual** (the 5 × 5 grid with the risk at 20), **Controls**, **Action plans**, **Approval**.',
    'Click **Submit for approval** → **“Submitted for approval”**.',
], [
    'Here is the full picture of one risk: its position on the matrix, the controls that reduce it, the action plans and its approval status.',
    'Residual risk, the risk after controls, says “Not rated” until someone rates it. Nothing is calculated behind the user’s back.',
], img='risk-detail.png')
box('HAND-OVER → RITHVIK', ['Say: “**I’ve submitted it, and as an Assessor I can’t approve it. Rithvik will explain our security design and show how approval works.**”',
                            'Alt + Tab to the **Edge** window (Risk Manager) and open **Risk register**. Step aside; Rithvik steps in.'], 'FBF1E2', rgb('7A4A00'))

# ============================================================================ PART 7 RITHVIK
page_break()
h1('Part 7. Rithvik: security and approvals (5 minutes)', rgb('5B2C6F'))
para('Goal: prove that **nobody can approve their own work**, that **roles are enforced by the server**, and that **the history cannot be changed without detection.**', italic=True)
segment('Rithvik R', 'K0', 'Security design', '1 min', 'Point at the application tier on the drawn diagram (Edge stays open behind)', None, [
    'Before I show approvals, here is how ERMA-GRC protects every action.',
    'Passwords are stored only as **scrypt hashes**, never as plain text. Five wrong attempts lock the account for fifteen minutes.',
    'After sign-in, a signed session token sits in an **httpOnly cookie** that browser scripts cannot read, and every change needs an extra CSRF header.',
    'There are **five roles**, Administrator, Risk Manager, Assessor, Auditor and Viewer, and the **server** checks the role on every request, not just by hiding buttons.',
    'And every action goes into an audit trail that is a **hash chain**, which I will show you in a moment.',
])
segment('Rithvik R', 'K1', 'Maker-checker approval', '1 min', 'Edge · Risk Manager · Risk register', [
    'Optional: show **Controls & policy → Approvals** (the approvals inbox), then back to **Risk register**.',
    'Click Raja’s ransomware risk → **Approve** → **Approve** again in the confirmation box → **“Risk approved”**.',
], [
    'I am signed in as a **Risk Manager**. The risk Raja submitted is waiting for a decision.',
    'I approve it. One person made the record; a different person checked it. This is **maker-checker**, a basic control in banking and audit.',
    'If someone without approval rights later edits an approved risk, it automatically goes back to review. Approved content never changes silently.',
])
segment('Rithvik R', 'K2', 'Self-approval is blocked', '1 min', 'Edge · Risk Manager', [
    '**Add risk** → statement `Test risk created by the Risk Manager` → **Add risk**.',
    'Open it → **Submit for approval** → **Approve** → confirm.',
    'The error appears: **“You cannot approve or reject a record you created — another approver must decide.”** Read it aloud.',
], [
    'Now I create my own risk and try to approve it. I have approval rights, but not over my own work.',
    'This check runs on the **server**. It finds who created the record from the audit trail, not from anything the browser sends, so it cannot be bypassed by editing the page.',
    'In the old system, anyone could send a header saying “I am the administrator” and approve anything.',
])
segment('Rithvik R', 'K3', 'Users and roles', '45 s', 'Switch to Chrome · Admin', [
    'Alt + Tab to **Chrome** (Administrator) → **Administration → Users**. Point to the three accounts and their roles.',
], [
    'Every person has their own account; there are no shared logins, so every action is accountable.',
    'Five roles: the Administrator manages users and settings, the Risk Manager approves, the Assessor records and rates risks, the Auditor reads everything including the audit trail, and the Viewer can only read.',
])
segment('Rithvik R', 'K4', 'The tamper-evident audit trail', '1.25 min', 'Chrome · Admin · Audit trail', [
    'Click **Administration → Audit trail**.',
    'Point to the green badge **“Integrity verified · N entries”**; click its refresh icon to verify again.',
    'Point to today’s entries: Raja’s **Create**, your **Approve**, each **Sign in**.',
], [
    'The server records every sign-in and every change, with the identity from the signed-in session. Nobody can record an action under someone else’s name.',
    'Each entry carries a keyed hash, **HMAC-SHA-256**, of the entry before it, so the entries form a chain. If anyone edits or deletes an old entry, the chain breaks and this badge turns red.',
], img='audit-trail.png')
box('HAND-OVER → NIRANTHAR', ['Click **Analytics → Heatmaps** (so the screen is ready).',
                              'Say: “**Now Niranthar will show the analytics, and what the system does when something fails.**” Step aside; Niranthar steps in.'], 'F1E9F5', rgb('5B2C6F'))

# ============================================================================ PART 8 NIRANTHAR + CLOSE
page_break()
h1('Part 8. Niranthar: analytics and reliability (4 minutes)', rgb('0E5A3E'))
para('Goal: show that the analytics come from real data, that every module shares one database, and that **errors are shown honestly**.', italic=True)
segment('Niranthar M Javagal', 'N1', 'Heatmaps', '45 s', 'Chrome · Admin · Heatmaps', [
    'Click **Inherent**, then **Residual**, then **Movement**.',
], [
    'The heatmap places each rated risk by likelihood and impact. **Inherent** is before controls, **Residual** after controls, and **Movement** shows how far controls moved each risk.',
    'Unrated risks are left out and counted separately; they are never placed at a guessed position.',
])
segment('Niranthar M Javagal', 'N2', 'Key risk indicators', '45 s', 'Chrome · Admin', [
    'Click **Analytics → Key risk indicators**. Point to the Breach and Warning counts; open one indicator.',
], [
    'A key risk indicator is a measured number that warns when a risk is growing, for example unplanned IT outage hours per month.',
    'Each has an amber and a red threshold. The status, within appetite, warning or breach, comes from the reading and the thresholds.',
])
segment('Niranthar M Javagal', 'N3', 'Controls and the other modules', '45 s', 'Chrome · Admin', [
    'Quickly open **Control library**, **Risk appetite**, **Policies**, then **Vendors**, **Incidents**, **Business continuity**, **Scenarios** (2–3 seconds each).',
], [
    'Controls are defined once in the library, with their effectiveness, and applied to many risks. Risk appetite compares real exposure with the limits set by the board.',
    'Vendors, incidents, continuity plans and scenarios are all in the same Oracle database. In the old system several of these lived only in each user’s browser, so every user saw different data.',
])
segment('Niranthar M Javagal', 'N4', 'Reports and settings', '30 s', 'Chrome · Admin', [
    '**Analytics → Reports** → **Risk register** → point to **Print** and **Export CSV**.',
    '**Administration → Settings** → point to **Risk bands**.',
], [
    'Reports print as an A4 board pack and export to CSV for auditors.',
    'In Settings the organisation sets its own risk bands and currency; every page uses the same values.',
])
segment('Niranthar M Javagal', 'N5', 'Honest errors: take the database offline', '1 min', 'Chrome · Admin · Risk register', [
    'Open **Risk register**. Turn the laptop **Wi-Fi off** (or switch off the hotspot).',
    'Press **F5**. The app shows **“Couldn’t load this data — The database is unreachable right now. Please retry.”**',
    'Turn **Wi-Fi back on**, wait 5 seconds, click **Try again** → the risks are back.',
], [
    'Now I disconnect the database. Watch what the application does.',
    'It tells the truth: the database is unreachable. The old system said “saved successfully” here, kept the data in memory, and lost it.',
    'I reconnect and click Try again. Everything is back; nothing was lost or faked.',
], img='database-outage.png')
segment('Niranthar M Javagal', 'N6', 'How we tested it', '30 s', 'Chrome · Admin', [
    'Click **Dashboard** (so the screen is ready for Srivatsan).',
], [
    'The project has **94 API tests, 21 unit tests and 49 end-to-end browser tests**. They run automatically on GitHub on every change, with lint, type checks and a security audit of the libraries.',
])
box('HAND-OVER → SRIVATSAN', ['Say: “**That’s how we tested it. Back to Srivatsan for the results.**” Step aside; Srivatsan steps in.'], 'E8F2EC', rgb('0E5A3E'))

h1('Srivatsan: results and closing (2 minutes)', rgb('1F4E79'))
segment('Srivatsan B', 'S7', 'Results', '45 s', 'Chrome · Admin · Dashboard', None, [
    'We tested the old system and ERMA-GRC on **23 scenarios** with exactly the same stored data.',
    'On the 18 problems from the audit, the old system prevented **4**; ERMA-GRC prevented **all 18**. On 4 further scenarios beyond the audit, ERMA-GRC prevented **3**.',
])
table([
    ['Scenario group', 'Old system', 'ERMA-GRC'],
    ['18 problems from the audit', '4 of 18', '**18 of 18**'],
    ['4 scenarios beyond the audit', '0 of 4', '**3 of 4**'],
    ['1 boundary scenario (expected to fail)', '0 of 1', '0 of 1'],
], [3.35, 1.6, 1.6])
segment('Srivatsan B', 'S8', 'Limitations (say them before you are asked)', '30 s', None, None, [
    'We also report where ERMA-GRC still falls short. A risk indicator’s status is calculated by rule in the interface, but a client calling the API directly can still send its own status. And a person holding the secret audit key could rewrite history offline.',
    'Both have clear fixes, which are our future enhancements.',
])
segment('Srivatsan B', 'S9', 'Future enhancements and close', '45 s', None, None, [
    'Next we would calculate every status on the server, store audit checkpoints outside the system, move user accounts into Oracle, add single sign-on and email alerts, and test with a real organisation.',
    'To conclude: poor design alone can make software show false information. ERMA-GRC prevents that with server-side security, maker-checker approvals, a tamper-evident audit trail and honest error messages.',
    'Thank you. We are happy to answer your questions.',
])

# ============================================================================ PART 9 QUESTIONS
page_break()
h1('Part 9. Questions: everyone answers')
para('Questions are part of the marks for **each** student. The examiner wants to hear all four of you, so questions are shared by topic, not routed through the leader. These rules keep it fair and smooth.', italic=True)
h2('9.1 Who answers: the five situations')
table([
    ['Situation', 'Who answers', 'How'],
    ['The examiner **names someone** or looks straight at them', '**That person**', 'Answers fully. Nobody else speaks unless the examiner asks the group or the person invites help.'],
    ['An **open question** to the whole team', 'The **topic owner** (9.2)', 'Speaks up within two seconds: “**I’ll take that, sir/madam.**” Nobody waits for the leader.'],
    ['The question **covers two topics**', 'Both owners, **one after the other**', 'The first owner answers their half and says: “**Rithvik can explain the security side.**” The second continues.'],
    ['The owner **doesn’t know**', 'The owner, honestly', '“**I’m not sure about that detail.**” Then a teammate may offer: “**May I add?**” If nobody knows: “**We haven’t explored that yet; it would be a good future enhancement.**”'],
    ['The examiner asks to **see** something', 'The topic owner **drives the laptop**', 'The owner takes the mouse, shows it, and hands it back. One person at the laptop at a time.'],
], [2.05, 1.45, 3.05], size=9)
h2('9.2 Topic owners and back-ups')
table([
    ['Topic of the question', 'Owner', 'Back-up'],
    ['The problem and the audit, objectives, method and phases, architecture, why Oracle, results, limitations, future work, “what is new”', 'Srivatsan', 'Rithvik'],
    ['GRC and RCSA ideas, risk score and bands, inherent / residual, SLE, the risk register, “Not rated”, the web app (Next.js / React), how the dashboard gets its data', 'Raja', 'Niranthar'],
    ['Security design, passwords, sessions and cookies, CSRF, roles, maker-checker, self-approval, the audit hash chain, simultaneous approvals', 'Rithvik', 'Srivatsan'],
    ['KRIs, heatmaps, risk appetite, reports, the other modules, error handling, the Oracle connection, testing and CI, deployment, web attacks', 'Niranthar', 'Raja'],
    ['A topic not listed', 'The person who **knows it best** volunteers; if two start at once, the one who has answered **fewer** questions goes first', '—'],
], [3.9, 1.3, 1.35], row_fill=speaker_fill(1), size=9)
h2('9.3 Adding to a teammate’s answer (without clashing)')
bullets([
    '**Wait until they have completely finished.** Never interrupt, finish their sentence, or whisper to them.',
    'Ask first: “**May I add one point?**” Then add **one or two sentences**, and stop.',
    '**Never contradict** in front of the examiner. If a teammate said something slightly wrong, add the right fact gently: “**To add to that, the bands are Low below 7 …**”. Discuss it afterwards.',
    'If the examiner says “**I asked him / her**”, smile, say “**Sorry, sir/madam**”, and stay quiet.',
])
h2('9.4 Keep it balanced')
bullets([
    'Aim for **everyone to answer at least two questions**. If one person has answered three in a row, the next open question goes to someone else who can answer it.',
    'Srivatsan does **not** answer for others. As leader, his job is only to thank the examiner at the end and, if a silence goes on for more than three seconds, to name the owner kindly: “**Raja worked on this part.**”',
    'Answer in **two or three sentences**: the direct answer first, then one supporting fact. Stop. Offer to show it: “**Shall I show you on screen?**”',
    'If the examiner points out a weakness: “**Thank you, that’s a fair point. We would fix it by …**” Never argue.',
])
h2('9.5 Six questions every member must be able to answer')
para('Any of these can be asked to any of you, so all four learn them.', italic=True)
for q, a in [
    ('What is ERMA-GRC, in one sentence?', 'A secure risk management web application where every rating, approval and audit entry shown on screen is real, recorded and checked by the server.'),
    ('What was wrong with the old system?', 'It invented ratings, overwrote approvals, trusted anyone claiming to be an admin, kept an editable audit trail in the browser, and said “saved” when saving failed.'),
    ('What are the three tiers?', 'A Next.js web app (shows data), a Node.js API (signs in, checks roles, validates, approves, writes the audit trail) and Oracle Autonomous Database (stores everything).'),
    ('What is the main result?', 'On the 18 problems from the audit, the old system prevented 4 and ERMA-GRC prevented all 18.'),
    ('What is maker-checker?', 'One person creates a record and a different person approves it. ERMA-GRC blocks self-approval on the server.'),
    ('Did you use any AI tools?', 'Whoever is asked answers truthfully: how the team used them, what you did yourselves, and how you checked the results.'),
]:
    p = d.add_paragraph(); p.paragraph_format.space_after = Pt(0); p.paragraph_format.keep_with_next = True
    run(p, 'Q. ' + q, bold=True)
    p = d.add_paragraph(); p.paragraph_format.left_indent = Inches(0.25); p.paragraph_format.space_after = Pt(5)
    rich(p, 'A. ' + a)

h2('9.6 Question bank by owner (7 each)')
qa = [
    ('Srivatsan', 'What problem does your project solve?', 'GRC software produces evidence that management trusts. We showed that poor design can make that evidence false, and built a system whose design prevents it.'),
    ('Srivatsan', 'Why three tiers?', 'Separation of concerns: the browser only displays, the server enforces every rule, and the database stores the data. Security only in the browser can be bypassed.'),
    ('Srivatsan', 'Why Oracle Autonomous Database?', 'A managed, patched, secure cloud database with strong integrity (foreign keys and check constraints). ORDS gives REST access with OAuth2, so the app never holds the database password.'),
    ('Srivatsan', 'What methodology did you follow?', 'Design science: audit the problem, define design rules, build, deploy, test, then report. The build itself ran in five phases.'),
    ('Srivatsan', 'How is this different from commercial GRC tools?', 'Tools like Archer or ServiceNow are expensive and closed. Ours is designed so the evidence it shows can be trusted, and we tested exactly that against the old system.'),
    ('Srivatsan', 'What are the limitations?', 'A KRI status sent straight to the API is still accepted, and an insider with the audit key could rewrite history. Both are planned fixes.'),
    ('Srivatsan', 'What would you do next?', 'Server-side status for every metric, audit checkpoints outside the system, user accounts in Oracle, single sign-on, email alerts, money-based risk analysis and a mobile-friendly version.'),
    ('Raja', 'What is RCSA?', 'Risk and control self-assessment: business units identify their risks, rate them, record the controls and monitor them, in a cycle.'),
    ('Raja', 'How is the risk score calculated?', 'Likelihood 1–5 times impact 1–5, giving 1–25. Low below 7, Moderate 7–11, High 12–15, Critical 16 and above; the bands can be changed in Settings.'),
    ('Raja', 'Inherent versus residual risk?', 'Inherent is before controls; residual is after controls. Residual is rated by a person, not calculated automatically.'),
    ('Raja', 'What is SLE?', 'Single loss expectancy: the money lost if the risk happens once. The assessor enters it; it is never invented.'),
    ('Raja', 'Why show “Not rated” instead of a default value?', 'A default number looks like a real assessment and misleads management. “Not rated” tells the truth: nobody has assessed it yet.'),
    ('Raja', 'Why Next.js and React for the web app?', 'Fast, component-based pages, and TypeScript from front to back, so type checking catches mistakes early. It is widely used and well supported.'),
    ('Raja', 'Where do the dashboard numbers come from?', 'Every figure is calculated from the Oracle database through the API when the page loads. Nothing on screen is hard-coded or kept only in the browser.'),
    ('Rithvik', 'What is maker-checker, and where is it enforced?', 'One person creates a record and a different person approves it. The server checks it: it finds the record’s creator in the audit trail and refuses self-approval.'),
    ('Rithvik', 'How does the server know who the user is?', 'From a signed session token in an httpOnly cookie, never from anything the browser claims, like a header or a name in the request.'),
    ('Rithvik', 'How are passwords protected?', 'Hashed with scrypt and a random salt; 12+ characters with letters and numbers; 5 wrong attempts lock the account for 15 minutes; a locked account shows the same message as a wrong password.'),
    ('Rithvik', 'What is CSRF and how do you stop it?', 'Cross-site request forgery: another website trying to send requests with the user’s cookie. The API refuses any change without the X-Requested-With header or from a website not on its allow-list.'),
    ('Rithvik', 'How does the hash chain detect tampering?', 'Each entry stores an HMAC-SHA-256 of the previous hash plus the entry. Verification recomputes the chain; any edit, insertion or deletion breaks it. The key is secret.'),
    ('Rithvik', 'Can someone defeat the audit trail?', 'A person holding the secret key could recompute it. That is our stated limitation; the fix is storing checkpoints outside the system.'),
    ('Rithvik', 'What if two approvers click Approve at the same moment?', 'Only one decision is saved; the other gets a conflict error. We tested this.'),
    ('Niranthar', 'What is a key risk indicator?', 'A measured number, such as outage hours per month, with an amber and a red threshold. Its status comes from the latest reading and the thresholds.'),
    ('Niranthar', 'What does the Movement heatmap show?', 'How far each risk moved from its inherent position to its residual position after controls, so you can see which controls actually work.'),
    ('Niranthar', 'What happens if the database goes down?', 'The app shows a clear error and never pretends a save worked, as we showed live by turning the Wi-Fi off.'),
    ('Niranthar', 'How does the API connect to Oracle?', 'Through Oracle REST Data Services, with an OAuth2 client ID and secret. The app never has the database password, and tables refuse requests without a token.'),
    ('Niranthar', 'How did you test the system?', '94 API tests, 21 unit tests and 49 end-to-end browser tests, run automatically on GitHub on every change, plus 23 scenarios comparing the old and the new system.'),
    ('Niranthar', 'Is it protected against common web attacks?', 'Server-side input validation, an allow-list of tables and columns, blocked path traversal, a CSRF header check, a CORS allow-list, rate limits and httpOnly cookies.'),
    ('Niranthar', 'How would you deploy it?', 'Two Docker images, web and API, behind HTTPS on a server, connected to the Oracle database, with health and readiness checks and structured logs.'),
]
cur = None
for owner, q, a in qa:
    if owner != cur:
        cur = owner
        fg = SPK[SHORT[owner]][0]
        p = d.add_paragraph(); p.paragraph_format.space_before = Pt(6); p.paragraph_format.keep_with_next = True
        run(p, owner, bold=True, size=11.5, color=rgb(fg))
    p = d.add_paragraph(); p.paragraph_format.space_after = Pt(0); p.paragraph_format.keep_with_next = True
    run(p, 'Q. ' + q, bold=True)
    p = d.add_paragraph(); p.paragraph_format.left_indent = Inches(0.25); p.paragraph_format.space_after = Pt(5)
    rich(p, 'A. ' + a)

# ============================================================================ PART 10 CODE
page_break()
h1('Part 10. “Show me the code”')
para('Rithvik opens these tabs during set-up. The topic owner drives VS Code and points at the line. **Never open `api\\.env`.**', italic=True)
table([
    ['Examiner asks about', 'Who', 'File', 'Point at'],
    ['Project structure', 'Srivatsan', 'VS Code Explorer (root)', '`app/` + `components/` web app · `api/` server · `db/` database scripts · `e2e/` tests'],
    ['Passwords', 'Rithvik', '`api/src/auth/passwords.ts`', '`hashPassword` (scrypt + random salt); `passwordProblem` (12+ chars, letters and numbers)'],
    ['Sessions', 'Rithvik', '`api/src/auth/session.ts`', 'JWT signed with `jose`, in an httpOnly cookie'],
    ['Roles', 'Rithvik', '`api/src/auth/permissions.ts`', 'The 5 roles and their permission sets'],
    ['CSRF / origin check', 'Rithvik', '`api/src/auth/middleware.ts` (≈ line 45)', 'Refuses requests without `X-Requested-With` or from other websites'],
    ['Self-approval block', 'Rithvik', '`api/src/tables/routes.ts` (≈ line 246)', 'Finds the creator in the audit log; throws “You cannot approve…”'],
    ['Audit hash chain', 'Rithvik', '`api/src/audit/log.ts` (lines 54, 187)', '`hashEntry` (HMAC-SHA-256) and `verify()`'],
    ['Risk score and bands', 'Raja', '`lib/risk.ts`', '`scoreOf` (L × I) and `bandOf` (7 / 12 / 16)'],
    ['Database errors', 'Niranthar', '`api/src/ords/client.ts` (line 216)', 'Returns “The database could not be reached”, never fake success'],
    ['Allowed tables and columns', 'Niranthar', '`api/src/tables/registry.ts`', '`TABLES`: only listed tables and typed columns are reachable'],
    ['Tests', 'Niranthar', '`api/test/`, `e2e/`, `.github/workflows/ci.yml`', 'The test suites and the CI pipeline'],
], [1.35, 0.85, 1.95, 2.4], size=8.5, row_fill=speaker_fill(1))

# ============================================================================ PART 11 PROBLEMS
h1('Part 11. If something goes wrong')
para('Stay calm and follow the table. The person in the “Who” column fixes it; everyone else keeps talking to the examiner.', italic=True)
table([
    ['Problem', 'Who', 'Fix'],
    ['`/ready` says `"database":"unavailable"`', 'Niranthar', '1. Check the internet.  2. OCI console: database **Stopped** → **Start** (2–5 min).  3. Srivatsan runs `npm --prefix api run check:db`.'],
    ['College Wi-Fi blocks the Oracle address', 'Niranthar', 'Switch the laptop to the phone hotspot; click **Try again**.'],
    ['No internet at all', 'Srivatsan', '**Plan B:** in `api\\.env` put the four demo lines (below), start `npm --prefix api run dev:fake-db` first, then the API and the web app. Sample data appears.'],
    ['“Email or password is incorrect”', 'Raja', 'Retype from the logins slip. After 5 wrong tries the account locks for 15 minutes: use another account.'],
    ['“Port already in use”', 'Srivatsan', 'Close the old terminals (or restart VS Code); start the two terminals again.'],
    ['A page shows an error', 'Speaker', 'Click **Try again**. If it repeats, Srivatsan checks terminal 1.'],
    ['Laptop or app fails completely', 'Srivatsan', '**Plan C:** play the backup video; then explain the architecture and code.'],
], [2.0, 0.9, 3.65], row_fill=speaker_fill(1))
para('**Plan B, the four demo lines for `api\\.env`:**')
code(['ORDS_BASE_URL=http://localhost:8181/ords/grc',
      'ORDS_TOKEN_URL=http://localhost:8181/ords/grc/oauth/token',
      'ORDS_CLIENT_ID=local',
      'ORDS_CLIENT_SECRET=local'])
para('Keep a copy of your real Oracle lines safely on the laptop (not on paper you hand in), so you can switch back.', italic=True)
box('CALM WORDS IF SOMETHING BREAKS (whoever is speaking)', [
    '“The cloud database connection dropped. While it reconnects, let me show you the same screen in our recording.”',
    '“Let me show you how this works in the code instead.”',
], 'FBF0EE')

# ============================================================================ PART 12 SHORT + ABSENT
h1('Part 12. Short versions and absences')
h2('12.1 If the examiner says “you have 10 minutes”')
para('Srivatsan says “Understood, we’ll show the essentials” and the team switches to this order (same hand-over lines):')
table([
    ['Speaker', 'Do only', 'Time'],
    ['Srivatsan', 'S1 (one line), S3 (the five failures), S5 (three tiers in three sentences)', '3 min'],
    ['Raja', 'R3 add and rate the risk, R4 submit', '2 min'],
    ['Rithvik', 'K1 approve, K2 self-approval blocked, K4 audit trail badge', '2.5 min'],
    ['Niranthar', 'N5 database offline', '1.5 min'],
    ['Srivatsan', 'S7 results table, one-line close', '1 min'],
], [1.2, 4.55, 0.8], row_fill=speaker_fill(0))
h2('12.2 If the examiner says “just show us the application”')
para('Skip S2–S5 (Srivatsan gives only S1 and one sentence on the architecture) and go straight to Raja; Rithvik skips K0. The architecture and security design are then explained during questions, by their owners.')
h2('12.3 If someone is absent')
table([
    ['Absent', 'Their part is done by', 'Note'],
    ['Srivatsan', 'Rithvik (opening and closing); his question topics go to Rithvik', 'Rithvik learns Part 5 and S7–S9'],
    ['Raja', 'Niranthar', 'Niranthar learns Part 6'],
    ['Rithvik', 'Srivatsan', 'Srivatsan learns Part 7'],
    ['Niranthar', 'Raja', 'Raja learns Part 8'],
], [1.2, 3.1, 2.25], row_fill=speaker_fill(0))
para('This is why everyone reads every part once.', italic=True)

# ============================================================================ PART 13 CHECKLISTS
h1('Part 13. Personal checklists')
for name, items in [
    ('Srivatsan B', ['5 signed reports', 'Drive upload done and checked', 'Laptop + charger, charged 100%', '`check:db` shows three ✓', 'Starts the two terminals; checks `/ready`', 'Keeps time; thanks the examiner and invites questions at the end']),
    ('Raja Vishnu', ['Group copy of the report', 'Logins slip (3 accounts)', 'Opens the three browser windows, signs in, zoom 90%', 'Deletes practice risks after every rehearsal']),
    ('Rithvik R', ['Creates the 3 demo accounts (before the day)', 'Opens the code tabs; closes `api\\.env`; minimises terminals', 'Knows K0 (security design) and Part 10 by heart']),
    ('Niranthar M Javagal', ['Hotspot phone with data', 'Pen drive with the backup video', 'Starts the Oracle database the night before; checks it in the morning', 'Knows where the Wi-Fi switch is']),
]:
    fg, bg, _ = SPK[name]
    h2(name, rgb(fg))
    bullets([f'☐  {i}' for i in items])
h2('Everyone')
bullets(['☐  Uniform, ID card, hall ticket', '☐  Arrive 30 minutes early', '☐  Pen, pencil, ruler for the diagram', '☐  Know your own part by heart and everyone else’s once'])
h2('After the exam')
bullets(['Stop both terminals (**Ctrl + C**).', 'Delete the demo risks (Ransomware…, Test risk…) from the Oracle database.', 'Stop the Oracle database in OCI if you won’t use it for a while.'])

h1('Key numbers and terms')
table([
    ['Fact', 'Value'],
    ['Design failures / design principles', '7 / 7'],
    ['Test scenarios', '23'],
    ['Old system vs ERMA-GRC', '4 of 18 vs **18 of 18** (and 3 of 4 beyond the audit)'],
    ['Database', 'Oracle Autonomous Database: 216 tables, 247 foreign keys'],
    ['Roles', '5: Administrator, Risk Manager, Assessor, Auditor, Viewer'],
    ['Tests', '94 API · 21 unit · 49 end-to-end'],
    ['Risk bands', 'Low < 7 · Moderate 7–11 · High 12–15 · Critical ≥ 16'],
    ['Account lock / session', '5 wrong attempts → 15 minutes · 8 hours, httpOnly cookie'],
], [2.6, 3.95])
table([
    ['Term', 'Meaning'],
    ['GRC', 'Governance, risk and compliance: software that keeps risk, control and compliance records together'],
    ['ERM', 'Enterprise risk management: managing risks across the whole organisation'],
    ['RCSA', 'Risk and control self-assessment: identify, rate, control and monitor risks in a cycle'],
    ['Inherent / residual', 'Risk before / after controls'],
    ['SLE', 'Single loss expectancy: money lost if the risk happens once'],
    ['KRI', 'Key risk indicator: a measured number with amber and red thresholds'],
    ['Maker-checker', 'One person creates, a different person approves'],
    ['Tamper-evident', 'Any change to past records is detected (hash chain)'],
    ['ORDS', 'Oracle REST Data Services: the REST interface to the Oracle database'],
], [1.6, 4.95])
para('**Find 7 failures → create 7 rules → build ERMA-GRC → 18 of 18 prevented.**', align=WD_ALIGN_PARAGRAPH.CENTER)

d.core_properties.title = 'ERMA-GRC team presentation and demonstration guide'
d.core_properties.author = ''
d.save(OUT)
print('written', OUT)
