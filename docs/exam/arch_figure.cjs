// Three-tier architecture diagram for the exam write-up. node docs/exam/arch_figure.cjs
const { chromium } = require('playwright'); const fs = require('fs'); const path = require('path')
const W = 620, FONT = "'Carlito','Calibri','Liberation Sans',sans-serif"
const box = (y, h, title, sub, items, fill) => {
  let s = `<rect x="40" y="${y}" width="${W - 80}" height="${h}" rx="6" fill="${fill}" stroke="#1d3b2f" stroke-width="1.2"/>`
  s += `<text x="58" y="${y + 22}" font-size="15" font-weight="700" fill="#0e3b2a">${title}</text>`
  s += `<text x="${W - 58}" y="${y + 22}" font-size="12" text-anchor="end" fill="#444">${sub}</text>`
  items.forEach((it, i) => {
    const cols = items.length, cw = (W - 116) / cols, x = 58 + i * cw
    s += `<rect x="${x}" y="${y + 34}" width="${cw - 8}" height="${h - 44}" rx="4" fill="white" stroke="#9db5a8" stroke-width="0.8"/>`
    it.split('\n').forEach((ln, k) => { s += `<text x="${x + (cw - 8) / 2}" y="${y + 54 + k * 16}" font-size="12" text-anchor="middle" fill="#111">${ln}</text>` })
  })
  return s
}
const arrow = (y1, y2, label) => `<line x1="${W/2}" y1="${y1}" x2="${W/2}" y2="${y2 - 4}" stroke="#1d3b2f" stroke-width="1.4" marker-end="url(#a)"/><text x="${W/2 + 12}" y="${(y1 + y2) / 2 + 4}" font-size="12" fill="#333" font-style="italic">${label}</text>`
let s = ''
s += `<rect x="${W/2 - 90}" y="6" width="180" height="32" rx="16" fill="#f3f3f3" stroke="#555"/><text x="${W/2}" y="27" font-size="14" text-anchor="middle" font-weight="700">User's web browser</text>`
s += arrow(38, 66, 'HTTPS')
s += box(66, 106, 'Presentation tier', 'Next.js · React · TypeScript · Tailwind  (port 3000)', ['Dashboard\nHeatmaps · KRIs\nReports', 'RCSA lifecycle\nCycles · Register\nAssessment · Controls', 'Controls & policy\nLibrary · Appetite\nApprovals · Policies', 'Enterprise risk\nVendors · Incidents\nBCP · Scenarios'], '#eaf3ee')
s += arrow(172, 204, 'httpOnly session cookie + CSRF header (JSON over HTTPS)')
s += box(204, 106, 'Application tier', 'Node.js 22 · Express 5 · zod  (port 5000)', ['Sign-in\nscrypt hashes\nlockout · JWT', 'Role-based access\n5 roles\nserver-enforced', 'Validation &\nworkflow\nmaker-checker', 'Audit trail\nHMAC-SHA-256\nhash chain'], '#e7eef6')
s += arrow(310, 342, 'OAuth2 client credentials · ORDS REST')
s += box(342, 92, 'Data tier', 'Oracle Autonomous Database (23ai) via ORDS', ['Risk register,\nassessments, controls', 'KRIs, approvals,\nappetite, policies', '216 tables ·\n247 foreign keys'], '#f6f1e6')
const H = 442
const svg = `<svg xmlns="http://www.w3.org/2000/svg" width="${W}" height="${H}" viewBox="0 0 ${W} ${H}" font-family="${FONT}"><defs><marker id="a" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto"><path d="M0,1 L10,5 L0,9 z" fill="#1d3b2f"/></marker></defs><rect width="100%" height="100%" fill="white"/>${s}</svg>`
;(async () => { const b = await chromium.launch(); const p = await b.newPage({ deviceScaleFactor: 4 })
  await p.setViewportSize({ width: W + 20, height: H + 20 }); await p.setContent(`<body style="margin:0;padding:10px;background:white">${svg}</body>`)
  await p.locator('svg').screenshot({ path: path.join(__dirname, 'architecture.png') }); await b.close(); console.log('ok') })()
