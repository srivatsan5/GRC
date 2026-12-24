"""
Build the complete application walkthrough for the Project Lab Examination (Word + PDF).

One continuous flow through every feature of ERMA-GRC: what to show, what to click,
what to say and how to explain it. Nothing is assigned to a person; the "Who" column
in the step list is left blank for the team to fill in.

    python3 -I docs/exam/build_walkthrough.py
    soffice --headless --convert-to pdf --outdir docs/exam docs/exam/ERMA-GRC_Complete_Walkthrough.docx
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
REPO = HERE.parent.parent
OUT = HERE / 'ERMA-GRC_Complete_Walkthrough.docx'
SHOTS = HERE / 'walkthrough-img'
OLD = REPO / 'docs/demo/examiner-guide'
FONT = 'Calibri'
GREEN = RGBColor(0x0E, 0x5A, 0x3E)
GREY = RGBColor(0x55, 0x55, 0x55)
BLUE = RGBColor(0x1F, 0x4E, 0x79)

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
def run(p, text, bold=False, italic=False, size=None, color=None, mono=False):
    r = p.add_run(text)
    r.bold, r.italic = bold, italic
    r.font.name = 'Consolas' if mono else FONT
    if size:
        r.font.size = Pt(size)
    if color is not None:
        r.font.color.rgb = color
    return r


def rich(p, text, size=None, color=None, italic=False):
    for part in re.split(r'(\*\*[^*]+\*\*|`[^`]+`)', text):
        if not part:
            continue
        if part.startswith('**'):
            run(p, part[2:-2], bold=True, italic=italic, size=size, color=color)
        elif part.startswith('`'):
            run(p, part[1:-1], mono=True, size=(size or 10.5) - 1)
        else:
            run(p, part, italic=italic, size=size, color=color)


def para(text, size=None, after=4, italic=False, align=None):
    p = d.add_paragraph()
    p.paragraph_format.space_after = Pt(after)
    if align is not None:
        p.alignment = align
    rich(p, text, size, GREY if italic else None, italic)
    return p


BREAK = {'next': False}


def page_break():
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


def h2(text, color=None, size=12.5):
    p = d.add_paragraph()
    if BREAK['next']:
        p.paragraph_format.page_break_before = True
        BREAK['next'] = False
    p.paragraph_format.space_before = Pt(10)
    p.paragraph_format.space_after = Pt(3)
    p.paragraph_format.keep_with_next = True
    run(p, text, bold=True, size=size, color=color)
    return p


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


def table(rows, widths, head='D9E7DF', size=9.5, row_fill=None):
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


def box(title, lines, fill='F4F1EA', title_color=GREEN, size=10):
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
        rich(q, ln, size)
    no_split(t)
    d.add_paragraph().paragraph_format.space_after = Pt(1)


def image(path, width=6.0):
    p = d.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_after = Pt(2)
    p.add_run().add_picture(str(path), width=Inches(width))


def caption(text):
    para(text, size=8.5, after=6, italic=True, align=WD_ALIGN_PARAGRAPH.CENTER)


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


STEPS = []   # (number, title, core?, minutes, menu) for the overview table


def step(num, title, core, minutes, menu, show=None, say=None, explain=None, point=None, ask=None, img=None, img_note=None):
    """One stop on the walkthrough. core=True means it belongs in the 20-minute run."""
    STEPS.append((num, title, core, minutes, menu))
    tag = 'CORE' if core else 'EXTRA'
    p = h2(f'Step {num}.  {title}', BLUE, 13.5)
    run(p, f'     {tag} · {minutes}', size=9.5, color=GREEN if core else GREY)
    para(f'**Where:** {menu}', size=9.5, after=3)
    if img:
        image(SHOTS / img, 6.0)
        caption(img_note or 'Demo data. On the day your screen shows your own Oracle data, so names and numbers will differ.')
    if show:
        box('SHOW AND CLICK', show, 'EEF3F0', GREEN)
    if say:
        box('SAY (to the examiner, in your own words)', [f'“{s}”' for s in say], 'E8EEF6', BLUE)
    if explain:
        box('EXPLAIN (what is happening behind the screen)', explain, 'F7F2E8', RGBColor(0x7A, 0x4A, 0x00))
    if point:
        box('POINT OUT', point, 'F2F2F2', GREY)
    if ask:
        box('IF THE EXAMINER ASKS', [f'**Q. {q}**  A. {a}' for q, a in ask], 'FBF0EE', RGBColor(0x8B, 0x1A, 0x1A))


# ============================================================================ COVER
p = d.add_paragraph(); p.paragraph_format.space_before = Pt(6)
run(p, 'ERMA-GRC', bold=True, size=34, color=GREEN)
p = d.add_paragraph(); run(p, 'The complete application walkthrough', size=19)
p = d.add_paragraph(); run(p, 'What to show, what to click, what to say and how to explain every feature', size=12, color=GREY)
p = d.add_paragraph(); run(p, 'Project Lab Examination  ·  BCG786 Project Phase II', size=12, color=GREY)
para('This guide is **one continuous flow** through the whole application, from switching the laptop on to the last question. It is not split between people. Every step has the same five parts:')
table([
    ['Box', 'What it tells you'],
    ['**Where**', 'The menu path to the screen, exactly as it appears in the left sidebar.'],
    ['**SHOW AND CLICK**', 'What to open, what to click and what to type, in order.'],
    ['**SAY**', 'Sentences to say to the examiner while you click. Learn the meaning, then say it in your own words.'],
    ['**EXPLAIN**', 'How the feature works behind the screen: the reasoning, the rule or the code. Use it when the examiner wants depth.'],
    ['**IF THE EXAMINER ASKS**', 'Likely questions on that screen, with short answers.'],
], [1.8, 4.75])
para('Each step is marked **CORE** (show it in the normal 20-minute demo) or **EXTRA** (show it if there is time or if the examiner asks). Part 1 lists all the steps on one page with a blank **Who** column; fill it in when you decide who presents what.')
box('THREE RULES FOR THE WHOLE DEMO', [
    '**1. Talk while you click.** Never click in silence. Say what you are opening and why it matters.',
    '**2. Real data, honest words.** Everything on screen comes from your Oracle Autonomous Database. If something is empty or not rated, say so; that is a feature, not a flaw.',
    '**3. One voice at a time.** Whoever is presenting has the mouse. Everyone else stands still and listens.',
], 'E8EEF6', BLUE)
h2('What is in this guide')
table([
    ['Part', 'Contents'],
    ['1', 'The whole flow on one page (all steps, times, CORE / EXTRA, blank “Who” column)'],
    ['2', 'Before the demo: preparing the laptop, the Oracle database, accounts and browser windows'],
    ['3', 'The opening talk: GRC, the problem, objectives, method, architecture, security (no clicking)'],
    ['4', 'Signing in and finding your way around the application (steps 1–3)'],
    ['5', 'The RCSA lifecycle: cycles, risk register, rating, controls, monitoring (steps 4–11)'],
    ['6', 'Approvals and maker-checker (steps 12–14)'],
    ['7', 'Analytics: heatmaps, residual analysis, KRIs, reports (steps 15–19)'],
    ['8', 'Controls and policy: control library, risk appetite, policies (steps 20–22)'],
    ['9', 'Enterprise risk: vendors, incidents, business continuity, scenarios (steps 23–26)'],
    ['10', 'Administration: users and roles, settings, the audit trail (steps 27–29)'],
    ['11', 'Reliability and engineering: honest errors, testing, deployment (steps 30–31)'],
    ['12', 'Results, limitations, future work and closing'],
    ['13', 'Questions and answers (every topic)'],
    ['14', '“Show me the code”: where each feature lives'],
    ['15', 'If something goes wrong'],
    ['16', 'Key numbers, terms and the final checklist'],
], [0.6, 5.95], size=9.5)

# ============================================================================ PART 1 OVERVIEW (filled at the end)
page_break()
h1('Part 1. The whole flow on one page')
para('Print this page. CORE steps make a demo of about 20 minutes plus the opening talk; EXTRA steps add about 15 minutes. Fill in the **Who** column when you split the work.', italic=True)
OVERVIEW_ANCHOR = d.add_paragraph()   # the table is inserted here once all steps are known

# ============================================================================ PART 2 BEFORE
page_break()
h1('Part 2. Before the demo')
h2('2.1 The days before')
table([
    ['Task', '☐'],
    ['Latest code on the exam laptop (GitHub → branch `feature/production-grade-refactor` → **Code → Download ZIP**). Copy your old `api\\.env` and `api\\data` folder into the new copy. Run `npm install` and `npm --prefix api install`.', '☐'],
    ['`api\\.env` points at your Oracle database: `ORDS_BASE_URL=https://…oraclecloudapps.com/ords/peri_erm` and the matching token URL, client ID and secret.', '☐'],
    ['`npm --prefix api run check:db` shows **three ✓** (token, table access, reachable).', '☐'],
    ['Three demo accounts exist (table below). Logins written on a slip of paper.', '☐'],
    ['A few risks in Oracle are **rated** (likelihood and impact), a few have a **residual** rating, and at least one is **Submitted**. The heatmaps and analytics then have something to show.', '☐'],
    ['`db/install/11_align_appetite_categories.sql` run once in Database Actions (as PERI_ERM), so risk appetite can match categories.', '☐'],
    ['Laptop: **Power → Sleep: Never** while plugged in; Windows Update paused for a week.', '☐'],
    ['A 5-minute **backup screen recording** of the demo (Win + Alt + R) on the laptop and a pen drive.', '☐'],
    ['A phone hotspot with mobile data, in case the college Wi-Fi blocks the Oracle address.', '☐'],
], [6.0, 0.55], size=9.5)
table([
    ['Account', 'Email (example)', 'Role', 'Opened in'],
    ['Srivatsan B', 'your administrator email', 'Administrator', 'Chrome (normal window)'],
    ['Arun Assessor', 'assessor@demo.local', 'Assessor', 'Chrome Incognito (Ctrl + Shift + N)'],
    ['Riya Manager', 'manager@demo.local', 'Risk Manager', 'Microsoft Edge'],
], [1.35, 1.8, 1.2, 2.2])
para('Create the two demo accounts as the Administrator: **Administration → Users → Add user** (step 27). Passwords need 12+ characters with letters and numbers, for example `DemoPassword2026`.')
h2('2.2 The night before')
bullets([
    'Open the **OCI console → Autonomous Database**. If it says **Stopped**, click **Start** and wait for **Available** (2–5 minutes). A free database stops by itself after about a week without use.',
    'Run `npm --prefix api run check:db` → three ✓.',
    'Do one full practice run on the exam laptop, then delete the practice risks so the examiner sees clean data (Risk register → open the risk → **⋯ → Delete**, as Administrator).',
    'Charge the laptop to 100%. Pack the charger, pen drive and logins slip.',
])
h2('2.3 Starting the application (after the written exam)')
para('Open the project folder in VS Code. Open two terminals (**Terminal → New Terminal**, twice).')
code(['Terminal 1 (the API, the "brain"):',
      '    npm --prefix api run check:db        → three ✓',
      '    npm --prefix api run dev             → wait for  "ERMA-GRC API listening"  port 5000',
      '',
      'Terminal 2 (the web app):',
      '    npm run dev                          → wait for  "Ready"  and  http://localhost:3000'])
bullets([
    'Open **http://localhost:5000/ready** in the browser. It must show `{"status":"ready","database":"ok"}`. This proves the API can reach Oracle.',
    'Open **http://localhost:3000** in three windows and sign in: Chrome as **Administrator**, Chrome Incognito as **Assessor**, Edge as **Risk Manager**. One browser window keeps one sign-in, so each role needs its own window. Switch with **Alt + Tab**.',
    'Minimise the terminals. Close any file that shows secrets. **Never open `api\\.env` in front of the examiner.**',
    'Zoom the browser to 90% (Ctrl + minus) so whole pages fit on the screen.',
])
box('ABOUT THE SMALL “N” BUTTON', ['A small round **N** button may appear at the bottom-right of the screen (bottom-left in the screenshots in this guide). It is the Next.js developer indicator, shown only because the app runs with `npm run dev`. It is not part of ERMA-GRC; ignore it or close it with its ×.'], 'F2F2F2', GREY)

# ============================================================================ PART 3 OPENING TALK
page_break()
h1('Part 3. The opening talk (5–6 minutes, before any clicking)')
para('Stand beside the laptop with the Dashboard open. Look at the examiner, not the screen. These five topics give the examiner the context for everything they will see.', italic=True)
h2('3.1 Greeting and what the project is')
box('SAY', [
    '“Good morning, sir/madam. We are batch [number]: Srivatsan, Raja Vishnu, Rithvik and Niranthar.”',
    '“Our project is **ERMA-GRC**, a secure, full-lifecycle **enterprise risk management** web application built on the **governance, risk and compliance** model. We will first explain the problem and the design, then show the whole application running on our Oracle cloud database.”',
], 'E8EEF6', BLUE)
h2('3.2 What GRC and enterprise risk management are')
box('SAY', [
    '“Every organisation faces risks: cyber attacks, fraud, supplier failure, new regulations. **Enterprise risk management** means identifying these risks, rating how likely and how serious they are, putting controls in place, and monitoring them.”',
    '“**GRC software** keeps the records: the risk register, the ratings, the approvals and the audit trail. Boards, auditors and regulators trust what it shows. So the software itself must be trustworthy: if it shows a wrong rating or loses an approval, management takes wrong decisions.”',
], 'E8EEF6', BLUE)
h2('3.3 The problem we found')
box('SAY', [
    '“We started by auditing an existing GRC application, its code and its behaviour while running. It looked finished, but it had serious design failures.”',
    '“It **invented ratings** for risks nobody had rated. Every save **reset approvals back to draft**. The server **trusted anyone who claimed to be an administrator**. The audit trail was kept **in the browser**, where anyone could edit it. And when the database was down it still said **“saved successfully”**, and the data was lost.”',
    '“No hacker was needed. Ordinary design decisions turned the system into a source of risk instead of a control.”',
], 'E8EEF6', BLUE)
h2('3.4 Objectives and method')
box('SAY', [
    '“Our objectives: find these design failures, define a design rule for each, build a new secure system on those rules, and test the old and the new system on the same data.”',
    '“We followed the **design science** method: **audit, rules, build, deploy, test**. The audit gave us **seven failure modes**, and for each we defined a **design principle**.”',
    '“We built ERMA-GRC in five phases: locking down secrets, a new authenticated API, real data on every screen, a complete interface redesign, and production engineering with Docker, automated tests and a CI pipeline.”',
], 'E8EEF6', BLUE)
table([
    ['Failure in the old system', 'Design rule in ERMA-GRC', 'Where you will see it'],
    ['Invented ratings', 'Show only recorded data (“Not rated”)', 'Steps 4, 15'],
    ['Approvals overwritten on save', 'Decisions change only through approval', 'Steps 12–13'],
    ['Security only in the browser', 'Every check on the server', 'Steps 13, 27'],
    ['Editable audit trail', 'Tamper-evident, hash-chained audit trail', 'Step 29'],
    ['“Saved” when the save failed', 'Errors shown honestly', 'Step 30'],
    ['Data scattered in each browser', 'One database for everything', 'Steps 20–26'],
    ['Delete buttons on fake rows', 'No placeholder rows', 'Step 6'],
    ['Status typed in by the client', 'Status calculated by rules', 'Steps 17, 21'],
], [2.1, 2.55, 1.9], size=9.5)
h2('3.5 System architecture')
image(HERE / 'architecture.png', 5.6)
caption('Draw this on the board or your answer sheet if you can.')
box('SAY', [
    '“ERMA-GRC has **three tiers**.”',
    '“The **presentation tier** is a **Next.js and React** web app written in TypeScript. It only shows data; it decides nothing about security.”',
    '“The **application tier** is a **Node.js and Express** API, the brain. It signs users in, checks the role on every request, validates every input, runs the approval workflow and writes every action to the audit trail.”',
    '“The **data tier** is **Oracle Autonomous Database** in the cloud, reached through **Oracle REST Data Services** with OAuth2. The app never holds the database password, only a client key.”',
], 'E8EEF6', BLUE)
h2('3.6 The security design in one minute')
box('SAY', [
    '“Passwords are stored only as **scrypt hashes**. Five wrong attempts lock the account for fifteen minutes.”',
    '“After sign-in, a signed session token sits in an **httpOnly cookie** that browser scripts cannot read, and every change needs an extra **CSRF** header.”',
    '“There are **five roles**, Administrator, Risk Manager, Assessor, Auditor and Viewer, and the **server** checks the role on every request.”',
    '“Every action goes into an **audit trail that is a hash chain**, so any change to history is detected. Now let us show you the application.”',
], 'E8EEF6', BLUE)

# ============================================================================ PART 4 SIGN-IN AND LAYOUT
page_break()
h1('Part 4. Signing in and finding your way around')
step(1, 'The sign-in page', True, '1 min', 'http://localhost:3000 (sign out first, or use a fresh window)',
     show=['Show the sign-in page. Type the Administrator email and password and press **Sign in**.',
           'Optional: first type a wrong password once to show the error message.'],
     say=['Every person has their own account. There are no shared logins, so every action can be traced to a person.',
          'If someone types a wrong password five times, the account is locked for fifteen minutes. This stops password guessing.'],
     explain=['The password is checked by the **API**, not the browser. It is stored only as a **scrypt hash with a random salt**, so even we cannot read it.',
              'A wrong password and a locked account show the **same message**, so an attacker cannot tell which accounts exist.',
              'On success the API sets a signed session token (a JWT) in an **httpOnly cookie** named `erma_session`. JavaScript in the page cannot read it, so a malicious script cannot steal the session. The session lasts at most 8 hours, and users are signed out after the idle time set in Settings.'],
     ask=[('Why scrypt and not plain SHA?', 'scrypt is deliberately slow and memory-hard, so guessing millions of passwords is expensive. A plain hash can be cracked quickly.'),
          ('What are the password rules?', 'At least 12 characters with letters and numbers.')],
     img='login.jpg')
step(2, 'The layout: sidebar, search, alerts and your account', True, '1 min', 'Any page',
     show=['Point to the **left sidebar** and its groups: Dashboard · RCSA lifecycle (steps 1–5) · Analytics · Controls & policy · Enterprise risk · Administration.',
           'Click the **panel button** at the top, left of the page name, to collapse the sidebar to icons; click it again to expand it.',
           'Click the **search box** at the top (or press **Ctrl + K**). Type “risk” to show that it finds pages and records. Press Esc.',
           'Click the **bell**: it lists what needs attention (KRI breaches, approvals waiting). Close it.',
           'Click your **name** at the top right: theme (Light / Dark), density (Comfortable / Compact), **Change password**, **Sign out**. Close it.'],
     say=['The sidebar follows the way a risk team works: first the RCSA lifecycle, then analytics, then controls and policy, then the wider enterprise risk modules and administration.',
          'The bell gathers everything waiting for this user, so nothing is missed.'],
     explain=['The menu adapts to the role: **Audit trail** is shown only to roles that may read it (Administrator, Risk Manager, Auditor) and **Users** and **Settings** only to the Administrator. Hiding a menu is only for convenience; the **server** still refuses the request if the role is wrong.',
              'The search (command palette) searches page names and records loaded from the database.'],
     img='hdr-palette.jpg', img_note='The search window (Ctrl + K). Demo data.')
image(SHOTS / 'hdr-usermenu.jpg', 4.6)
caption('The account menu: theme, density, change password, sign out.')
step(3, 'The executive dashboard', True, '2 min', 'Dashboard',
     show=['Point to the figures at the top: **Active risks, High & critical, Control coverage, Approvals waiting for me**, the **recorded SLE**, open action plans, KRIs in red and open incidents.',
           'Point to the **Inherent risk matrix**; click **Residual**, then **Movement**, then back to **Inherent**. Click a coloured cell to list its risks.',
           'Point to **Needs attention** (KRI breaches) and **Approvals waiting for you**.',
           'Point to **Exposure against appetite** at the bottom.',
           'Point to **Export register (CSV)** at the top right.'],
     say=['This is the executive view of the organisation’s risk position. Every number is calculated from the Oracle database through the API when the page loads; nothing is hard-coded.',
          'Look here: some risks say **“Not rated”**. The old system invented a number here. In ERMA-GRC, no rating is better than a false rating.',
          'The matrix places each rated risk by likelihood and impact. Green is low, amber moderate, orange high and red critical.'],
     explain=['**Score = likelihood × impact**, each from 1 to 5, so the score is 1–25. The bands are **Low 1–6, Moderate 7–11, High 12–15, Critical 16–25**. The thresholds come from Settings (step 28), so every page uses the same bands.',
              '**Current score** = residual if the risk has a residual rating, otherwise inherent.',
              '**Control coverage** = how many active risks have at least one control applied.',
              '**SLE (single loss expectancy)** = the money lost if the risk happens once, entered by a person.'],
     ask=[('Where do these numbers come from?', 'From the Oracle tables, read through the API at page load. Refresh the page after a change and the numbers change.')],
     img='dashboard.jpg')

# ============================================================================ PART 5 RCSA
page_break()
h1('Part 5. The RCSA lifecycle')
para('RCSA means **risk and control self-assessment**: business units identify their risks, rate them, record the controls, and monitor them, in a cycle. ERMA-GRC follows the five stages in order, and the **step bar** at the top of every RCSA page shows where you are.', italic=True)
step(4, 'The RCSA overview', False, '1 min', 'Search “RCSA overview” (Ctrl + K), or click the RCSA lifecycle heading',
     show=['Point to the five stage cards and their live counts.', 'Point to the step bar: 1 Assessment cycles → 2 Risk register → 3 Inherent assessment → 4 Controls & mitigation → 5 Monitoring.'],
     say=['Five stages take a risk from a planned cycle to a monitored action plan. Every figure here is live from the register: how many are rated, how many have controls, how many plans are open.'],
     explain=['The progress line under each step shows how much of that stage is done, for example “12 of 20 rated”.'],
     img='rcsa-overview.jpg')
step(5, 'Stage 1: Assessment cycles', False, '1 min', 'RCSA lifecycle → Assessment cycles',
     show=['Point to the tabs: All cycles, Planned, In progress, Under review, Completed.', 'Click **New assessment cycle** and show the fields: name, reference, status, type, period, start and end dates, submission deadline, notes. Click **Cancel** (or create one if you want to show it).'],
     say=['An assessment cycle is one round of risk assessment, for example “Q1 2026 IT risk assessment”. It groups the risks assessed together and has a deadline.',
          'The page shows how many risks in open cycles are rated and approved, and the next deadline.'],
     img='dlg-cycle.jpg', img_note='The “New assessment cycle” form.')
step(6, 'Stage 2: The risk register', True, '1.5 min', 'RCSA lifecycle → Risk register (as Assessor, in the Incognito window)',
     show=['Switch to the **Incognito** window (Assessor). Open **Risk register**.',
           'Point to the tabs: **All risks, Needs rating, Awaiting approval, Draft, Approved**.',
           'Point to the search and the filters: Inherent band, Residual band, Process, Cycle, Owner.',
           'Point to **Comfortable / Compact**, **Columns**, **Export CSV** and **Import CSV**.'],
     say=['The risk register is the central list of every identified risk, with its owner, its inherent and residual rating and its approval status.',
          'I am signed in as an **Assessor**, the person who records and rates risks. Assessors can create and edit risks, but they cannot approve them.'],
     explain=['Every row comes from the Oracle table `PER_TRN_IDENTIFY_RISK` through the API. The API only allows listed tables and typed columns (an allow-list), so a request cannot read or write anything else.',
              '**Import CSV** loads many risks at once from a spreadsheet; only the risk statement is required, and ratings must be whole numbers 1–5. **Export CSV** gives auditors the register as a file.',
              'There are no placeholder rows: the old system showed fake rows with working delete buttons.'],
     img='register.jpg')
step(7, 'Add a new risk (live)', True, '1.5 min', 'Risk register → Add risk (as Assessor)',
     show=['Click **Add risk**.',
           'Risk statement: `Ransomware attack encrypts the ERP database and halts order processing`',
           'Category `Technology` · Business process `Order to cash` · Risk owner `CIO`',
           'Likelihood **4 – Likely** · Impact **5 – Severe** → the form shows **20 · Critical**.',
           'Single loss expectancy: `250000`',
           'Click **Add risk** → the message **“Risk added to the register”** appears.'],
     say=['The score is likelihood times impact: four times five is **twenty**, which is **Critical**.',
          'Single loss expectancy is the money lost if the risk happens once, two hundred and fifty thousand here. A person enters it; the system never invents it.',
          'The record is now saved in Oracle, and the **server** has recorded that I created it.'],
     explain=['The form checks the input, and the **API checks it again** with a schema (zod), because the browser can never be trusted. A rating outside 1–5 is refused by the server.',
              'The new risk starts as **Draft**. The server writes a **Create** entry to the audit trail with the signed-in user’s identity taken from the session, not from anything the browser sends.'],
     img='dlg-addrisk.jpg', img_note='The “Add risk” form.')
step(8, 'The risk detail panel and Submit for approval', True, '1.5 min', 'Risk register → click the new risk',
     show=['Click the ransomware risk; the detail panel opens on the right.',
           'Point to **Owner, Cycle, Process, SLE**; the **Inherent → residual** 5 × 5 grid; **Controls**; **Action plans**; **Approval**; **View this risk in the audit trail**.',
           'Click **Submit for approval** → **“Submitted for approval”**.'],
     say=['Here is the complete picture of one risk: where it sits on the matrix, the controls that reduce it, the action plans, and its approval status.',
          'Residual risk, the risk after controls, says “Not rated” until someone rates it. Nothing is calculated behind the user’s back.',
          'I have submitted it. As an Assessor I cannot approve it; a Risk Manager must decide. We will see that in step 12.'],
     explain=['The approval panel shows the rule in words: **nobody can approve or reject a risk they created**. This is maker-checker.',
              '**Full page** opens the same risk on its own page, which is useful for long records.'],
     img='register-detail.jpg', img_note='The risk detail panel. Demo data.')
step(9, 'Stage 3: Inherent assessment', True, '1.5 min', 'RCSA lifecycle → Inherent assessment',
     show=['Point to the tabs **Needs rating** and **All risks**.',
           'Click **Rate** on a risk that is not rated.',
           'Choose a **likelihood** and an **impact** card; the inherent score and band appear, and the risk is placed on the small matrix on the right.',
           'Show the **Basis for the rating** box (required) and **Impact description**.',
           'Click **Save assessment** (or **Choose another risk** to leave it).'],
     say=['Inherent risk is the risk **before any controls**: how likely and how serious it would be if we did nothing.',
          'The assessor must write the **basis for the rating**. A number without a reason is not evidence; an auditor needs to know why.'],
     explain=['Likelihood 1 Rare, 2 Unlikely, 3 Possible, 4 Likely, 5 Almost certain. Impact 1 Insignificant, 2 Minor, 3 Moderate, 4 Major, 5 Severe.',
              'The risk is not placed on the matrix until **both** values are chosen. The old system filled in a default; ERMA-GRC does not.',
              'Saving writes an **Update** entry to the audit trail. **Next: controls & residual** moves the risk on to stage 4.'],
     img='dlg-rate.jpg', img_note='Rating a risk before controls.')
step(10, 'Stage 4: Controls & mitigation, and the residual rating', True, '2 min', 'RCSA lifecycle → Controls & mitigation',
     show=['Point to the four figures: **Need treatment, At or above High (≥ 12), No controls applied, Not rated yet**.',
           'Point to the **Why listed** column (“Score ≥ 12”, “No controls”).',
           'Click **Controls** on a risk. On its page click **Apply control**: choose the risk, a **library control**, its type and frequency, **design** and **operating** effectiveness (Effective / Partial / Ineffective), and evidence notes. Click **Apply control** (or Cancel).',
           'On the same page, **pick a cell** on the grid (or choose residual likelihood and impact) to set the **residual rating**. Point to **Reduction: N points lower after controls**.',
           'Optional: click **Control testing** to show every applied control with its test result.'],
     say=['This stage lists the risks that need treatment: those rated High or above, or with no control at all.',
          'A control is something that reduces a risk, for example multi-factor authentication or a daily bank reconciliation. We take it from the control library and apply it to the risk.',
          '**Residual risk** is the risk that remains once the controls are in place. A person rates it after looking at the controls, and the page shows how many points the controls reduced the risk.'],
     explain=['**Design effectiveness**: is the control designed well enough to reduce the risk? **Operating effectiveness**: does it actually work in practice when tested?',
              'The “High” threshold (12) is read from Settings, so if the organisation changes its bands, this list changes too.',
              'Residual is **rated, not calculated**: no formula can know how well a control works in a particular business.'],
     img='controls-of-risk.jpg', img_note='One risk’s controls and its residual rating.')
image(SHOTS / 'dlg-applied.jpg', 5.6)
caption('The “Apply a control” form.')
step(11, 'Stage 5: Monitoring and action plans', False, '1.5 min', 'RCSA lifecycle → Monitoring',
     show=['Point to **Open action plans, Overdue, Completed, Average completion**.',
           'Click **New action plan** and show the fields: title, risk, owner, goal, root cause, planned and actual dates, **completion %**, mark as complete. Create one or Cancel.',
           'Optional (search with Ctrl + K): **Mitigation plan hierarchy** (programmes and their sub-plans) and **Treatment pipeline** (plans grouped by progress and due date).'],
     say=['When a risk is too high, the business makes an action plan: who will do what, by when. Monitoring tracks these plans until they are complete.',
          'A plan past its target end date and not complete shows as **overdue**, so management sees slipping work immediately.'],
     explain=['Plans are linked to a risk, so the risk detail panel (step 8) shows its open plans.',
              'Large programmes can be broken into sub-plans in the hierarchy view, with progress rolled up from the plans beneath.'],
     img='dlg-actionplan.jpg', img_note='The “New action plan” form.')

# ============================================================================ PART 6 APPROVALS
page_break()
h1('Part 6. Approvals and maker-checker')
step(12, 'Approve the risk as a Risk Manager', True, '1 min', 'Edge window (Risk Manager) → Risk register',
     show=['**Alt + Tab** to the **Edge** window (Risk Manager). Open **Risk register** → tab **Awaiting approval**.',
           'Click the ransomware risk → **Approve** → **Approve** again in the confirmation box → **“Risk approved”**.'],
     say=['I am now a **Risk Manager**. The risk the Assessor submitted is waiting for a decision.',
          'I approve it. One person made the record; a different person checked it. This is **maker-checker**, a basic control in banking and audit.'],
     explain=['If someone **without** approval rights later edits an approved risk, the server automatically sends it back to **Submitted**, so approved content can never change silently. In the old system every save reset approvals to Draft.',
              ],
     ask=[('Can the Assessor approve if they call the API directly?', 'No. The Assessor role has no “approve” permission, and the server checks the role on every request, so the API refuses it (403).')])
step(13, 'Self-approval is blocked by the server', True, '1 min', 'Edge (Risk Manager) → Risk register',
     show=['**Add risk** → statement `Test risk created by the Risk Manager` → **Add risk**.',
           'Open it → **Submit for approval** → **Approve** → confirm.',
           'The error appears: **“You cannot approve or reject a record you created — another approver must decide.”** Read it aloud.'],
     say=['Now I create my own risk and try to approve it. I have approval rights, but not over my own work.',
          'This check runs on the **server**. It finds who created the record from the **audit trail**, not from anything the browser sends, so it cannot be bypassed by editing the page.',
          'In the old system, anyone could send a header saying “I am the administrator” and approve anything.'],
     explain=['Code: `api/src/tables/routes.ts`, around line 246. The server looks up the **Create** entry for this record in the audit log, compares its actor with the signed-in user, and refuses if they match.',
              'If two approvers click Approve at the same moment, only one decision is saved; the other gets a conflict error (409).'])
step(14, 'The approvals inbox: multi-step approval chains', False, '1.5 min', 'Controls & policy → Approvals',
     show=['Point to the counts: waiting for you, open, approved, rejected; and the tabs **Waiting for me, My requests, All**.',
           'Click a request: point to **Submitted by**, the **Approval chain** (step 1 Risk Manager approved, step 2 Administrator awaiting decision).',
           'Point to **Reject** and **Approve**. Optional: click **Submit request** to show the form (title, type, business unit, amount, details, approver role per step, **Add step**).'],
     say=['Some decisions need several sign-offs, for example a mitigation plan costing two hundred and forty-five thousand dollars. Each step is decided, in order, by someone with that role.',
          'Nobody approves their own request, and **each step needs a different approver**.'],
     explain=['Request types: Risk assessment, Mitigation plan, Control change, Policy update, Risk acceptance. **Rejecting needs a reason**, which the submitter sees.',
              'The sidebar badge on **Approvals** shows how many requests are waiting for the signed-in user.'],
     img='approvals.jpg')

# ============================================================================ PART 7 ANALYTICS
page_break()
h1('Part 7. Analytics')
para('Switch back to **Chrome (Administrator)** for the rest of the demo.', italic=True)
step(15, 'Risk heatmaps', True, '1 min', 'Analytics → Heatmaps',
     show=['Click **Inherent**, then **Residual**, then **Movement**.', 'Click a cell to list the risks in it; click **Open risk** on one.', 'Point to the note “N of M active risks have no inherent rating, so they are missing from this map”.'],
     say=['The heatmap places each rated risk by likelihood and impact. **Inherent** is before controls, **Residual** after controls, and **Movement** shows how far the controls moved each risk.',
          'Unrated risks are left out and **counted separately**. They are never placed at a guessed position.'],
     explain=['Each cell’s colour comes from its score and the risk bands in Settings. The number in a cell is how many risks sit there.'],
     img='heatmaps.jpg')
step(16, 'Residual analysis and the assessment pages', False, '1.5 min', 'Analytics → Residual analysis (tabs at the top)',
     show=['Point to **Residual rated, Average residual score, Lower after controls, High & critical**.',
           'Point to **Movement after controls**: lower, unchanged, higher, and the per-risk arrows.',
           'Click the tabs: **Assessment analytics** (before controls), **Assessment progress** (how far the work has got), **Risk overview** (inherent and residual side by side).'],
     say=['This page shows whether the controls are working: how many risks are lower after controls, and by how many points on average.',
          '**Assessment progress** shows how far the team has got: how many risks are rated, residual-rated, approved and complete.'],
     explain=['Risks without a residual rating are listed as “awaiting” and left out of the averages, so a missing rating never pulls an average down to look better.'],
     img='residual.jpg')
step(17, 'Key risk indicators (KRIs)', True, '1.5 min', 'Analytics → Key risk indicators',
     show=['Point to the counts: **Breach, Warning, Within appetite, No reading**. Breaches are listed first.',
           'On one indicator point to: code, owner, frequency, **Higher is worse**, the latest reading, the change, the trend line and the threshold strip (Within appetite < 8 · Warning ≥ 8 · Breach ≥ 12).',
           'Click **History** to show every reading with its status. Close it.',
           'Click **Record reading**: value, date, notes. Cancel (or record one).',
           'Click the tabs **Readings matrix** (last six readings, coloured) and **Thresholds** (direction, green, amber, red).'],
     say=['A key risk indicator is a measured number that warns early when a risk is growing, for example **unplanned IT outage hours per month**.',
          'Each has an amber and a red threshold. The status, within appetite, warning or breach, comes from the latest reading compared with the thresholds.'],
     explain=['**Direction** matters: for outage hours, higher is worse; for a cash buffer in days, lower is worse.',
              'Changing a threshold does not rewrite the status stored on old readings; it changes how new readings are judged. History stays honest.',
              'KRI breaches also appear on the dashboard and in the bell.'],
     img='kri.jpg')
image(SHOTS / 'dlg-reading.jpg', 5.0)
caption('Recording a new KRI reading.')
step(18, 'Reports and the board pack', True, '1 min', 'Analytics → Reports',
     show=['Point to the catalogue: **Risk register, Control library summary, KRI status, Vendor summary, Incident summary, Audit trail summary**.',
           'Open **Risk register**: point to Generated / Data as of / Prepared by / Source, the totals, and the breakdowns by band, category, owner and approval status.',
           'Point to **Print** (A4 board pack) and **Export CSV**.'],
     say=['Reports are generated on demand from the live database. They print as an A4 board pack and export to CSV for auditors.',
          'Every report states when it was generated, who prepared it and which table it came from, so a reader knows exactly what they are looking at.'],
     img='reports.jpg')
step(19, 'Settings that drive the analytics (preview)', False, '15 s', 'Mention only; shown in step 28',
     say=['The risk bands used by every chart and report are set once in Settings. I will show that at the end with the administration pages.'])

# ============================================================================ PART 8 CONTROLS & POLICY
page_break()
h1('Part 8. Controls and policy')
step(20, 'The control library', True, '1 min', 'Controls & policy → Control library',
     show=['Point to **Controls, Active, Design (average), Operating (average), Never tested**.',
           'Point to a row: code, frameworks (ISO 27001, SOX, GDPR), type (Preventive / Detective / Corrective / Compensating), manual or automated, frequency, owner, last tested, status, the number of risks it covers.',
           'Click **New control** to show the form; Cancel.'],
     say=['Controls are defined **once** in the library and applied to many risks. Each has a design and an operating effectiveness rating from 1 (ineffective) to 5 (fully effective), and the date it was last tested.',
          '“Never tested” is shown openly, because an untested control is not evidence.'],
     explain=['A **preventive** control stops a risk happening (MFA). A **detective** control finds it after it happens (reconciliation). **Corrective** fixes the damage. **Compensating** covers for a missing control.'],
     img='controls.jpg')
step(21, 'Risk appetite', False, '1 min', 'Controls & policy → Risk appetite',
     show=['Point to each statement: category, **posture** (Averse / Cautious / Open), **tolerance score**, the statement, who approved it and when, the review frequency.',
           'Point to the **Exposure against appetite** chart: tolerance compared with the current score.'],
     say=['Risk appetite is how much risk the board is willing to accept in each category. For example, Compliance is **averse**, with a tolerance of 4: almost no risk is acceptable.',
          'The page compares the tolerance with the **highest current score** of the rated risks in that category. If no risk of that type is rated yet, it says **“—”, not zero**, because zero would wrongly look safe.'],
     explain=['The category of the appetite statement is matched, ignoring case, against the risk type of each risk in the register.'],
     img='appetite.jpg')
step(22, 'Policies', False, '45 s', 'Controls & policy → Policies',
     show=['Point to **Policies, Acknowledgment %, Reviews overdue, Linked to controls**.', 'Point to a row: code, version, owner, next review (“84 days overdue”), acknowledged %, status, linked controls.'],
     say=['Policies are the organisation’s rules, for example the Acceptable Use Policy. The system tracks the version, when it must be reviewed, what share of staff have acknowledged it, and which controls put it into practice.',
          'Overdue reviews are shown in days, so nothing is quietly out of date.'],
     img='policies.jpg')

# ============================================================================ PART 9 ENTERPRISE RISK
page_break()
h1('Part 9. Enterprise risk modules')
para('These four modules show that ERMA-GRC covers more than the risk register. All of them use the **same Oracle database** and the same API rules. In the old system several of these lived only in each user’s browser, so every user saw different data.', italic=True)
step(23, 'Vendors (third-party risk)', False, '45 s', 'Enterprise risk → Vendors',
     show=['Point to **Vendors, Critical tier, Reviews overdue, Contract value, Average risk score**.', 'Point to a row: tier, status, contract value, risk score out of 100, next review, open findings.', 'Show **Onboard vendor** (form) and Cancel.'],
     say=['Suppliers bring risk too: a cloud host going down, or a payroll provider leaking data. Each vendor has a risk tier, a risk score, a review date and the open findings from its last assessment.'],
     img='vendors.jpg')
step(24, 'Incidents (loss events)', False, '45 s', 'Enterprise risk → Incidents',
     show=['Point to **Incidents logged, Open, Open critical, Mean time to close, Recorded losses**.', 'Point to a row: severity, status, reported date and how long it has been open, assigned to, loss, linked risks.', 'Show **Report incident** (form) and Cancel.'],
     say=['An incident is a risk that actually happened, for example a supplier invoice paid twice. We record its severity, status, loss and root cause, and link it to the risk it belongs to.',
          'Mean time to close shows how quickly the organisation responds.'],
     explain=['The closed date is set automatically when an incident is closed or mitigated, and cleared if it is reopened, so the time-to-close figure cannot be faked.'],
     img='incidents.jpg')
step(25, 'Business continuity', False, '45 s', 'Enterprise risk → Business continuity',
     show=['Point to **Continuity plans, Tests overdue, Never tested, Average RTO**.', 'Point to a row: RTO, RPO, last tested, next test (overdue in days).', 'Click **Record test** on a plan to show it; Cancel.'],
     say=['A continuity plan says how the business recovers from a disaster, such as losing the head office or a ransomware attack.',
          '**RTO**, the recovery time objective, is how quickly a service must be back. **RPO**, the recovery point objective, is how much data the business can afford to lose, measured in hours.'],
     explain=['The form refuses an RPO larger than the RTO. **Record test** stamps today’s date as the last test and asks for the next test date.'],
     img='bcp.jpg')
step(26, 'Scenarios (stress tests)', False, '45 s', 'Enterprise risk → Scenarios',
     show=['Point to **Scenarios, Total expected loss, Worst stressed loss, Never run**.', 'Point to a row: type, shock %, stressed loss, uplift, probability, expected loss, last run. Point to **Run**.'],
     say=['Scenarios ask “what if?”: what if our main cloud region fails, or the currency falls 20%?',
          '**Expected loss = stressed loss × probability**, and **uplift = stressed loss − baseline loss**. Run stamps when the scenario was last evaluated.'],
     img='scenarios.jpg')

# ============================================================================ PART 10 ADMIN
page_break()
h1('Part 10. Administration')
step(27, 'Users and roles', True, '1.5 min', 'Administration → Users',
     show=['Point to **Users, Active accounts, Active administrators, Never signed in**.',
           'Point to the three accounts, their roles, status and last sign-in.',
           'Click **Add user**: full name, email, **role**, department, **initial password**. Cancel (or create one).',
           'Point to **Reset password** and **Deactivate**.'],
     say=['Every person has their own account, so every action is accountable.',
          'There are five roles. The **Administrator** manages users and settings. The **Risk Manager** approves. The **Assessor** records and rates risks. The **Auditor** reads everything including the audit trail. The **Viewer** can only read.'],
     explain=['Changing someone’s role or deactivating them **ends their sessions immediately**. Every change to a user is written to the audit trail.',
              'The page warns “Consider a second administrator” when there is only one, so the organisation is never locked out.'],
     img='users.jpg')
table([
    ['Role', 'Read', 'Create / edit', 'Delete', 'Approve', 'Audit trail', 'Users & settings'],
    ['Administrator', '✓', '✓', '✓', '✓', '✓', '✓'],
    ['Risk Manager', '✓', '✓', '✓', '✓', '✓', '—'],
    ['Assessor', '✓', '✓', '—', '—', '—', '—'],
    ['Auditor', '✓', '—', '—', '—', '✓', '—'],
    ['Viewer', '✓', '—', '—', '—', '—', '—'],
], [1.35, 0.6, 1.05, 0.7, 0.8, 0.95, 1.1], size=9.5)
para('The table is the permission matrix in `api/src/auth/permissions.ts`. Unknown roles get nothing (deny by default).', size=9.5, italic=True)
step(28, 'Settings: organisation, currency, idle sign-out, risk bands', True, '1 min', 'Administration → Settings',
     show=['Point to **Organisation** (name, industry), **Currency** (with a sample amount), **Session → Idle sign-out** (5–480 minutes).',
           'Point to **Risk bands**: Moderate from 7, High from 12, Critical from 16, and the **live preview** matrix.'],
     say=['The organisation sets its own risk bands and currency once, and every page, chart and report uses the same values.',
          'The idle sign-out applies to every user: after this many minutes without activity in any tab, the user is signed out.'],
     explain=['Change a threshold here and the preview recolours immediately; after **Save settings**, the dashboard, heatmaps and reports all follow.'],
     img='settings.jpg')
step(29, 'The tamper-evident audit trail', True, '1.5 min', 'Administration → Audit trail',
     show=['Point to the green badge **“Integrity verified · N entries”**; click its refresh icon to verify again.',
           'Point to **Entries loaded, Data changes, Sign-ins, Failed actions**.',
           'Point to today’s entries: the Assessor’s **Create** and **Update**, the Risk Manager’s **Approve**, and each **Sign in**.',
           'Point to the filters (Action, Result, From date) and **Export CSV**.'],
     say=['The server records every sign-in and every change, with the identity from the signed-in session. Nobody can record an action under someone else’s name.',
          'Each entry carries a keyed hash, **HMAC-SHA-256**, of the entry before it, so the entries form a **chain**. If anyone edits or deletes an old entry, the chain breaks and this badge turns red.'],
     explain=['Code: `api/src/audit/log.ts`: `hashEntry` (line 54) computes each hash and `verify()` (line 187) re-computes the whole chain. The key is a secret on the server, so a person editing the file cannot compute a valid new hash.',
              'The log is stored by the API and also copied to the Oracle table `ERM_TRN_AUDIT_LOG`.',
              'We say **tamper-evident**, not tamper-proof: a change cannot be hidden, but someone who holds the secret key could rebuild the chain. That is one of our stated limitations.'],
     img='audit.jpg')

# ============================================================================ PART 11 RELIABILITY
page_break()
h1('Part 11. Reliability and engineering')
step(30, 'Honest errors: take the database offline (live)', True, '1 min', 'Chrome (Administrator) → Risk register',
     show=['Open **Risk register**. Turn the laptop **Wi-Fi off** (or switch off the hotspot).',
           'Press **F5**. The app shows **“Couldn’t load this data — The database is unreachable right now. Please retry.”**',
           'Turn the **Wi-Fi back on**, wait 5 seconds, click **Try again** → the risks are back.'],
     say=['Now I disconnect the database. Watch what the application does.',
          'It tells the truth: the database is unreachable. The old system said “saved successfully” here, kept the data in memory, and lost it.',
          'I reconnect and click Try again. Everything is back; nothing was lost or faked.'],
     explain=['Code: `api/src/ords/client.ts` (line 216) returns “The database could not be reached” instead of pretending. The web app shows the error with a **Try again** button.',
              'The API also has **/health** (is the API running?) and **/ready** (can it reach the database?), used by Docker and monitoring.'],
     img=None)
image(OLD / 'database-outage.png', 4.3)
caption('What the examiner sees when the database is unreachable.')
step(31, 'How we tested and how it deploys', True, '45 s', 'Say it; optionally open VS Code',
     say=['The project has **94 API tests, 21 unit tests and 49 end-to-end browser tests**. They run automatically on GitHub on every change, together with lint, type checks and a security audit of the libraries.',
          'For deployment, the web app and the API each build into a **Docker** image, served over HTTPS behind a reverse proxy, connected to the Oracle database, with health checks and structured logs.'],
     explain=['End-to-end tests drive a real browser: they sign in, add and approve risks, check that self-approval is blocked, and check that the session cookie cannot be read by JavaScript.',
              'CI file: `.github/workflows/ci.yml`.'])

# ============================================================================ PART 12 RESULTS + CLOSE
page_break()
h1('Part 12. Results, limitations, future work and closing')
h2('12.1 Results')
box('SAY', [
    '“We tested the old system and ERMA-GRC on **23 scenarios** with exactly the same stored data.”',
    '“On the 18 problems found in the audit, the old system prevented **4**; ERMA-GRC prevented **all 18**. On 4 further scenarios beyond the audit, ERMA-GRC prevented **3**.”',
], 'E8EEF6', BLUE)
table([
    ['Scenario group', 'Old system', 'ERMA-GRC'],
    ['18 problems from the audit', '4 of 18', '**18 of 18**'],
    ['4 scenarios beyond the audit', '0 of 4', '3 of 4'],
    ['1 boundary scenario (expected to fail)', '0 of 1', '0 of 1'],
], [3.3, 1.6, 1.65])
h2('12.2 Limitations (say them before you are asked)')
box('SAY', [
    '“We also report where ERMA-GRC still falls short. A key risk indicator’s status is calculated by rule in the interface, but a client calling the API directly can still send its own status.”',
    '“And a person holding the secret audit key could rewrite the history. Both are listed as future enhancements.”',
], 'E8EEF6', BLUE)
h2('12.3 Future enhancements')
bullets([
    'Calculate every status on the server (KRIs included).',
    'Store audit checkpoints outside the system, so even the key holder cannot rewrite history.',
    'Move user accounts into Oracle; add single sign-on with the company directory.',
    'Email and in-app alerts for breaches, overdue reviews and pending approvals.',
    'Money-based (quantitative) risk analysis and a mobile-friendly version.',
])
h2('12.4 Closing')
box('SAY', [
    '“To conclude: poor design can make software show false information. ERMA-GRC prevents that through server-side security, maker-checker approvals, a tamper-evident audit trail and honest error messages.”',
    '“Thank you. We are happy to answer your questions.”',
], 'E8EEF6', BLUE)

# ============================================================================ PART 13 Q&A
page_break()
h1('Part 13. Questions and answers')
para('Answer in two or three sentences: the direct answer first, then one supporting fact. Offer to show it: “Shall I show you on screen?” If you do not know: “We have not explored that yet; it would be a good future enhancement.”', italic=True)
qa = [
    ('The project', [
        ('What is ERMA-GRC, in one sentence?', 'A secure risk management web application where every rating, approval and audit entry on screen is real, recorded and checked by the server.'),
        ('What problem does your project solve?', 'GRC software produces evidence that management trusts. We showed that poor design can make that evidence false, and built a system whose design prevents it.'),
        ('What was wrong with the old system?', 'It invented ratings, overwrote approvals, trusted anyone claiming to be an admin, kept an editable audit trail in the browser, and said “saved” when saving failed.'),
        ('What methodology did you follow?', 'Design science: audit the problem, define design rules, build, deploy, test, then report. The build itself ran in five phases.'),
        ('How is this different from commercial GRC tools?', 'Tools like Archer or ServiceNow are expensive and closed. Ours is designed so the evidence it shows can be trusted, and we tested exactly that against the old system.'),
        ('What is the main result?', 'On the 18 problems from the audit, the old system prevented 4 and ERMA-GRC prevented all 18.'),
        ('What are the limitations?', 'A KRI status sent straight to the API is still accepted, and an insider with the audit key could rewrite history. Both are planned fixes.'),
        ('Did you use any AI tools?', 'Answer truthfully: how the team used them, what you did yourselves, and how you checked the results.'),
    ]),
    ('Architecture and technology', [
        ('What are the three tiers?', 'A Next.js web app (shows data), a Node.js API (signs in, checks roles, validates, approves, writes the audit trail) and Oracle Autonomous Database (stores everything).'),
        ('Why three tiers?', 'Separation of concerns: the browser only displays, the server enforces every rule, and the database stores the data. Security only in the browser can be bypassed.'),
        ('Why Oracle Autonomous Database?', 'A managed, patched, secure cloud database with strong integrity (foreign keys and check constraints). ORDS gives REST access with OAuth2, so the app never holds the database password.'),
        ('How does the API connect to Oracle?', 'Through Oracle REST Data Services, with an OAuth2 client ID and secret. Tables refuse requests without a valid token.'),
        ('Why Next.js and React?', 'Fast, component-based pages, and TypeScript from front to back, so type checking catches mistakes early.'),
        ('How big is the database?', '216 tables and 247 foreign keys.'),
    ]),
    ('Risk concepts', [
        ('What is RCSA?', 'Risk and control self-assessment: business units identify their risks, rate them, record the controls and monitor them, in a cycle.'),
        ('How is the risk score calculated?', 'Likelihood 1–5 times impact 1–5, giving 1–25. Low below 7, Moderate 7–11, High 12–15, Critical 16 and above; the bands can be changed in Settings.'),
        ('Inherent versus residual risk?', 'Inherent is before controls; residual is after controls. Residual is rated by a person, not calculated automatically.'),
        ('What is SLE?', 'Single loss expectancy: the money lost if the risk happens once. The assessor enters it; it is never invented.'),
        ('Why “Not rated” instead of a default value?', 'A default number looks like a real assessment and misleads management. “Not rated” tells the truth: nobody has assessed it yet.'),
        ('What is a key risk indicator?', 'A measured number, such as outage hours per month, with an amber and a red threshold. Its status comes from the latest reading and the thresholds.'),
        ('What is risk appetite?', 'The amount of risk the board accepts in each category, set as a tolerance score and compared with the current exposure.'),
        ('What do RTO and RPO mean?', 'RTO is how quickly a service must be restored; RPO is how much data, in hours, the business can afford to lose.'),
    ]),
    ('Security', [
        ('What is maker-checker, and where is it enforced?', 'One person creates a record and a different person approves it. The server checks it: it finds the record’s creator in the audit trail and refuses self-approval.'),
        ('How does the server know who the user is?', 'From a signed session token in an httpOnly cookie, never from anything the browser claims, like a header or a name in the request.'),
        ('How are passwords protected?', 'Hashed with scrypt and a random salt; 12+ characters with letters and numbers; 5 wrong attempts lock the account for 15 minutes.'),
        ('What is CSRF and how do you stop it?', 'Cross-site request forgery: another website trying to send requests with the user’s cookie. The API refuses any change without the X-Requested-With header or from a website not on its allow-list.'),
        ('How does the hash chain detect tampering?', 'Each entry stores an HMAC-SHA-256 of the previous hash plus the entry. Verification recomputes the chain; any edit, insertion or deletion breaks it.'),
        ('What if two approvers click Approve at the same moment?', 'Only one decision is saved; the other gets a conflict error. We tested this.'),
        ('Is it protected against common web attacks?', 'Server-side input validation, an allow-list of tables and columns, blocked path traversal, a CSRF header check, a CORS allow-list, rate limits and httpOnly cookies.'),
    ]),
    ('Reliability, testing and deployment', [
        ('What happens if the database goes down?', 'The app shows a clear error and never pretends a save worked, as we showed live by turning the Wi-Fi off.'),
        ('How did you test the system?', '94 API tests, 21 unit tests and 49 end-to-end browser tests, run automatically on GitHub on every change, plus 23 scenarios comparing the old and the new system.'),
        ('How would you deploy it?', 'Two Docker images, web and API, behind HTTPS on a server, connected to the Oracle database, with health and readiness checks and structured logs.'),
        ('What would you do next?', 'Server-side status for every metric, audit checkpoints outside the system, user accounts in Oracle, single sign-on, email alerts, money-based risk analysis and a mobile-friendly version.'),
    ]),
]
for group, items in qa:
    h2(group, BLUE)
    for q, a in items:
        p = d.add_paragraph(); p.paragraph_format.space_after = Pt(0); p.paragraph_format.keep_with_next = True
        run(p, 'Q. ' + q, bold=True)
        p = d.add_paragraph(); p.paragraph_format.left_indent = Inches(0.25); p.paragraph_format.space_after = Pt(5)
        rich(p, 'A. ' + a)

# ============================================================================ PART 14 CODE MAP
page_break()
h1('Part 14. “Show me the code”')
para('Open these files in VS Code tabs before the demo. **Never open `api\\.env`.**', italic=True)
table([
    ['Examiner asks about', 'File', 'Point at'],
    ['Project structure', 'VS Code Explorer (root)', '`app/` + `components/` web app · `api/` server · `db/` database scripts · `e2e/` tests'],
    ['Passwords', '`api/src/auth/passwords.ts`', '`hashPassword` (scrypt + random salt); `passwordProblem` (12+ chars, letters and numbers)'],
    ['Sessions', '`api/src/auth/session.ts`', 'JWT signed with `jose`, in an httpOnly cookie'],
    ['Roles', '`api/src/auth/permissions.ts`', 'The 5 roles and their permission sets'],
    ['CSRF / origin check', '`api/src/auth/middleware.ts` (≈ line 45)', 'Refuses requests without `X-Requested-With` or from other websites'],
    ['Self-approval block', '`api/src/tables/routes.ts` (≈ line 246)', 'Finds the creator in the audit log; throws “You cannot approve…”'],
    ['Approved records reopen on edit', '`api/src/tables/routes.ts` (≈ line 263)', 'An edit without approval rights sets the status back to SUBMITTED'],
    ['Audit hash chain', '`api/src/audit/log.ts` (lines 54, 187)', '`hashEntry` (HMAC-SHA-256) and `verify()`'],
    ['Risk score and bands', '`lib/risk.ts`', '`scoreOf` (L × I) and `bandOf` (7 / 12 / 16)'],
    ['Database errors', '`api/src/ords/client.ts` (line 216)', 'Returns “The database could not be reached”, never fake success'],
    ['Allowed tables and columns', '`api/src/tables/registry.ts`', '`TABLES`: only listed tables and typed columns are reachable'],
    ['Tests', '`api/test/`, `e2e/`, `.github/workflows/ci.yml`', 'The test suites and the CI pipeline'],
], [1.6, 2.15, 2.8], size=8.5)

# ============================================================================ PART 15 PROBLEMS
h1('Part 15. If something goes wrong')
para('Stay calm. One person fixes the problem while another keeps talking to the examiner.', italic=True)
table([
    ['Problem', 'Fix'],
    ['`/ready` says `"database":"unavailable"`', '1. Check the internet.  2. OCI console: database **Stopped** → **Start** (2–5 min).  3. Run `npm --prefix api run check:db`.'],
    ['College Wi-Fi blocks the Oracle address', 'Switch the laptop to the phone hotspot; click **Try again**.'],
    ['“Email or password is incorrect”', 'Retype from the logins slip. After 5 wrong tries the account locks for 15 minutes: use another account.'],
    ['“Port already in use”', 'Close the old terminals (or restart VS Code); start the two terminals again.'],
    ['A page shows an error', 'Click **Try again**. If it repeats, look at terminal 1 for the message.'],
    ['Laptop or app fails completely', 'Play the backup recording, then explain the architecture and the code.'],
], [2.2, 4.35])
box('CALM WORDS IF SOMETHING BREAKS', [
    '“The cloud database connection dropped. While it reconnects, let me show you the same screen in our recording.”',
    '“Let me show you how this works in the code instead.”',
], 'FBF0EE', RGBColor(0x8B, 0x1A, 0x1A))
h2('If the examiner says “you have 10 minutes”')
para('Do only these steps, in this order: **3** dashboard → **7** add a risk → **8** submit → **12** approve → **13** self-approval blocked → **29** audit trail → **30** database offline → results (12.1).')
h2('If the examiner says “just show us the application”')
para('Give one sentence of the opening talk (“ERMA-GRC is a secure risk management system on Oracle; let me show you”) and start at step 1. Explain the architecture during questions.')

# ============================================================================ PART 16 NUMBERS + CHECKLIST
page_break()
h1('Part 16. Key numbers, terms and the final checklist')
table([
    ['Fact', 'Value'],
    ['Design failures / design principles', '7 / 7'],
    ['Test scenarios', '23'],
    ['Old system vs ERMA-GRC (audit problems)', '4 of 18 vs **18 of 18** (and 3 of 4 beyond the audit)'],
    ['Database', 'Oracle Autonomous Database 23ai · 216 tables · 247 foreign keys'],
    ['Roles', '5: Administrator, Risk Manager, Assessor, Auditor, Viewer'],
    ['Tests', '94 API · 21 unit · 49 end-to-end'],
    ['Risk bands', 'Low 1–6 · Moderate 7–11 · High 12–15 · Critical 16–25'],
    ['Account lockout / session', '5 wrong attempts → 15 minutes · session at most 8 hours'],
    ['Ports', 'Web app 3000 · API 5000'],
], [2.6, 3.95])
table([
    ['Term', 'Meaning'],
    ['GRC', 'Governance, risk and compliance: software that records risks, controls, approvals and audit evidence'],
    ['ERM', 'Enterprise risk management: identifying, rating, controlling and monitoring an organisation’s risks'],
    ['RCSA', 'Risk and control self-assessment: the five-stage cycle in the sidebar'],
    ['Inherent / residual', 'Risk before controls / risk after controls'],
    ['SLE', 'Single loss expectancy: money lost if the risk happens once'],
    ['KRI', 'Key risk indicator: a measured number with amber and red thresholds'],
    ['Maker-checker', 'One person creates, a different person approves'],
    ['Tamper-evident', 'Any change to history is detected (not “tamper-proof”)'],
    ['RTO / RPO', 'Recovery time objective / recovery point objective'],
    ['ORDS', 'Oracle REST Data Services: the REST interface to the Oracle database'],
    ['CSRF', 'Cross-site request forgery: another website sending requests with your cookie'],
], [1.6, 4.95], size=9.5)
h2('The final checklist (morning of the exam)')
bullets([
    '☐  Database **Available** in the OCI console; `check:db` shows three ✓',
    '☐  Terminal 1: API listening on port 5000 · Terminal 2: web app ready on port 3000',
    '☐  **http://localhost:5000/ready** shows `"database":"ok"`',
    '☐  Chrome (Administrator), Chrome Incognito (Assessor), Edge (Risk Manager) all signed in',
    '☐  Practice risks deleted; at least a few risks rated and one submitted',
    '☐  VS Code tabs from Part 14 open; `api\\.env` closed; terminals minimised',
    '☐  Phone hotspot ready; backup recording on the laptop and pen drive',
    '☐  Browser zoom 90%; laptop plugged in; notifications off',
])
p = d.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER; p.paragraph_format.space_before = Pt(12)
run(p, 'Find 7 failures → create 7 rules → build ERMA-GRC → 18 of 18 prevented.', bold=True, color=GREEN)

# ============================================================================ fill in the overview table
rows = [['#', 'Step', 'Type', 'Time', 'Who']]
rows.insert(1, ['—', 'Opening talk (Part 3): greeting, GRC, the problem, objectives, architecture, security', 'CORE', '5–6 min', ''])
for num, title, core, minutes, menu in STEPS:
    rows.append([str(num), title, 'CORE' if core else 'extra', minutes, ''])
rows.append(['—', 'Results, limitations, future work, closing (Part 12)', 'CORE', '2 min', ''])
rows.append(['—', 'Questions (Part 13)', 'CORE', 'as asked', ''])
t = d.add_table(rows=len(rows), cols=5)
t.style = 'Table Grid'
t.alignment = WD_TABLE_ALIGNMENT.CENTER
fixed(t, [0.4, 3.75, 0.65, 0.75, 1.0])
for i, r in enumerate(rows):
    for j, c in enumerate(r):
        cell = t.cell(i, j)
        q = cell.paragraphs[0]; q.paragraph_format.space_after = Pt(0)
        if i == 0:
            run(q, c, bold=True, size=9); shade(cell, 'D9E7DF')
        else:
            run(q, c, size=9, bold=(j == 2 and c == 'CORE'), color=(GREY if c == 'extra' else None))
            if r[2] == 'CORE':
                shade(cell, 'F1F6F3')
no_split(t)
OVERVIEW_ANCHOR._p.addnext(t._tbl)

d.save(OUT)
print('written', OUT)
