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

# Speaker colours (used for headings and call-out boxes)
SPK = {
    'Srivatsan B': ('1F4E79', 'E8EEF6', 'Team leader'),
    'Raja Vishnu': ('7A4A00', 'FBF1E2', 'Risk lifecycle'),
    'Rithvik R': ('5B2C6F', 'F1E9F5', 'Approvals and security'),
    'Niranthar M Javagal': ('0E5A3E', 'E8F2EC', 'Analytics and reliability'),
}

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

# page numbers, bottom centre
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
    if align:
        p.alignment = align
    if italic:
        run(p, text, italic=True, size=size, color=GREY)
    else:
        rich(p, text, size)
    return p


def page_break():
    d.add_paragraph().add_run().add_break(WD_BREAK.PAGE)


def h1(text, color=GREEN):
    p = d.add_paragraph()
    p.paragraph_format.space_before = Pt(10)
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


def no_split(t):
    for r in t.rows:
        trPr = r._tr.get_or_add_trPr()
        cs = OxmlElement('w:cantSplit'); cs.set(qn('w:val'), 'true'); trPr.append(cs)


def table(rows, widths, size=9.5, head='E8EFEA'):
    t = d.add_table(rows=len(rows), cols=len(rows[0]))
    t.style = 'Table Grid'
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    t.autofit = False
    # fixed layout + explicit grid so every renderer keeps the column widths
    tblPr = t._tbl.tblPr
    lay = OxmlElement('w:tblLayout'); lay.set(qn('w:type'), 'fixed'); tblPr.append(lay)
    grid = t._tbl.tblGrid
    for j, gc in enumerate(grid.findall(qn('w:gridCol'))):
        gc.set(qn('w:w'), str(int(widths[j] * 1440)))
    for j, col in enumerate(t.columns):
        col.width = Inches(widths[j])
    for i, r in enumerate(rows):
        for j, c in enumerate(r):
            cell = t.cell(i, j)
            cell.width = Inches(widths[j])
            p = cell.paragraphs[0]
            p.paragraph_format.space_after = Pt(1)
            if i == 0:
                run(p, c, bold=True, size=size)
                shade(cell, head)
            else:
                rich(p, c, size)
    no_split(t)
    trPr = t.rows[0]._tr.get_or_add_trPr()
    hdr = OxmlElement('w:tblHeader'); hdr.set(qn('w:val'), 'true'); trPr.append(hdr)
    d.add_paragraph().paragraph_format.space_after = Pt(2)


def box(title, lines, fill='F4F1EA', title_color=GREEN):
    t = d.add_table(rows=1, cols=1)
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    c = t.cell(0, 0)
    c.width = Inches(6.5)
    shade(c, fill)
    p = c.paragraphs[0]
    run(p, title, bold=True, size=9.5, color=title_color)
    for ln in lines:
        q = c.add_paragraph()
        q.paragraph_format.space_after = Pt(2)
        rich(q, ln, 10)
    no_split(t)
    d.add_paragraph().paragraph_format.space_after = Pt(1)


def image(name, width=5.8, folder=IMG):
    p = d.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.add_run().add_picture(str(folder / name), width=Inches(width))


def code(lines):
    t = d.add_table(rows=1, cols=1)
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    c = t.cell(0, 0); c.width = Inches(6.5); shade(c, 'F2F2F2')
    for k, ln in enumerate(lines):
        q = c.paragraphs[0] if k == 0 else c.add_paragraph()
        q.paragraph_format.space_after = Pt(0)
        run(q, ln, mono=True, size=9.5)
    no_split(t)
    d.add_paragraph().paragraph_format.space_after = Pt(1)


def segment(speaker, num, title, minutes, clicks, say, point=None, ask=None, img=None):
    fg, bg, _ = SPK[speaker]
    h2(f'{num}. {title}   ({minutes})', rgb(fg))
    if clicks:
        box('CLICK / DO', clicks, 'EEF3F0', rgb(fg))
    box('SAY', [f'“{s}”' for s in say], bg, rgb(fg))
    if point:
        box('POINT AT THE SCREEN', point, 'F2F2F2', rgb(fg))
    if ask:
        box('IF THE EXAMINER ASKS', ask, 'FBF0EE', rgb(fg))
    if img:
        image(img, 5.4)


def speaker_header(name, role, minutes, summary):
    fg, bg, _ = SPK[name]
    t = d.add_table(rows=1, cols=1)
    c = t.cell(0, 0); c.width = Inches(6.5); shade(c, bg)
    p = c.paragraphs[0]
    run(p, name, bold=True, size=18, color=rgb(fg))
    run(p, f'   ·   {role}   ·   {minutes}', size=11, color=GREY)
    q = c.add_paragraph(); rich(q, summary, 10.5)
    d.add_paragraph().paragraph_format.space_after = Pt(2)


# ============================================================================ cover
p = d.add_paragraph(); p.paragraph_format.space_before = Pt(60)
run(p, 'ERMA-GRC', bold=True, size=34, color=GREEN)
p = d.add_paragraph(); run(p, 'Team presentation and demonstration guide', size=18)
p = d.add_paragraph(); run(p, 'Project Lab Examination · BCG786 Project Phase II', size=12, color=GREY)
d.add_paragraph()
table([
    ['Member', 'USN', 'Role in the presentation', 'Time'],
    ['**Srivatsan B** (team leader)', '1AT23CG104', 'Opening, problem, objectives, methodology, architecture, security design, results, conclusion, questions', '≈ 9 min'],
    ['**Raja Vishnu**', '1AT23CG080', 'Live demo 1: the risk lifecycle (dashboard → add, rate and submit a risk)', '≈ 4 min'],
    ['**Rithvik R**', '1AT23CG084', 'Live demo 2: approvals and security (maker-checker, blocked self-approval, users, audit trail)', '≈ 4 min'],
    ['**Niranthar M Javagal**', '1AT23CG071', 'Live demo 3: analytics, modules and reliability (heatmaps, KRIs, reports, outage)', '≈ 4 min'],
], [1.6, 0.95, 3.15, 0.75], size=9.5)
para('Total: about 20–22 minutes, plus questions. Every click in this guide was tested on the running application.', italic=True)
d.add_paragraph()
h2('How to use this guide')
bullets([
    '**Part 1–3:** what the whole team does in the days before, the night before and on exam morning.',
    '**Part 4:** the 5-minute set-up after the write-up, with a job for each person.',
    '**Part 5:** the presentation itself, speaker by speaker, with exactly what to click and say.',
    '**Part 6–9:** code questions, a question bank with an owner for each question, what to do if something breaks, and final checklists.',
    '**Each person:** learn your own part word for word, and read everyone else’s part once, so anyone can cover for anyone.',
])

# ============================================================================ part 1
page_break()
h1('Part 1. The days before the exam')
h2('1.1 Paperwork and uploads (from the college notice: compulsory)')
table([
    ['Task', 'Who', 'Done?'],
    ['**5 project reports**, signed by the guide, for the external examiner', 'Srivatsan', '☐'],
    ['**1 group copy** of the report to the lab instructor', 'Raja', '☐'],
    ['**Google Drive:** report PDF + running code into your batch-number folder', 'Srivatsan', '☐'],
    ['Code for Drive: GitHub → branch `feature/production-grade-refactor` → **Code → Download ZIP**. It contains no secrets.', 'Srivatsan', '☐'],
    ['**Never upload** `api\\.env` or the `api\\data` folder (passwords and the database secret)', 'Everyone', '☐'],
    ['Placement uniform, college ID card, hall ticket', 'Each person', '☐'],
], [4.4, 1.2, 0.8])
box('WARNING', ['If the report and running code are not uploaded to the Drive, the college notice says the student **will not be allowed** into the exam. Upload early, then open the Drive link once to check the files are there.'], 'FBF0EE')

h2('1.2 The demo laptop')
bullets([
    'Choose **one laptop** (Srivatsan’s) and use only that one for every practice and on the day.',
    'Node.js 22 installed; in the project folder `npm install` and `npm --prefix api install` already run.',
    '`api\\.env` points at the **real Oracle database** (`…/ords/peri_erm`). `npm --prefix api run check:db` shows three ✓.',
    '`BOOTSTRAP_ADMIN_PASSWORD=` is **empty** (the admin account already exists).',
    'Windows: **Settings → System → Power → Screen and sleep: Never** (when plugged in). **Pause Windows Update** for one week.',
    'Pack the **charger**. Keep a **phone hotspot** ready with mobile data.',
])

h2('1.3 Demo accounts (create once)')
para('Sign in as the Administrator → **Administration → Users → Add user**:')
table([
    ['Name', 'Email (example)', 'Role', 'Used by'],
    ['Srivatsan B', 'srivatsan359@gmail.com', 'Administrator', 'Srivatsan, Rithvik (users, audit trail), Niranthar (settings)'],
    ['Arun Assessor', 'assessor@demo.local', 'Assessor', 'Raja (adds and submits the risk)'],
    ['Riya Manager', 'manager@demo.local', 'Risk Manager', 'Rithvik (approves; self-approval is blocked)'],
], [1.25, 1.75, 1.15, 2.35])
para('Passwords: 12+ characters with letters and numbers, for example `DemoPassword2026`. **Write all three logins on a slip of paper** and keep it in Srivatsan’s pocket.')

h2('1.4 Clean demo data')
bullets([
    'Your Oracle database (schema PERI_ERM) holds **18 demo risks** of a sample enterprise. Good.',
    'Run `db/install/11_align_appetite_categories.sql` once in Database Actions (as PERI_ERM) if not yet done, so the Risk appetite page matches the risk types.',
    '**After every practice**, delete the practice risks (Ransomware…, Test risk…) so the examiner sees clean data: Risk register → open the risk → **⋯ → Delete** (as Administrator or Risk Manager).',
])

h2('1.5 Practice plan')
table([
    ['When', 'What', 'Goal'],
    ['Practice 1', 'Read this guide together. Each person reads their own part aloud while the leader clicks.', 'Everyone knows the flow'],
    ['Practice 2', 'Full run, each person clicks their own part, with a stopwatch.', 'Under 22 minutes'],
    ['Practice 3', 'Full run + Srivatsan asks the others 10 questions from Part 7.', 'Confident answers'],
    ['Practice 4 (night before)', 'Full run on the exam laptop, then delete the practice data.', 'Ready to go'],
], [1.4, 3.6, 1.4])

h2('1.6 Backups')
bullets([
    '**Backup video (Plan C):** record a 5-minute screen video of the full demo (**Win + Alt + R**, or **Win + G**). Save it on the laptop and on a pen drive.',
    'Screenshots of every screen in `docs/research/paper/figures/screens/`.',
    'The project report PDF open in a window.',
    '**Offline fallback (Plan B):** the demo database (Part 8) works without internet.',
])

# ============================================================================ part 2/3
h1('Part 2. The night before')
bullets([
    '**Start the Oracle database:** OCI console → Autonomous Database → if it says **Stopped**, click **Start** and wait for **Available** (2–5 minutes). A free database stops by itself after about a week without use.',
    'Run `npm --prefix api run check:db` → three ✓.',
    'Do **Practice 4**, then delete the practice risks.',
    'Charge the laptop to 100%. Close every other app.',
    'Bag: charger, hotspot phone, pen drive (video), 5 signed reports, group copy, hall tickets, ID cards, the logins slip, a pen and a ruler for the diagram.',
], numbered=True)

h1('Part 3. Exam morning (report 30 minutes early)')
bullets([
    'Switch on the laptop. Connect to the internet (college Wi-Fi or the hotspot). Open any website to check.',
    'OCI console: the database must be **Available**.',
    'VS Code terminal: `npm --prefix api run check:db` → three ✓. If not, see Part 8.',
    'Do **not** start the app yet. That happens after the write-up (Part 4).',
], numbered=True)
h2('The written part (before the demo)')
para('Write the six topics from your write-up sheet (`docs/exam/ERMA-GRC_Exam_Writeup.pdf`): **Abstract, Objectives, Methodology, System Architecture (draw the diagram with a ruler), Conclusion, Future Enhancements.** Always include the key numbers: 7 failures, 7 rules, 23 test scenarios, old system 4 of 18, ERMA-GRC 18 of 18, 216 tables, 5 roles.')

# ============================================================================ part 4 setup
page_break()
h1('Part 4. Set-up after the write-up (5 minutes, everyone has a job)')
table([
    ['Who', 'Job', 'Done when'],
    ['**Niranthar**', 'Check the internet works and the OCI database is **Available**. Keep the hotspot ready.', 'Database Available'],
    ['**Srivatsan**', 'Start the application (below). Check `http://localhost:5000/ready`.', '`"database":"ok"`'],
    ['**Raja**', 'Open the three browser sessions and sign in (below). Zoom 90%. Open the Dashboard.', 'Three users signed in'],
    ['**Rithvik**', 'In VS Code open the code tabs from Part 6. **Close the `api\\.env` tab.** Minimise the terminals.', 'Code tabs ready'],
], [1.1, 4.0, 1.4])
h2('4.1 Start the application (Srivatsan)')
para('Open two terminals in VS Code (**Terminal → New Terminal**, then **+**). Start them in this order:')
code(['Terminal 1 (API):      npm --prefix api run dev',
      '                       wait for  "ERMA-GRC API listening"  "port":5000',
      '',
      'Terminal 2 (web app):  npm run dev',
      '                       wait for  "Ready"  and  http://localhost:3000'])
bullets([
    '**Do not** start `dev:fake-db`: you are using the real Oracle database.',
    'Open **http://localhost:5000/ready** → must show `{"status":"ready","database":"ok"}`.',
    'Then **minimise the terminals**. During the demo the examiner should only see the browser.',
])
h2('4.2 Three browser sessions (Raja)')
para('One browser window keeps one sign-in, so use three separate sessions:')
table([
    ['Window', 'Sign in as', 'Used in segment'],
    ['**Chrome** (normal)', 'Administrator', 'S1–S4, R3–R4, N1–N6'],
    ['**Chrome Incognito** (Ctrl + Shift + N)', 'Assessor', 'R1 (Raja’s part)'],
    ['**Microsoft Edge** (normal)', 'Risk Manager', 'Rithvik’s part'],
], [2.6, 1.5, 2.4])
para('Set each window to **90% zoom** (Ctrl + minus) so the side menu and the detail panel fit together. Put the Administrator window in front, on the **Dashboard**.')

# ============================================================================ part 5 presentation
page_break()
h1('Part 5. The presentation, speaker by speaker')
para('Order: **Srivatsan (opening) → Raja → Rithvik → Niranthar → Srivatsan (closing) → questions.** Each speaker ends with a hand-over line so the presentation flows as one team.', italic=True)

# ---------------- Srivatsan opening
speaker_header('Srivatsan B', 'Team leader', '≈ 7 minutes (opening) + 2 minutes (closing)',
               'Opens the presentation, explains the problem, objectives, method and architecture, links each demo to the design, closes with the results and leads the questions. Stands next to the laptop and controls the order.')

segment('Srivatsan B', 'S1', 'Greeting and team introduction', '30 s', None, [
    'Good morning, sir/madam. We are batch [number]. I am Srivatsan, the team leader, with Raja Vishnu, Rithvik and Niranthar.',
    'Our project is **ERMA-GRC**: a secure, full-lifecycle enterprise risk management system, built on the governance, risk and compliance model.',
    'I will explain the problem and the design. Then my teammates will demonstrate the application live: Raja the risk lifecycle, Rithvik approvals and security, and Niranthar analytics and reliability. I will close with the results.',
])
segment('Srivatsan B', 'S2', 'What is GRC, and why it matters', '1 min', ['Show the **Dashboard** in the Administrator window.'], [
    'Every organisation has risks: cyber attacks, fraud, supplier failure, regulation. Enterprise risk management means identifying these risks, rating them, controlling them and monitoring them.',
    'GRC software keeps the records: the risk register, the ratings, the approvals and the audit trail. Boards, auditors and regulators trust what this software shows them.',
    'So the software itself must be trustworthy. If it shows a wrong rating or loses an approval, management takes wrong decisions.',
])
segment('Srivatsan B', 'S3', 'The problem we found', '1.5 min', None, [
    'We started by auditing an existing GRC application, checking both its code and how it behaved when running. It looked finished, but it had serious design failures.',
    'First, it **invented ratings** for risks nobody had rated. Second, every save **reset approvals back to draft**, so approvals were lost. Third, the server **trusted anyone who claimed to be an administrator** in a request header. Fourth, the audit trail was kept **in the browser**, where any user could edit it. Fifth, when the database was down, it still said **“saved successfully”**, and the data was lost.',
    'No hacker was needed. Ordinary design decisions turned the system into a source of risk instead of a control.',
])
segment('Srivatsan B', 'S4', 'Objectives and method', '1.5 min', None, [
    'Our objectives were: find these design failures, define a design rule for each one, build a new secure system on those rules, and test the old and the new system on the same data.',
    'We followed the **design science** method: **audit, rules, build, deploy, test**. The audit gave us **seven failure modes**. For each one we defined a **design principle**, for example: show only recorded data, enforce security on the server, keep a tamper-evident audit trail, and show errors honestly.',
    'We built ERMA-GRC in five phases: locking down secrets, a new authenticated API, real data on every screen, a complete interface redesign, and production engineering with Docker, automated tests and a CI pipeline.',
])
box('KNOW THIS TABLE (Srivatsan)', [
    'Fake ratings → show only recorded data (“Not rated”)',
    'Approvals overwritten → decisions change only through approval',
    'Security only in the browser → all checks on the server',
    'Editable audit trail → tamper-evident hash-chained audit trail',
    '“Saved” when the save failed → errors shown honestly',
    'Data scattered in the browser → one database for everything',
    'Delete buttons on fake rows → no placeholder rows',
    'Status typed in by the client → status calculated by rules',
], 'E8EEF6', rgb('1F4E79'))
segment('Srivatsan B', 'S5', 'System architecture', '2 min', ['Show your **drawn diagram** on the answer sheet or the board, or the figure below.'], [
    'ERMA-GRC has **three tiers**.',
    'The **presentation tier** is a Next.js and React web application. It only shows data. It decides nothing about security.',
    'The **application tier** is a Node.js and Express API. This is the brain: it signs users in, checks the role on every request, validates every input, runs the approval workflow, and writes every action to the audit trail.',
    'The **data tier** is **Oracle Autonomous Database** in the cloud, reached through Oracle REST Data Services with OAuth2. The application never holds the database password, only a client key.',
    'Everything you will see today is live data from our Oracle database.',
], img=None)
image('architecture.png', 5.6, HERE)
segment('Srivatsan B', 'S6', 'Security design in one minute', '1 min', None, [
    'Passwords are stored only as **scrypt hashes**. Five wrong attempts lock the account for fifteen minutes.',
    'A signed session token is kept in an **httpOnly cookie**, which browser scripts cannot read, and every change needs an extra CSRF header.',
    'There are **five roles**: Administrator, Risk Manager, Assessor, Auditor and Viewer, enforced by the server, not just by hiding buttons.',
    'The audit trail is a **hash chain**: each entry contains an HMAC-SHA-256 hash of the previous one, so any change to the history is detected.',
    'Now Raja will show the risk lifecycle.',
])

# ---------------- Raja
page_break()
speaker_header('Raja Vishnu', 'Risk lifecycle', '≈ 4 minutes',
               'Shows how a risk is recorded and rated through the RCSA lifecycle, as the Assessor, and submits it for approval.')
segment('Raja Vishnu', 'R1', 'The dashboard', '1 min', ['Administrator window: **Dashboard**. Point to the four figures at the top, the risk matrix and **Needs attention**.'], [
    'This is the executive dashboard: active risks, high and critical risks, control coverage and approvals waiting.',
    'Every number is calculated from the Oracle database through the API. Nothing is hard-coded.',
    'Where a risk has no rating, the system says **“Not rated”**. The old system invented a number here. No rating is better than a false rating.',
], img='dashboard.png')
segment('Raja Vishnu', 'R2', 'The RCSA lifecycle and the risk register', '45 s', ['Switch to the **Incognito window (Assessor)**. Click **RCSA lifecycle → Risk register**.', 'Point to the step bar: 1 Assessment cycles → 2 Risk register → 3 Inherent assessment → 4 Controls & mitigation → 5 Monitoring.', 'Show the tabs: All risks, Needs rating, Awaiting approval, Draft, Approved, and the search and filters.'], [
    'RCSA means risk and control self-assessment. A risk moves through five steps: the assessment cycle, the register, the inherent rating, the controls, and monitoring.',
    'I am signed in as an **Assessor**, the person who records and rates risks.',
])
segment('Raja Vishnu', 'R3', 'Add and rate a new risk', '1.5 min', [
    'Click **Add risk**.',
    'Risk statement: `Ransomware attack encrypts the ERP database and halts order processing`',
    'Category `Technology` · Business process `Order to cash` · Risk owner `CIO`',
    'Likelihood **4 – Likely** · Impact **5 – Severe** · Single loss expectancy `250000`',
    'Click **Add risk** → the message **“Risk added to the register”** appears.',
], [
    'The score is likelihood times impact: four times five is **twenty**, which is in the **Critical** band. The bands are Low below seven, Moderate seven to eleven, High twelve to fifteen and Critical sixteen and above.',
    'Single loss expectancy is the money lost if the risk happens once: two lakh fifty thousand dollars here. It is entered by a person. The system never invents it.',
    'The record is now saved in Oracle, and the server has recorded that I created it.',
])
segment('Raja Vishnu', 'R4', 'The risk detail panel and submission', '1 min', [
    'Click the new risk. The detail panel opens on the right.',
    'Show **Inherent → residual** (the 5 × 5 grid with the risk at 20), **Controls**, **Action plans**, **Approval**.',
    'Click **Submit for approval** → **“Submitted for approval”**.',
], [
    'Here is the full picture of one risk: its position on the matrix, the controls that reduce it, the action plans, and its approval status.',
    'Residual risk, the risk after controls, shows “Not rated” until someone rates it. Again, nothing is calculated behind the user’s back.',
    'I have submitted it. As an Assessor, I cannot approve my own work. Rithvik will now show how approval works.',
], img='risk-detail.png')

# ---------------- Rithvik
page_break()
speaker_header('Rithvik R', 'Approvals and security', '≈ 4 minutes',
               'Shows maker-checker approval, the blocked self-approval, user roles and the tamper-evident audit trail.')
segment('Rithvik R', 'K1', 'Maker-checker approval', '1 min', [
    'Switch to the **Edge window (Risk Manager)**.',
    'Optional: show **Controls & policy → Approvals** (the approvals inbox).',
    'Open **Risk register**, click Raja’s ransomware risk → **Approve** → **Approve** again in the confirmation box → **“Risk approved”**.',
], [
    'I am signed in as a **Risk Manager**. The risk Raja submitted is waiting for a decision.',
    'I approve it. One person made the record and a different person checked it. This is called **maker-checker**, a basic control in banking and audit.',
    'If someone without approval rights edits an approved risk later, it automatically goes back to review. Approved content can never change silently.',
])
segment('Rithvik R', 'K2', 'Self-approval is blocked', '1 min', [
    'Still as the Risk Manager: **Add risk** → statement `Test risk created by the Risk Manager` → **Add risk**.',
    'Open it → **Submit for approval** → **Approve** → confirm.',
    'The error appears: **“You cannot approve or reject a record you created — another approver must decide.”**',
], [
    'Now I create my own risk and try to approve it. The Risk Manager has approval rights, but not over their own work.',
    'This check runs on the **server**. It finds who created the record from the audit trail, not from anything the browser sends, so it cannot be bypassed by editing the web page.',
    'In the old system, anyone could send a header saying “I am the administrator” and approve anything.',
], point=['Point to the red error message and read it aloud.'])
segment('Rithvik R', 'K3', 'Users and roles', '45 s', ['Switch to the **Chrome window (Administrator)** → **Administration → Users**. Show the three accounts and their roles.'], [
    'Every person has their own account. There are no shared logins, so every action is accountable.',
    'There are five roles. The Administrator manages users and settings. The Risk Manager approves. The Assessor records and rates risks. The Auditor reads everything, including the audit trail. The Viewer can only read.',
])
segment('Rithvik R', 'K4', 'The tamper-evident audit trail', '1.25 min', [
    'Open **Administration → Audit trail**.',
    'Point to the green badge **“Integrity verified · N entries”**. Click its refresh icon to verify again.',
    'Point to today’s entries: Raja’s **Create**, my **Approve**, the **Sign in** of every user.',
], [
    'This is the audit trail. The server records every sign-in and every change, with the identity from the signed-in session. Nobody can record an action under someone else’s name.',
    'Each entry contains a keyed hash, **HMAC-SHA-256**, of the entry before it, so the entries form a chain. If anyone edits or deletes an old entry, the chain breaks and this badge turns red.',
    'Now Niranthar will show the analytics and how the system behaves when something fails.',
], img='audit-trail.png')

# ---------------- Niranthar
page_break()
speaker_header('Niranthar M Javagal', 'Analytics and reliability', '≈ 4 minutes',
               'Shows the analytics, the supporting modules, reports and settings, and proves that errors are shown honestly by taking the database offline.')
segment('Niranthar M Javagal', 'N1', 'Heatmaps', '45 s', ['Administrator window: **Analytics → Heatmaps**. Click **Inherent**, **Residual**, **Movement**.'], [
    'The heatmap places each rated risk by likelihood and impact. **Inherent** is before controls, **Residual** is after controls, and **Movement** shows how far controls moved each risk.',
    'Unrated risks are left out and counted separately. They are never placed at a guessed position.',
])
segment('Niranthar M Javagal', 'N2', 'Key risk indicators', '45 s', ['Open **Analytics → Key risk indicators**. Show the Breach and Warning counts and open one indicator.'], [
    'A key risk indicator is a measured number that warns when a risk is growing, for example unplanned IT outage hours per month.',
    'Each has an amber and a red threshold. The status, within appetite, warning or breach, comes from the reading and the thresholds.',
])
segment('Niranthar M Javagal', 'N3', 'Controls, appetite and the other modules', '45 s', ['Quickly open **Control library**, **Risk appetite**, **Policies**, then **Vendors**, **Incidents**, **Business continuity**, **Scenarios**.'], [
    'Controls are defined once in the library, with their effectiveness, and applied to many risks.',
    'Risk appetite compares real exposure with the limits set by the board.',
    'Vendors, incidents, business continuity plans and scenarios are all stored in the same Oracle database. In the old system several of these lived only in each user’s browser, so every user saw different data.',
])
segment('Niranthar M Javagal', 'N4', 'Reports and settings', '30 s', ['Open **Analytics → Reports** → choose **Risk register** → show **Print** and **Export CSV**. Then **Administration → Settings** → **Risk bands**.'], [
    'Reports print as an A4 board pack and export to Excel-compatible CSV for auditors.',
    'In Settings, the organisation sets its own risk bands and currency, and every page uses the same values.',
])
segment('Niranthar M Javagal', 'N5', 'Honest errors: take the database offline', '1 min', [
    'Turn **Wi-Fi off** on the laptop (or switch off the hotspot) for a moment.',
    'In the browser, open **Risk register** (or press F5).',
    'The app shows **“Couldn’t load this data — The database is unreachable right now. Please retry.”**',
    'Turn **Wi-Fi back on**, wait 5 seconds, click **Try again** → the risks are back.',
], [
    'Now I disconnect the database. Watch what the application does.',
    'It tells the truth: the database is unreachable. The old system said “saved successfully” in this situation, kept the data in memory, and lost it.',
    'I reconnect and click Try again. Everything is back, and nothing was lost or faked.',
], img='database-outage.png')
segment('Niranthar M Javagal', 'N6', 'How we tested it', '30 s', None, [
    'The project has **94 API tests, 18 unit tests and 49 end-to-end browser tests**. They run automatically on GitHub on every change, with lint, type checks and a security audit of the libraries.',
    'Back to Srivatsan for the results.',
])

# ---------------- Srivatsan closing
page_break()
speaker_header('Srivatsan B', 'Team leader: closing', '≈ 2 minutes',
               'Ties the demonstration to the results, states the limitations before the examiner asks, and invites questions.')
segment('Srivatsan B', 'S7', 'Results', '45 s', None, [
    'We tested the old system and ERMA-GRC on **23 scenarios** with exactly the same stored data.',
    'On the 18 problems found in the audit, the old system prevented **4**. ERMA-GRC prevented **all 18**. On 4 further scenarios beyond the audit, ERMA-GRC prevented **3**.',
])
table([
    ['Scenario group', 'Old system', 'ERMA-GRC'],
    ['18 problems from the audit', '4 of 18', '**18 of 18**'],
    ['4 scenarios beyond the audit', '0 of 4', '**3 of 4**'],
    ['1 boundary scenario (expected to fail)', '0 of 1', '0 of 1'],
], [3.2, 1.5, 1.5])
segment('Srivatsan B', 'S8', 'Limitations (say them before you are asked)', '30 s', None, [
    'We also report where ERMA-GRC still falls short. First, a risk indicator’s status is calculated by rule in the interface, but a client calling the API directly can still send its own status. Second, a person who holds the secret audit key could rewrite the history offline.',
    'Both have clear fixes, which are our future enhancements.',
])
segment('Srivatsan B', 'S9', 'Future enhancements and close', '45 s', None, [
    'Next, we would calculate every status on the server, store audit-trail checkpoints outside the system, move user accounts into Oracle, add single sign-on and email alerts, and test the system with a real organisation.',
    'To conclude: poor design alone can make software show false information. ERMA-GRC prevents that with server-side security, maker-checker approvals, a tamper-evident audit trail and honest error messages.',
    'Thank you. We are happy to answer your questions.',
])

# ============================================================================ part 6 code
page_break()
h1('Part 6. “Show me the code”: where to point')
para('Rithvik opens these tabs before the demo. The person who presented the feature answers; Srivatsan answers architecture questions.', italic=True)
table([
    ['Examiner asks about', 'Answered by', 'Open this file', 'What to point at'],
    ['Architecture, folders', 'Srivatsan', 'Project root (VS Code Explorer)', '`app/` and `components/` web app · `api/` server · `db/` database scripts · `e2e/` tests'],
    ['Passwords', 'Srivatsan', '`api/src/auth/passwords.ts`', '`hashPassword` uses scrypt + random salt; `passwordProblem`: 12+ characters, letters and numbers'],
    ['Sessions', 'Srivatsan', '`api/src/auth/session.ts`', 'JWT signed with `jose`, stored in an httpOnly cookie'],
    ['Roles', 'Rithvik', '`api/src/auth/permissions.ts`', 'The 5 roles and their permission sets'],
    ['CSRF / origin check', 'Rithvik', '`api/src/auth/middleware.ts` (≈ line 45)', 'Rejects requests without `X-Requested-With` or from other websites'],
    ['Self-approval block', 'Rithvik', '`api/src/tables/routes.ts` (≈ line 246)', 'Finds the creator in the audit log; throws “You cannot approve…”'],
    ['Audit hash chain', 'Rithvik', '`api/src/audit/log.ts` (lines 54, 187)', '`hashEntry` (HMAC-SHA-256) and `verify()`'],
    ['Risk score and bands', 'Raja', '`lib/risk.ts`', '`scoreOf` (L × I) and `bandOf` (7 / 12 / 16)'],
    ['Database errors', 'Niranthar', '`api/src/ords/client.ts` (line 216)', 'Returns “The database could not be reached”, never fake success'],
    ['Allowed tables and columns', 'Niranthar', '`api/src/tables/registry.ts`', '`TABLES`: only listed tables and typed columns are reachable'],
    ['Tests', 'Niranthar', '`api/test/`, `e2e/`, `.github/workflows/ci.yml`', 'The test suites and the CI pipeline'],
], [1.35, 0.85, 1.85, 2.45], size=8.5)
box('NEVER', ['Never open `api\\.env` on screen: it holds the database secret. Keep the terminals minimised during the demo.'], 'FBF0EE')

# ============================================================================ part 7 Q&A
h1('Part 7. Question bank (with an owner for each question)')
para('Rule: the owner answers first; Srivatsan adds a sentence if needed. Answer briefly and truthfully. If you do not know: “We have not explored that yet; it is a good future enhancement.”', italic=True)
qa = [
    ('Srivatsan', 'What problem does your project solve?', 'GRC software produces evidence that management trusts. We showed that poor design can make that evidence false, and built a system whose design prevents it.'),
    ('Srivatsan', 'Why three tiers?', 'Separation of concerns: the browser only displays, the server enforces all rules, and the database stores the data. Security in the browser alone can be bypassed.'),
    ('Srivatsan', 'Why Oracle Autonomous Database?', 'A managed, patched, secure cloud database with strong integrity (foreign keys, check constraints). ORDS exposes it over REST with OAuth2, so the app never holds the database password.'),
    ('Srivatsan', 'Why Next.js and Node.js?', 'One language, TypeScript, end to end; type checking catches errors early; both are widely used and well supported.'),
    ('Srivatsan', 'What methodology did you follow?', 'Design science: audit the problem, define design rules, build, deploy, test, then report. The build itself was done in five phases.'),
    ('Srivatsan', 'What is the difference from commercial GRC tools?', 'Commercial tools like Archer or ServiceNow are expensive and closed. Ours is designed specifically so the evidence it shows can be trusted, and we tested that.'),
    ('Raja', 'What is RCSA?', 'Risk and control self-assessment: business units identify their risks, rate them, record the controls and monitor them, in a cycle.'),
    ('Raja', 'How is the risk score calculated?', 'Likelihood 1 to 5 times impact 1 to 5, giving 1 to 25. Low below 7, Moderate 7–11, High 12–15, Critical 16 and above; the bands can be changed in Settings.'),
    ('Raja', 'Inherent versus residual risk?', 'Inherent is before controls; residual is after controls. Residual is rated by a person, not calculated automatically.'),
    ('Raja', 'What is SLE?', 'Single loss expectancy: the estimated money lost if the risk happens once. It is entered by the assessor, never invented.'),
    ('Rithvik', 'What is maker-checker?', 'One person creates a record and a different person approves it. ERMA-GRC refuses self-approval on the server.'),
    ('Rithvik', 'How does the server know who the user is?', 'From the signed session token in an httpOnly cookie, never from anything the browser claims, like a header or a name in the request.'),
    ('Rithvik', 'How are passwords protected?', 'Hashed with scrypt and a random salt; 12+ characters with letters and numbers; 5 wrong attempts lock the account for 15 minutes; a locked account gives the same message as a wrong password.'),
    ('Rithvik', 'How does the hash chain detect tampering?', 'Each entry stores an HMAC-SHA-256 of the previous hash plus the entry. Verification recomputes the chain; any edit, insertion or deletion breaks it. The key is secret.'),
    ('Rithvik', 'Can someone defeat the audit trail?', 'A person holding the secret key could recompute it. That is our stated limitation; the fix is storing checkpoints outside the system.'),
    ('Rithvik', 'What if two approvers click Approve at the same moment?', 'Only one decision is saved; the other gets a conflict error. We tested this.'),
    ('Niranthar', 'How did you test the system?', '94 API tests, 18 unit tests and 49 end-to-end browser tests, run automatically in GitHub Actions on every change, plus 23 scenarios comparing the old and new systems.'),
    ('Niranthar', 'What happens if the database goes down?', 'The app shows a clear error and never pretends a save worked. We showed this live.'),
    ('Niranthar', 'Is it protected against common web attacks?', 'Server-side input validation, an allow-list of tables and columns, blocked path traversal, CSRF header check, CORS allow-list, rate limits and httpOnly cookies.'),
    ('Niranthar', 'How would you deploy it?', 'Two Docker images, web and API, behind HTTPS, connected to the Oracle database; health and readiness checks and structured logs.'),
    ('Srivatsan', 'What are the limitations?', 'A KRI status sent directly to the API is still accepted, and an insider with the audit key could rewrite history. Both are planned fixes.'),
    ('Srivatsan', 'Did you use any AI tools?', 'Answer truthfully about how your team used them, what you did yourselves, and how you checked the results.'),
    ('Srivatsan', 'What would you do next?', 'Server-side status for every metric, external audit checkpoints, user accounts in Oracle, single sign-on, email alerts, money-based risk analysis and a mobile-friendly version.'),
]
cur = None
for owner, q, a in qa:
    if owner != cur:
        cur = owner
        fg, _, _ = SPK[{'Srivatsan': 'Srivatsan B', 'Raja': 'Raja Vishnu', 'Rithvik': 'Rithvik R', 'Niranthar': 'Niranthar M Javagal'}[owner]]
        p = d.add_paragraph(); p.paragraph_format.space_before = Pt(6); p.paragraph_format.keep_with_next = True
        run(p, owner, bold=True, size=11, color=rgb(fg))
    p = d.add_paragraph(); p.paragraph_format.space_after = Pt(0); p.paragraph_format.keep_with_next = True
    run(p, 'Q. ' + q, bold=True)
    p = d.add_paragraph(); p.paragraph_format.left_indent = Inches(0.25); p.paragraph_format.space_after = Pt(5)
    rich(p, 'A. ' + a)

# ============================================================================ part 8 troubleshooting
page_break()
h1('Part 8. If something goes wrong')
table([
    ['Problem', 'What to do'],
    ['`/ready` says `"database":"unavailable"`', '1. Check the internet.  2. OCI console: database **Stopped** → **Start** (2–5 min).  3. `npm --prefix api run check:db` and follow its message.'],
    ['College Wi-Fi blocks the Oracle address', 'Switch to the phone hotspot, then click **Try again**.'],
    ['No internet at all', '**Plan B (offline):** in `api\\.env` put the demo lines back (below), start `npm --prefix api run dev:fake-db` first, then the API and the web app. Sample data appears.'],
    ['“Email or password is incorrect”', 'Retype from the logins slip. After 5 failures the account is locked for 15 minutes: use another account.'],
    ['“Port already in use”', 'Close the old terminals (or restart VS Code) and start the two terminals again.'],
    ['A page shows an error', 'Click **Try again**. If it repeats, look at terminal 1 for a red error.'],
    ['Laptop or app fails completely', '**Plan C:** play the backup video, then explain the architecture and the code from Part 6.'],
], [2.2, 4.3])
para('**Plan B, the four demo lines for `api\\.env`:**')
code(['ORDS_BASE_URL=http://localhost:8181/ords/grc',
      'ORDS_TOKEN_URL=http://localhost:8181/ords/grc/oauth/token',
      'ORDS_CLIENT_ID=local',
      'ORDS_CLIENT_SECRET=local'])
para('Keep a copy of your real Oracle lines in a safe place (not on paper you hand in), so you can switch back.', italic=True)

h2('Calm phrases if something breaks')
bullets([
    '“The cloud database connection dropped. While it reconnects, let me show you the same screen in our recording.”',
    '“Let me show you how this works in the code instead.”',
])

# ============================================================================ part 9 checklists
h1('Part 9. Final checklists')
h2('Bring')
table([
    ['Item', '☐'],
    ['Uniform, ID card, hall ticket (all four)', '☐'],
    ['5 signed reports + 1 group copy', '☐'],
    ['Laptop (charged 100%) + charger', '☐'],
    ['Phone hotspot with data', '☐'],
    ['Pen drive with the backup video', '☐'],
    ['Logins slip (3 accounts)', '☐'],
    ['Pen, pencil, ruler (diagram)', '☐'],
], [5.8, 0.6])
h2('Do not')
bullets([
    'Do not show `api\\.env` on screen, or keep terminals on top during the demo.',
    'Do not run `dev:fake-db` while using the real Oracle database.',
    'Do not claim anything that is not true. If you do not know, say so.',
    'Do not argue with the examiner. Thank them for each suggestion.',
    'Do not panic if something fails: switch to Plan B or C calmly.',
])
h2('After the exam')
bullets([
    'Stop both terminals (**Ctrl + C**).',
    'Delete the demo risks you created (Ransomware…, Test risk…) from the Oracle database.',
    'Stop the Oracle database in the OCI console if you will not use it for a while.',
])

h1('Appendix. Key numbers and terms')
table([
    ['Fact', 'Value'],
    ['Design failures found in the audit', '7 (F1–F7)'],
    ['Design principles', '7 (DP1–DP7)'],
    ['Test scenarios', '23'],
    ['Old system: problems prevented', '4 of 18'],
    ['ERMA-GRC: problems prevented', '18 of 18 (and 3 of 4 beyond the audit)'],
    ['Database', 'Oracle Autonomous Database, 216 tables, 247 foreign keys'],
    ['Roles', '5: Administrator, Risk Manager, Assessor, Auditor, Viewer'],
    ['Tests', '94 API · 18 unit · 49 end-to-end'],
    ['Risk bands', 'Low < 7 · Moderate 7–11 · High 12–15 · Critical ≥ 16'],
    ['Account lock', '5 wrong attempts → 15 minutes'],
    ['Session', '8 hours, httpOnly cookie'],
], [3.0, 3.5])
table([
    ['Term', 'Meaning'],
    ['GRC', 'Governance, risk and compliance: software that keeps risk, control and compliance records together'],
    ['ERM', 'Enterprise risk management: managing risks across the whole organisation'],
    ['RCSA', 'Risk and control self-assessment: identify, rate, control and monitor risks in a cycle'],
    ['Inherent / residual', 'Risk before / after controls'],
    ['SLE', 'Single loss expectancy: money lost if the risk happens once'],
    ['KRI', 'Key risk indicator: a measured number with amber and red thresholds'],
    ['Maker-checker', 'One person creates, a different person approves'],
    ['Audit trail', 'Permanent record of who did what and when'],
    ['Tamper-evident', 'Any change to past records is detected (hash chain)'],
    ['ORDS', 'Oracle REST Data Services: the REST interface to the Oracle database'],
], [1.6, 4.9])
para('One-line summary: **Find 7 failures → create 7 rules → build ERMA-GRC → 18 of 18 prevented.**', align=WD_ALIGN_PARAGRAPH.CENTER)

d.core_properties.title = 'ERMA-GRC team presentation and demonstration guide'
d.core_properties.author = ''
d.save(OUT)
print('written', OUT)
