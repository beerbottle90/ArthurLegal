# Arthur — Claude Law Firm Assistant

**Version:** v1.12.13 · **Date:** 2026-12-12 · **License:** Proprietary, Non-Commercial (see [LICENSE](LICENSE))
**Target environment:** [Claude.ai Projects](https://claude.ai/projects) (web and Claude Desktop; ArthurMask requires Claude Desktop on Windows, or a Mac with Apple Silicon and macOS 14 or later)

> **Multi-jurisdiction legal assistant package for small-to-mid law firms (0 to 30 staff)**, built on Claude and packaged as a Claude.ai Projects bundle: `SYSTEM_PROMPT.md` + 129 knowledge files + up to 5 MCP connectors + the optional local ArthurMask privacy gate. By tool, Arthur covers **8 countries (Türkiye, Germany case law, France, Italy, Switzerland, Austria, the Netherlands, US federal) and the ECHR**, with decisions of 22 Turkish institutions in full text.
>
> Derived from Anthropic's [claude-for-legal](https://github.com/anthropics/claude-for-legal) reference package.

> ### ⬇ ArthurMask — mask documents on your own computer before Claude sees them
> **[Download the installer (Windows, about 1 GB)](https://github.com/beerbottle90/ArthurLegal/releases/download/arthur-mask/ArthurMask-Kurulum.exe)**. The link downloads directly; no GitHub account needed.
> Double-click the downloaded `ArthurMask-Kurulum.exe`. Step-by-step guide: **[ARTHUR-MASK.md](ARTHUR-MASK.md)** (Türkçe) · English: [ARTHUR-MASK-EN.md](ARTHUR-MASK-EN.md)
> Requires Claude Desktop on Windows, or a Mac with Apple Silicon and macOS 14 or later; it does not work in claude.ai on the web or in the mobile apps.
>
> **Türkçe:** [Kurulum dosyasını indirin](https://github.com/beerbottle90/ArthurLegal/releases/download/arthur-mask/ArthurMask-Kurulum.exe), inen dosyaya çift tıklayın; anlatım [ARTHUR-MASK.md](ARTHUR-MASK.md).

---

## What it does

Produces **pre-review draft output** for the day-to-day production workflow of a
law firm with 0–30 staff and a balanced litigation / advisory practice:

- Client intake + conflict check
- Duty-counsel assignment management (48-hour limit)
- Tax litigation deadline control (30-day critical window)
- NDA GREEN/YELLOW/RED triage
- Termination assessment and employment mediation
- Trademark clearance and patent office oppositions
- Data-subject access request responses + DPIA
- Regulatory monitoring and gap analysis
- Shareholder/board resolution packages, small-cap M&A due diligence
- Energy M&A, project finance, LNG offtake review

Output is **always a draft** and requires **assigned partner / managing partner
approval**. Strict citation discipline is mandatory — every legal proposition
carries its source and retrieval date (`[Legislation MCP — date]`, `[Case Law MCP
— institution — date]`, `UYARI: veri çekilemedi, teyidiniz gerekli: <link>` when a source cannot be retrieved), and unretrieved text is
never presented as retrieved.

Version history and the full v1.0.1 → v1.12.13 progression: [CHANGELOG.md](CHANGELOG.md).

---

## ArthurMask — local privacy gate (new in v1.8.0)

Client documents can now be masked **on the lawyer's own Windows computer** before Claude
sees them. **ArthurMask 1.0.0** is a local app, distributed as a single Windows installer:
**[download ArthurMask-Kurulum.exe](https://github.com/beerbottle90/ArthurLegal/releases/download/arthur-mask/ArthurMask-Kurulum.exe)**
(about 1 GB, direct download, no GitHub account needed). Drop a Word, UYAP UDF, PDF or scanned
document into its local browser interface; names, companies, national ID and tax numbers,
IBANs, addresses, phone numbers, e-mail addresses, birth dates, file numbers, passports and
plates are replaced with labels such as `{{KİŞİ-01}}`. The real values stay in an encrypted
vault per matter. Claude receives only the masked text through Claude Desktop, and its
answer is decoded locally back to real names and opened in Word or UDF, with revisions
applied to the original as tracked changes.

- **Safeguards:** a review screen for uncertain detections; a red line that blocks sending
  defence strategy, settlement limits, special-category data or inside information until
  the lawyer writes a justification; an exit gate that re-scans every response sent to
  Claude against the vault; a log of everything sent and a one-click leak check.
- **Fully offline.** Detection and OCR models ship inside the installer. The only other
  network call is a once-a-day update check that reads the latest version number.
- **Claude Desktop only** (Windows; on a Mac, Apple Silicon and macOS 14 or later). Not supported in claude.ai on the web or in the
  mobile apps: remote connectors there are called from Anthropic's cloud, which cannot reach
  a program on your computer. Open the Arthur Project from Claude Desktop.
- **Pseudonymisation, not anonymisation.** Detection is probabilistic, and professional
  secrecy and data-protection obligations remain with the lawyer.

Setup: [INSTALLATION.md](INSTALLATION.md) Step 5 · user guide: [ARTHUR-MASK-EN.md](ARTHUR-MASK-EN.md)
([Türkçe](ARTHUR-MASK.md)). The system prompt's section 9 tells the assistant how to use the
`arthur_mask_*` tools; `knowledge/references/arthur-mask-rehberi.md` answers setup and
troubleshooting questions.

---

## 16 practice areas

> **New in v1.5.0:** **de-eli MCP** — German legislation, case law and
> parliamentary materials through one endpoint (14 tools: NeuRIS federal statutes,
> the complete decisions of seven federal supreme courts, sixteen state courts via
> Open Legal Data, and Bundestag Drucksachen). Plus the **2026-08 OSS source wave**
> (10 references: US citation verification, PII redaction, GLEIF, SEC EDGAR, UK
> legislation MCP, EUR-Lex Cellar, Japan e-Gov API, France DILA, ECHR HUDOC),
> **eight new jurisdictions** (UAE · Czechia · Georgia · Israel · Central Asia ·
> Romania · Ukraine · Greece — 14 → 22), and **eight new `legal-research` skills**
> (4 → 12).

| Plugin | Scope |
|---|---|
| `commercial-legal` | NDA, MSA, SaaS, vendor agreements; sanctions screening; governing law review |
| `corporate-legal` | M&A, board, due diligence, public-company disclosure |
| `employment-legal` | Employment law, internal investigations, collective bargaining |
| `privacy-legal` | Data protection, DSAR, DPIA, DPA |
| `regulatory-legal` | Regulatory monitoring — energy, capital markets, competition |
| `ip-legal` | Trademark / patent / design, takedown, open-source review |
| `litigation-legal` | Civil procedure + national e-justice portal + case management |
| `tax-legal` | Corporate tax, tax procedure, VAT / excise, revenue rulings, tax chamber case law |
| `administrative-legal` | Three-tier administrative judiciary + regulatory board decisions |
| `energy-finance` | Energy M&A, project finance, JV, LNG offtake |
| `criminal-defense` | Mandatory duty counsel, privately retained defence, victim intervention |
| `firm-operations` | Client intake, conflict check, AML, data protection |
| `advocacy-legal` **(NEW)** | Pleading generation (private-law / public-law / criminal tracks) + clerical assistance |
| `expert-opinion` **(NEW)** | Expert reports + specialist legal opinions; objections to opposing reports |
| `contract-drafting` | Contract generation & redlining: review→apply to document, derive from precedent, version comparison, amendment |
| `legal-research` **(NEW)** | Source layer: Azerbaijani legislation (e-qanun.az WebFetch, in-force status not verified) · academic doctrine (DOAJ, Crossref and OpenAlex by WebFetch) · signed PSA/JOA precedent (ResourceContracts API by WebFetch); none of these has an Arthur tool |

---

## MCP integrations & jurisdictions

| Source | Access | Auth | Coverage |
|---|---|---|---|
| **OpenCaseLaw.ch** (optional) | MCP: `mcp.opencaselaw.ch/sse` | None | Swiss case law: over 1 million federal and cantonal decisions with Fedlex legislation integration (CC0), 42 tools. Optional extra; the primary Swiss route is Arthur's `ch_` tools |
| **CourtListener** | MCP — official server, Anthropic connector directory | OAuth 2.0 (dynamic client registration) | **United States case law** — federal and state opinions, PACER dockets, citation network, oral arguments, and **citation verification** (fabricated-citation defence). Operated by Free Law Project. See `courtlistener-rehberi.md` |
| **Arthur MCP** | MCP: `arthurlegal-mcp.fly.dev/mcp` | None | **Türkiye plus seven countries, the ECHR and the Turkish land registry behind one connector.** 🇹🇷 Türkiye (`tr_`, 26 tools): Yargıtay, Danıştay, regional and local courts, KYB, Constitutional Court, Uyuşmazlık Mahkemesi, 12 legislation types with article tree and gerekçe, Official Gazette, eight regulators (Rekabet, EPDK, SPK, BDDK, KVKK, BTK, GİB, Sigorta Tahkim) and a semantic archive of regulator decisions (current count: `status` → `local_index`) · 🇩🇪 Germany, federal and state case law (`de_`) · 🇫🇷 France, codes and Constitutional Council (`fr_`) · 🇮🇹 Italy, legislation full text (`it_`) · 🇨🇭 Switzerland, official Fedlex article text and court decisions (`ch_`, 6 tools) · 🇦🇹 Austria, RIS legislation and case law (`at_`, 5 tools) · 🇳🇱 Netherlands, wetten.overheid.nl legislation and rechtspraak.nl case law (`nl_`, 4 tools) · 🇺🇸 United States, federal legislation full text (`us_`) · ECHR (`echr_`) · Ireland, GLEIF, legal scholarship and ResourceContracts have no Arthur tool since 11.12.2026 and come by WebFetch (`irlanda-hukuku-rehberi.md`, `gleif-rehberi.md`, `lex-scholar-rehberi.md`, `resourcecontracts-rehberi.md`) · 🇹🇷 land registry: live parcels from TKGM Parsel Sorgu with parcel report, scaled sketch and legal-basis bridge (`tkgm_`, 17 tools) |
| **TR Legal MCP** (optional) | MCP — `yargi-mcp-pro-production.up.railway.app/mcp` | OAuth (WorkOS) | Only for what the Turkish backend deliberately omits: ECHR, KİK, Sayıştay, Reklam Kurulu, KDK, TBB, HSK. Paid server by [saidsurucu](https://github.com/saidsurucu) |
| **Official sanctions lists** | WebFetch — OFAC SDN, EU consolidated list, UK OFSI, UN consolidated list | None | Client sanctions screening (`yaptirim-tarama-rehberi.md`) |
| **Fedlex** (optional) | MCP: Anthropic connector directory *(the primary route is Arthur's `ch_get_article`; `fedlex.admin.ch` returns no text to WebFetch)* | None | **Swiss federal legislation**: article text, full statute text, amendment history, title search |

**Jurisdictions reached via WebFetch** (no additional connector required):
🇺🇸 US *(federal legislation — GovInfo; case law is via the CourtListener MCP above)* · ECHR · 🇫🇷 FR · 🇮🇹 IT · 🇷🇺 RU *(sanctions / KYC only)* · 🇨🇳 CN · 🇷🇸 RS · 🇦🇿 AZ *(case law + English-language sources; legislation by e-qanun.az WebFetch, in-force status not verified)*. UK, EU/CJEU and Japanese legislation have no Arthur tool and come by WebFetch from legislation.gov.uk, CELLAR and e-Gov; German statutes come from gesetze-im-internet.de, with dejure.org as the fallback; Irish statutes from irishstatutebook.ie.

**Reference guides** cover 26 national jurisdictions (🇹🇷 TR · 🇨🇭 CH · 🇺🇸 US · 🇦🇿 AZ · 🇬🇧 UK · 🇩🇪 DE · 🇫🇷 FR · 🇮🇹 IT · 🇯🇵 JP · 🇷🇺 RU · 🇨🇳 CN · 🇷🇸 RS · 🇦🇪 AE · 🇨🇿 CZ · 🇬🇪 GE · 🇮🇱 IL · Central Asia (🇰🇿 KZ and 🇺🇿 UZ, one guide) · 🇷🇴 RO · 🇺🇦 UA · 🇬🇷 GR · 🇳🇱 NL · 🇵🇱 PL · 🇦🇹 AT · 🇮🇪 IE · 🇫🇮 FI · 🇪🇸 ES) and 2 supranational legal orders (🇪🇺 EU/CJEU · ECHR); only the tool coverage above is reached by Arthur tools, the rest by the path each guide describes.

**Coverage depth is not uniform**, and the package says so rather than papering
over it. Türkiye has the deepest coverage (inside Arthur MCP under `tr_`: courts, legislation, Official Gazette, eight regulators and a semantic archive, plus the largest share of the reference layer); Switzerland, the
United States follow with primary-source MCP access; the WebFetch
jurisdictions provide legislation and, where available, case law. When scope
narrows, the assistant states it in the output.

> **Arthur MCP is auth-free** — anyone with the URL can call every tool, so
> no client name, matter number or confidential draft goes into a query. Every
> tool carries its jurisdiction as a prefix, so a question about one country is
> never answered from another country's source. The `status` tool reports each
> jurisdiction's index size and `index_coverage`: a statute outside that range is
> not found, and the search returns its nearest neighbour rather than saying so.
> Installing it is **optional** — without it the package still works and the
> assistant notes the narrowed scope. Setup: [INSTALLATION.md](INSTALLATION.md)
> Step 4 (jurisdiction connectors: Step 4a).
>
> ⚠️ **Professional secrecy:** all three are **public** search tools — never send a
> client name, a matter summary or a confidential draft; queries must be framed as
> abstract legal concepts.

---

## Installation — 8 steps

English guide → [INSTALLATION.md](INSTALLATION.md)
Turkish guide → [KURULUM.md](KURULUM.md)

**Summary:**
1. Claude.ai → Projects → New Project
2. `SYSTEM_PROMPT.md` → Custom Instructions
3. `knowledge/` folder → Upload Files
4. Add the Arthur MCP connector (Türkiye under `tr_` plus seven countries and the ECHR, no auth, Step 4); then, per client portfolio, CourtListener · Fedlex · OpenCaseLaw.ch (Step 4a) and, only if ECHR/KİK/Sayıştay work is needed, TR Legal MCP (Step 4b)
5. ArthurMask on Windows with Claude Desktop (recommended, optional — Step 5)
6. Sanctions screening: no key or connector needed, official lists (Step 6)
7. Run `/firm-operations:cold-start-interview`
8. Run the practice-area cold-starts

---

## First-use examples

```text
/firm-operations:new-client-intake
```
→ Triggers intake + conflict + AML + data protection + fee + power-of-attorney chain.

```text
/firm-operations:conflict-check
[client + opposing party details]
```
→ Bar act and professional-conduct rules applied: ⛔ DECLINE / 🟠 REVIEW / ✓ CLEAR.

```text
/criminal-defense:cmk-gorev-atama
[bar association assignment message]
```
→ 48-hour workflow, right to silence, duty-counsel fee schedule.

```text
/tax-legal:tax-litigation-prep
[tax assessment notice]
```
→ **30-day deadline critical check**, settlement vs. litigation matrix.

```text
/privacy-legal:dsar-response
[data-subject request]
```
→ 30-day response clock, response template, registry compliance.

```text
/regulatory-legal:reg-feed-watcher
```
→ Weekly regulatory change digest.

To see all commands, type just `/<plugin>:` — the assistant will list that
plugin's full skill set.

---

## Package contents

```
ArthurLegal-Law-Firm-v1.12.13-Public-Release/
├── INSTALLATION.md         ← English installation guide
├── KURULUM.md              ← Turkish installation guide
├── ARTHUR-MASK.md          ← ArthurMask user guide (Turkish)
├── ARTHUR-MASK-EN.md       ← ArthurMask user guide (English)
├── SYSTEM_PROMPT.md        ← Claude.ai Custom Instructions text
├── README.md               ← This file
├── CHANGELOG.md            ← Release notes
├── VERSION.md              ← Version
├── ATTRIBUTION.md          ← Attribution
├── LICENSE                 ← Proprietary — Non-Commercial
└── knowledge/
    ├── firm-profile.md     ← Firm profile template (ships with [DOLDUR] placeholders)
    ├── profiles/           ← 10 practice-area profiles (incl. legal-research)
    ├── skills/             ← 16 consolidated skill files
    ├── agents/             ← 7 automation agent definitions
    └── references/         ← 95 references: legislation + international jurisdictions + MCP guides + ArthurMask
```

> **Note on language:** the knowledge layer and `SYSTEM_PROMPT.md` are written in
> Turkish, and the assistant's default working language is Turkish. The
> jurisdictional reach is multi-jurisdictional; the interface language is not yet.

---

## Limitations

- **This is not legal advice.** All output is a draft for **managing partner** review.
- **Professional responsibility rests with the attorney**; nothing may be filed with a court or sent to a client without a signed document from a bar-registered attorney.
- **Legislation and case law change** — verify manually against the official sources before any critical decision.
- **Conflict check is automated** but the nuances of the bar act's conflict rules require **human judgment**.
- **Tool calls are cancelled at 100 seconds** and a cancelled call returns nothing. If scope narrowed, the assistant says so; partial research is never presented as complete.
- **Doctrine and contract precedent are secondary / comparative** — they cannot carry a pleading on their own. Only DOAJ lists peer-reviewed journals; Crossref and OpenAlex records are not presented as peer-reviewed, and US law reviews are student-edited.
- **In-force status of Azerbaijani legislation** is not verified (e-qanun.az by WebFetch, no Arthur tool); a repealed act (`Ləğv olunmuş`) can never be relied on.
- **ArthurMask pseudonymises; it does not anonymise.** Detection is probabilistic; dates and amounts are deliberately left unmasked; images, handwriting, signatures, stamps and QR codes in scans are not masked. It works only with Claude Desktop (Windows, or a Mac with Apple Silicon and macOS 14 or later).
- **Family / inheritance and specialist maritime law are out of scope** — referral to another specialist is recommended.

---

## Personal data notice

The public release of this package contains **no real personal, company or client
data**. All such fields are marked with `[DOLDUR]` placeholders. The example firm
(`Arthur Hukuk Bürosu`) is entirely fictional.

⚠️ **Professional secrecy reminder:** when adapting the package to your own firm,
do not write real client information into the knowledge files. Keep matter folders
**isolated across matters**. To give Claude a client document, mask it first with ArthurMask
(Claude Desktop on Windows, or a Mac with Apple Silicon and macOS 14 or later) — see [ARTHUR-MASK-EN.md](ARTHUR-MASK-EN.md).

---

## Attribution

- **Author** (content & code generation): Claude (Anthropic) — Sonnet 4.6
- **Designer** (project design & domain expertise): Ertuğ Demir
- **Knowledge base**: Anthropic — [claude-for-legal](https://github.com/anthropics/claude-for-legal) (Apache 2.0)

For details → [ATTRIBUTION.md](ATTRIBUTION.md)

---

## License

This package **as a whole** is governed by the ArthurLegal Proprietary
Non-Commercial License — see [LICENSE](LICENSE). **Commercial use is prohibited.**
Use by in-house counsel, by law firm employees, and personal use by a natural
person — together with modifications made by or commissioned for such permitted
use — are not commercial use. All rights reserved.

The third-party knowledge base from which this package is derived (Anthropic
`claude-for-legal`) is licensed under the **Apache License 2.0**. Its license and
attribution notice are retained in
[LICENSE-APACHE-2.0-THIRD-PARTY.txt](LICENSE-APACHE-2.0-THIRD-PARTY.txt) and must
not be removed. In case of conflict, Apache 2.0 governs those components.
