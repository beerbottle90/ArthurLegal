# Arthur Law Firm Assistant — Installation Guide

**Version:** 1.12.16 | **Updated:** 2026-12-24

---

## Requirements

| Requirement | Details |
|---|---|
| Claude.ai account | Pro or Team plan (required for Projects feature) |
| Arthur MCP | `https://arthurlegal-mcp.fly.dev/mcp`: one connector, Türkiye plus eight countries and the ECtHR + land registry, no auth (Step 4) |
| TR Legal MCP | yargi-mcp-pro connector — only for ECHR, KİK, Sayıştay, Reklam Kurulu, KDK, TBB, HSK (optional — Step 4b) |
| ArthurMask | Local privacy gate that masks documents on your computer; Windows 10/11 64-bit + Claude Desktop (recommended, optional — Step 5) |

---

## Step 1 — Create a Claude.ai Project

1. Go to [claude.ai](https://claude.ai) → **Projects** → **New Project**
2. Name the project (e.g. "Law Firm Assistant")

---

## Step 2 — Load the System Prompt

1. Project → **Customize** → **Custom Instructions**
2. Copy the **entire contents** of `SYSTEM_PROMPT.md` and paste it
3. Click **Save**

---

## Step 3 — Upload Knowledge Files

Project → **Add Content** → **Upload Files**

Upload files in the following order:

### First — Core firm profile (required)
```
knowledge/firm-profile.md
```

### Practice area profiles
```
knowledge/profiles/administrative-litigation.md
knowledge/profiles/commercial-advisory.md
knowledge/profiles/corporate-advisory.md
knowledge/profiles/criminal-defense.md
knowledge/profiles/dispute-litigation.md
knowledge/profiles/employment-advisory.md
knowledge/profiles/firm-operations.md
knowledge/profiles/ip-advisory.md
knowledge/profiles/tax-litigation.md
knowledge/profiles/legal-research.md          <- source layer (v1.4.0)
```

### Skill files (all plugins)
```
knowledge/skills/administrative-legal__skills.md
knowledge/skills/advocacy-legal__skills.md
knowledge/skills/contract-drafting__skills.md
knowledge/skills/expert-opinion__skills.md
knowledge/skills/legal-research__skills.md          <- source layer (v1.4.0)
knowledge/skills/commercial-legal__skills.md
knowledge/skills/corporate-legal__skills.md
knowledge/skills/criminal-defense__skills.md
knowledge/skills/employment-legal__skills.md
knowledge/skills/energy-finance__skills.md
knowledge/skills/firm-operations__skills.md
knowledge/skills/ip-legal__skills.md
knowledge/skills/litigation-legal__skills.md
knowledge/skills/privacy-legal__skills.md
knowledge/skills/regulatory-legal__skills.md
knowledge/skills/tax-legal__skills.md
```

### Agent definitions (optional — for scheduled/automated tasks)
```
knowledge/agents/commercial-legal__deal-debrief.md
knowledge/agents/commercial-legal__playbook-monitor.md
knowledge/agents/commercial-legal__renewal-watcher.md
knowledge/agents/corporate-legal__dataroom-watcher.md
knowledge/agents/employment-legal__leave-tracker.md
knowledge/agents/ip-legal__ip-renewal-watcher.md
knowledge/agents/regulatory-legal__reg-change-monitor.md
```

### Reference guides (select based on your practice needs)

**Core Turkish law references (recommended):**
```
knowledge/references/kanun-kisaltmalar.md
knowledge/references/hmk-rehberi.md
knowledge/references/iyuk-rehberi.md
knowledge/references/uyap-rehberi.md
knowledge/references/idari-yargi-yapisi-rehberi.md
knowledge/references/mevzuat-mcp-rehberi.md
knowledge/references/yargi-mcp-rehberi.md
knowledge/references/kvkk-m11-cevap-sablonu.md
knowledge/references/conflict-check-rehberi.md
knowledge/references/masak-kimlik-tespit-rehberi.md
knowledge/references/mesleki-sir-rehberi.md
knowledge/references/karsilastirmali-hukuk-rehberi.md
```

**Source-layer MCP guides (v1.4.0 — Arthur MCP, Step 4):**
```
knowledge/references/lex-scholar-rehberi.md         <- legal scholarship + DergiPark (SECONDARY)
knowledge/references/resourcecontracts-rehberi.md   <- signed PSA/JOA precedent (BENCHMARK)
```

**ArthurMask (v1.8.0 — recommended if you set up Step 5):**
```
knowledge/references/arthur-mask-rehberi.md        <- local masking, tool rules, troubleshooting
```

**Sector-specific references:**
```
knowledge/references/epdk-rehberi.md          ← Energy sector
knowledge/references/smk-rehberi.md           ← IP / industrial property
knowledge/references/turkpatent-rehberi.md    ← Trademark / patent
knowledge/references/istac-rehberi.md         ← Arbitration (ISTAC)
knowledge/references/transfer-pricing-rehberi.md ← Transfer pricing
knowledge/references/damga-vergisi-rehberi.md ← Stamp duty
knowledge/references/isg-dava-rehberi.md      ← Occupational safety litigation
knowledge/references/seveso-buyuk-kaza-rehberi.md ← Major industrial accidents
```

**International jurisdictions (select based on client portfolio):**
```
knowledge/references/us-legislation-rehberi.md
knowledge/references/courtlistener-rehberi.md
knowledge/references/germany-legislation-rehberi.md
knowledge/references/france-legislation-rehberi.md
knowledge/references/italy-legislation-rehberi.md
knowledge/references/switzerland-caselaw-rehberi.md
knowledge/references/karsilastirmali-hukuk-rehberi.md
```

> **⚠️ Note:** Be mindful of Claude.ai Projects knowledge file limits. Start with core references and add more as needed.

---

## Step 4 — Connect Arthur MCP (Türkiye plus eight countries and the ECtHR, one endpoint)

Project → **Customize** → **Connectors** → **+ Add custom connector**

| | |
|---|---|
| **Name** | `arthurlegal` |
| **URL** | `https://arthurlegal-mcp.fly.dev/mcp` |
| **Auth** | **None** |

One endpoint. Türkiye is inside this connector under the `tr_`
prefix (26 tools) and the Turkish land registry under `tkgm_` (17 tools) — no separate Turkish-law or
land-registry connector is needed. The first live land-registry query in a chat shows a one-time consent card;
see `knowledge/references/tapu-kadastro-rehberi.md`.

| Prefix | Coverage |
|---|---|
| `tr_` | 🇹🇷 Türkiye: Yargıtay, Danıştay, regional and local courts, KYB (Bedesten) · Constitutional Court · Uyuşmazlık Mahkemesi · 12 legislation types with article tree and gerekçe · Official Gazette · 8 regulators (Rekabet, EPDK, SPK, BDDK, KVKK, BTK, GİB, Sigorta Tahkim) · a semantic archive of regulator decisions (current count: `status` → `local_index`) (26 tools) |
| `fr_` | 🇫🇷 France: Légifrance code articles and Constitutional Council decisions (no ordinary court decisions) |
| `it_` | 🇮🇹 Italy: Normattiva legislation full text (case law as links only) |
| `us_` | 🇺🇸 United States: U.S. Code and Federal Register full text (no CFR tool: GovInfo link service by WebFetch; no case law) |
| `ch_` | 🇨🇭 Switzerland: official Fedlex article text (version in force today), search in article text, federal and cantonal court decisions (OpenCaseLaw open data, with the court's own link) (6 tools) |
| `at_` | 🇦🇹 Austria: RIS legislation (version in force today, official provision text) and OGH, VwGH, VfGH case law (5 tools) |
| `nl_` | 🇳🇱 Netherlands: wetten.overheid.nl legislation text search and official article text, rechtspraak.nl case law (4 tools) |
| `uk_` | 🇬🇧 United Kingdom: legislation.gov.uk text search and official provision text, Supreme Court and tribunal decisions (5 tools) |
| `echr_` | ECtHR: search and full text of original HUDOC judgments (2 tools) |
| `de_` | 🇩🇪 Germany: federal court case law (BVerfG/BGH/BAG/BFH/BVerwG; NeuRIS, `de_case_search`), state courts (`de_oldp_*`); no Arthur tool for Bundestag papers or statutes: gesetze-im-internet.de, with dejure.org as the fallback, by WebFetch (`germany-legislation-rehberi.md`) |
| none | 🌍 Legal scholarship: no Arthur tool; DOAJ, Crossref, OpenAlex by WebFetch (`lex-scholar-rehberi.md`) |
| none | 🌍 Signed PSA/JOA contract precedent: no Arthur tool; api.resourcecontracts.org by WebFetch (`resourcecontracts-rehberi.md`) |
| none | 🌍 Legal-entity identity and group structure (LEI): no Arthur tool; api.gleif.org by WebFetch (`gleif-rehberi.md`) |
| `tkgm_` | 🇹🇷 Land registry and cadastre — live parcels from TKGM Parsel Sorgu (block/parcel, coordinates, place names), parcel report, scaled sketch, legal-basis bridge; at most 30 requests a minute, one consent card per chat |

The EU and other countries have no Arthur source (17.12.2026): the user supplies the text, and without it the answer carries the UYARI line.

> ⚠️ **Prefixes are mandatory.** The same tool name can exist for more than one country
> across the underlying servers; call tools by their prefixed names: `tr_ictihat_ara`, `de_case_search`.

> ⚠️ **No authentication.** Anyone with the URL can call every tool. They search public
> sources only; never send a client name, matter number or confidential draft
> (Av. K. m. 36 — see `mesleki-sir-rehberi.md`).

**Verify coverage yourself.** The `status` tool reports each jurisdiction's index size,
`index_coverage` and whether semantic search is live; the Türkiye row shows how many
documents each regulator has indexed.

**Test:**
```
"TBK m. 6"                                   → tr_mevzuat_ara + tr_mevzuat_madde_getir
"Yargıtay 9. HD iş kazası"                   → tr_ictihat_ara(chamber="H9")
"EPDK lisanssız üretim kararları"            → tr_kurum_karari_ara(kurum="epdk")
```

**Source:** `github.com/beerbottle90/arthurlegal-mcp` (Turkish backend: `github.com/beerbottle90/arthurlegal-mcp/tree/master/arthur-tr-hukuk-mcp`) — hosted on Fly.io,
indexes baked into the image, semantic search via Voyage AI (`voyage-4-lite`).

> **Connect directly, without the package.** The same endpoint works on its own in any MCP client
> (Streamable HTTP, no auth):
> - **Claude (claude.ai / Claude Desktop):** Settings → Connectors → Add custom connector, URL `https://arthurlegal-mcp.fly.dev/mcp`
> - **Claude Code:** `claude mcp add --transport http arthurlegal https://arthurlegal-mcp.fly.dev/mcp`
> - **Clients with a JSON config such as Cursor or VS Code:** `{"mcpServers": {"arthurlegal": {"url": "https://arthurlegal-mcp.fly.dev/mcp"}}}`
> - **Clients that only launch local (stdio) servers:** use `npx -y mcp-remote https://arthurlegal-mcp.fly.dev/mcp` as the command
>
> Once connected, call the `status` tool. Details: [github.com/beerbottle90/arthurlegal-mcp](https://github.com/beerbottle90/arthurlegal-mcp#use-it-directly)

> **Without it** the package still works: these thirteen jurisdictions fall back to WebFetch
> (no Turkish case-law search; AZ in-force status **unverified**); scholarship and contract
> precedent come by WebFetch in any case (`lex-scholar-rehberi.md`, `resourcecontracts-rehberi.md`), and the assistant says so in its output.

---

## Step 4a — Jurisdiction connectors (optional)

Add these where your client portfolio touches the jurisdiction.

**From the Anthropic connector directory** (no custom connector needed —
**Customize → Connectors → Browse Connectors** → select → **Add**):

| Connector | Auth | Coverage |
|---|---|---|
| **CourtListener** | OAuth 2.0 (dynamic client registration — no pre-registration, no API key) | **US case law** — federal and state opinions, PACER dockets, citation network, oral arguments, and **citation verification** (Free Law Project) |
| **Fedlex** | None | **Swiss federal legislation**: article text, full statute text, amendment history. Optional extra; the primary route is Arthur's `ch_` tools (Step 4) |

**As custom connectors** (**+ Add custom connector** → *Name* + *URL*):

| Connector | URL | Auth | Coverage |
|---|---|---|---|
| `OpenCaseLaw.ch` | `https://mcp.opencaselaw.ch/sse` | None | Swiss case law: over 1 million federal and cantonal decisions (42 tools, CC0); optional extra for the citation network and appeal chain, decision search and text are also in Arthur's `ch_` tools |

> ⚠️ **Citation verification is mandatory.** Before citing any US decision, verify
> it in CourtListener — does the case exist, is the citation correct, has it been
> overruled? An unverified decision is marked `UYARI: veri çekilemedi, teyidiniz gerekli: <link>` and
> never `[CourtListener]`. Every US citation that goes into a pleading passes this
> check. See `courtlistener-rehberi.md`.

> Without these connectors, Swiss article text still comes from Fedlex through Arthur's `ch_get_article` tool (Step 4);
> `fedlex.admin.ch` pages return no text to WebFetch, so if the tool does not answer, the UYARI line is written. See `switzerland-caselaw-rehberi.md`.

**Jurisdictions needing no connector** (automatic via WebFetch / direct API):
🇺🇸 US legislation (GovInfo — free API key) · ECHR · 🇩🇪 DE · 🇫🇷 FR · 🇮🇹 IT

The EU and other countries have no Arthur source (17.12.2026): the user supplies the text, and without it the answer carries the UYARI line. Germany has `de_` tools for case law (Step 4); statute text comes from gesetze-im-internet.de, with dejure.org as the fallback.

---

## Step 4b — TR Legal MCP (optional: ECHR, KİK, Sayıştay, Reklam Kurulu, KDK, TBB, HSK)

The Turkish backend of Arthur MCP deliberately does not carry these sources, because
their official endpoints do not answer reliably or they are out of scope: **KİK** (the signed
EKAP v2 API returns 500), **Sayıştay** (its WAF answers 418 to every query), **TÜRKPATENT**
(no decision database; the portal is reCAPTCHA-gated), **İSTAÇ** (site unreachable), **ECHR**,
**Reklam Kurulu**, **KDK**, **TBB**, **HSK**. If your matters need them, add saidsurucu's
paid **yargi-mcp-pro** server as a second connector:

1. Project → **Customize** → **Connectors** → **Add MCP Server**
2. **URL:** `https://yargi-mcp-pro-production.up.railway.app/mcp` — **Auth:** OAuth 2.0 (WorkOS)

The assistant uses it only for those sources (`aihm_ictihat_ara`,
`kurum_karari_ara(kurum="kik" | "sayistay" | "reklam" | "kdk" | "tbb" | "hsk")`); legislation,
case law and the other regulators go through the `tr_` tools first. Without it those sources
are fetched over WebFetch or reported as "not retrieved" — a source that does not work is
never presented as working.

---

## Step 5 — ArthurMask (recommended, optional: mask documents on your own computer)

ArthurMask masks client documents **on your own computer** before Claude sees them: names,
companies, national ID and tax numbers, IBANs, addresses, phone numbers, e-mail addresses and
file numbers become labels such as `{{KİŞİ-01}}` or `{{ŞİRKET-02}}`, and the real values stay in
an encrypted vault on your computer. Claude receives only the masked text; its answer is turned
back into real names locally and opened in Word or as a UDF file. The app works offline.

> ⚠️ **Claude Desktop only** (Windows; on a Mac, Apple Silicon and macOS 14 or later). It does not work in claude.ai on the web or in the
> mobile apps: remote connectors on claude.ai are called from Anthropic's cloud, which cannot
> reach a program on your computer. Open your Arthur Project from Claude Desktop; Projects
> are shared between web and desktop.

**Requirements:** Windows 10 or 11 (64-bit), or a Mac with Apple Silicon and macOS 14 or later · [Claude Desktop](https://claude.ai/download) ·
about 4 GB free disk · 8 GB RAM recommended.

1. **Download.** **[⬇ Click here to download the ArthurMask installer](https://github.com/beerbottle90/ArthurLegal/releases/download/arthur-mask/ArthurMask-Kurulum.exe)** (Windows, about 1 GB).
   No GitHub account or GitHub knowledge is needed: the link downloads `ArthurMask-Kurulum.exe` straight into
   your **Downloads** folder. Depending on your connection this can take a few minutes. If the browser asks
   whether to keep the file, choose **Keep**. When the download finishes, double-click the file in Downloads.
2. **Run it.** The installer is not code-signed; if SmartScreen says **"Windows protected your
   PC"** (Turkish: "Windows bilgisayarınızı korudu"), choose **More info** → **Run anyway**.
   Antivirus software may scan the file for a while.
3. **Install.** No administrator rights (`%LOCALAPPDATA%\Programs\ArthurMask`). The installer
   registers the `arthur-mask` connector in Claude Desktop's configuration and keeps a backup of
   the previous configuration file.
4. **Restart Claude Desktop:** quit **completely**, including the system tray icon, and reopen.
5. **Verify:** Claude Desktop → **Settings → Developer** lists `arthur-mask` as running; the
   tools menu in a chat shows the ArthurMask tools.
6. **Store the recovery key:** ArthurMask → **Kurtarma anahtarı** → print it or store it
   safely → **Sakladım**. Never type the key into Claude.

**Test:** drop a sample document into ArthurMask, approve the review, and paste the command it
shows (`ArthurMask'teki belge-1'i incele`) into the Arthur Project chat in Claude Desktop.
Do not also attach the original document.

Everyday use, red line, leak check and troubleshooting: [ARTHUR-MASK-EN.md](ARTHUR-MASK-EN.md).

> **Without it** the package works as before. When identifiable personal data is pasted into a
> chat, the assistant adds one short, non-blocking reminder per conversation. ArthurMask
> pseudonymises; it does not anonymise, and data protection and professional secrecy
> obligations remain with the lawyer.

---

## Step 6 — Sanctions screening (no setup needed)

Sanctions screening and KYC use the official lists: OFAC SDN, the EU consolidated list, UK OFSI and the UN
consolidated list; in Türkiye, asset-freezing decisions under Laws No. 6415 and 7262. The lists are fetched with
WebFetch; no API key, environment variable or extra connector is needed. Workflow:
`knowledge/references/yaptirim-tarama-rehberi.md` and `/firm-operations:sanctions-check`.

---

## Step 7 — Complete the Firm Profile

In your first conversation, run:

```
/firm-operations:cold-start-interview
```

This takes ~20-30 minutes and interactively fills in the `[DOLDUR]` fields in `knowledge/firm-profile.md`. **Run this before any other plugin** — all plugins read from this profile.

---

## Step 8 — Run Practice Area Cold-Starts

For each active practice area:

```
/commercial-legal:cold-start-interview
/corporate-legal:cold-start-interview
/litigation-legal:cold-start-interview
/employment-legal:cold-start-interview
/tax-legal:cold-start-interview
/administrative-legal:cold-start-interview
/ip-legal:cold-start-interview
/criminal-defense:cold-start-interview
/privacy-legal:cold-start-interview
/regulatory-legal:cold-start-interview
```

You can skip cold-starts for practice areas you don't use.

---

## Core Commands

| Command | Function |
|---|---|
| `/firm-operations:new-client-intake` | New client intake workflow |
| `/firm-operations:conflict-check` | Conflict of interest check |
| `/firm-operations:masak-kontrol` → `sanctions-check` → `kvkk-aydinlatma` → `fee-agreement` → `vekalet-sablon` → `matter-open` | Next steps of the new-client chain (the intake output lists the order) |
| `/firm-operations:monthly-billing` | Monthly fees and collections |
| `/commercial-legal:nda-review` | NDA review |
| `/litigation-legal:case-intake` | Open a new litigation file |
| `/criminal-defense:cmk-gorev-atama` | CMK assignment management |
| `/<plugin>:cold-start-interview` | Configure a plugin profile |

To list all available commands for a plugin:
```
/<plugin>:
```
(Leave blank — the assistant will list all skills for that plugin)

---

## FAQ

**Q: Do I have to fill in all `[DOLDUR]` fields right now?**
A: No. When the assistant encounters `[DOLDUR]`, it will prompt you to run the cold-start interview. You can start working immediately and fill in details progressively.

**Q: Should I put real client names in firm-profile.md?**
A: NO. Use aggregate statistics and pseudonyms only. Real client data must never be written to knowledge files (attorney-client privilege + KVKK).

**Q: How do I give a client document to Claude safely?**
A: If you use Claude Desktop on Windows, drop the document into ArthurMask first, approve the review, and paste only the command it shows into the chat; do not attach the original. Claude sees only the masked text. Masking is pseudonymisation, not anonymisation, and detection is probabilistic: check the masked copy before sending and use the "Claude'a giden" panel and the leak check. Responsibility under KVKK, professional secrecy (Av. K. m. 36), trade secret rules and NDAs stays with the lawyer. ArthurMask does not work in claude.ai on the web or on mobile; there, remove identifiable client data yourself before sharing. Details: [ARTHUR-MASK-EN.md](ARTHUR-MASK-EN.md).

**Q: What if I hit the knowledge file limit?**
A: Keep core Turkish law references; temporarily add/remove international jurisdiction references as needed for specific matters.

**Q: The assistant says "This skill doesn't exist in this plugin." What do I do?**
A: Type `/<plugin>:` — the assistant will list all available skills for that plugin.

---

## Update Notes

This is version **1.12.16**. Upgrading from 1.12.15: `SYSTEM_PROMPT.md` changed (sections 6 and 8: United Kingdom legislation and case law through the `uk_` tools), so paste it again into Custom Instructions. In Project knowledge, replace the files listed in the CHANGELOG entry for 1.12.16 and add `knowledge/references/uk-legislation-mcp-rehberi.md`. The local Arthur installation refreshes package files on its own.

Upgrading from 1.12.14 to 1.12.15: `SYSTEM_PROMPT.md` changed (section 4: the research discipline gates are back to their earlier detailed wording; sections 6 and 8: jurisdictions Arthur no longer has sources for), so paste it again into Custom Instructions. In Project knowledge, replace the files listed in the CHANGELOG entry for 1.12.15 and remove the deleted ones. The local Arthur installation refreshes package files on its own.

Upgrading from 1.12.13 to 1.12.14: `SYSTEM_PROMPT.md` changed (simplified instructions; sections 6 and 8: Switzerland, Austria and the Netherlands tools), so paste it again into Custom Instructions. In Project knowledge, replace the files listed in the CHANGELOG entry for 1.12.14. The local Arthur installation refreshes package files on its own.

Upgrading from 1.12.12 to 1.12.13: `SYSTEM_PROMPT.md` changed (sections 6 and 8: tools that do not bring the text were removed from Arthur MCP; the US and Italy rows give full text), so paste it again into Custom Instructions. In Project knowledge, replace the files listed in the CHANGELOG entry for 1.12.13. The local Arthur installation refreshes package files on its own.

Upgrading from 1.12.10 to 1.12.11: `SYSTEM_PROMPT.md` changed only in its version lines, so there is no need to paste it again. In Project knowledge, replace the files listed in the CHANGELOG entry for 1.12.11. The local Arthur installation refreshes package files on its own.

Upgrading from 1.12.5 to 1.12.6: the weekly audit fixes touched most of the package (16 skill books, 72 guides, 9 profiles, 7 agents and `firm-profile.md`; the list is in `CHANGELOG.md`). Upload this version's `knowledge/` folder to Project knowledge afresh. `SYSTEM_PROMPT.md` changed; paste it again. The local Arthur installation refreshes package files on its own.

Upgrading from 1.12.4 to 1.12.5: a guide was removed, so upload this version's `knowledge/` folder to Project knowledge afresh (four skill books, `firm-profile.md`, two profiles, 14 guides and `oss-source-catalog.json` changed; the list is in `CHANGELOG.md`). The sanctions row in section 6 and section 13 changed in `SYSTEM_PROMPT.md`; paste it again. Sanctions screening no longer needs an API key; you can delete the environment variable you set for it earlier. The local Arthur installation refreshes package files on its own.

Upgrading from 1.12.3 to 1.12.4: replace `knowledge/skills/ip-legal__skills.md` and `knowledge/profiles/ip-advisory.md` in Project knowledge. Only the version lines changed in `SYSTEM_PROMPT.md`; pasting it again is not required. The local Arthur installation refreshes package files on its own.

Upgrading from 1.12.2 to 1.12.3: many files changed, so upload this version's `knowledge/` folder to Project knowledge afresh (eight skill books, seven agents, `firm-profile.md`, three profiles and 26 guides; the list is in `CHANGELOG.md`). One phrase in section 8 and the version lines changed in `SYSTEM_PROMPT.md`; pasting it again is recommended. The local Arthur installation refreshes package files on its own.

Upgrading from 1.12.1 to 1.12.2: paste `SYSTEM_PROMPT.md` into Custom Instructions again (section 8: connector tool count) and replace `knowledge/references/mevzuat-mcp-rehberi.md` and `knowledge/profiles/legal-research.md` in Project knowledge.

Upgrading from 1.12.0 to 1.12.1: replace these eight guides in Project knowledge: `knowledge/references/azerbaycan-hukuk-rehberi.md`, `knowledge/references/cek-hukuku-rehberi.md`, `knowledge/references/epdk-rehberi.md`, `knowledge/references/karsilastirmali-hukuk-rehberi.md`, `knowledge/references/sirbistan-hukuku-rehberi.md`, `knowledge/references/smk-rehberi.md`, `knowledge/references/turkpatent-rehberi.md`, `knowledge/references/udrp-domain-rehberi.md`. Only the version lines changed in `SYSTEM_PROMPT.md`; pasting it again is not required. The local Arthur installation refreshes package files on its own.

Upgrading from 1.11.0 to 1.12.0: paste `SYSTEM_PROMPT.md` into Custom Instructions again (section 4, rule 10: case citation gate) and upload the `knowledge/` folder again, since many guides and skill books changed (see `CHANGELOG.md`); `knowledge/references/tr-atif-dogrulama-rehberi.md` is new. The local Arthur installation refreshes package files on its own.

Upgrading from 1.10.1 to 1.11.0: paste `SYSTEM_PROMPT.md` into Custom Instructions again (section 5 plugin table) and replace these Project knowledge files: `knowledge/skills/regulatory-legal__skills.md` (new `/regulatory-legal:ai-ajan-onayi`, an AI agent go-live review), `knowledge/references/yargi-mcp-rehberi.md` (case number search), `knowledge/skills/administrative-legal__skills.md` and `knowledge/skills/tax-legal__skills.md` (placeholders in examples). The local Arthur installation refreshes package files on its own. See `CHANGELOG.md` for what changed.

Upgrading from 1.9.1: paste `SYSTEM_PROMPT.md` into Custom Instructions again (sections 5 to 8: the `tkgm_` land-registry tools, Türkiye 0.5.0). Add `knowledge/references/tapu-kadastro-rehberi.md` to Project knowledge and replace `knowledge/references/yargi-mcp-rehberi.md` and `knowledge/references/mevzuat-mcp-rehberi.md`. Do not overwrite the `firm-profile.md` and `profiles/` files you have filled in; add the ArthurTapu (`tkgm_`) line by hand if you want it. The Arthur local installer (2.1.0) refreshes the package files itself.

Upgrading from 1.8.1: paste `SYSTEM_PROMPT.md` into Custom Instructions again (sections 6 and 7: the `konu` topic filter, date ranges, what the local archive really holds). Replace these five files in Project knowledge: `knowledge/references/mevzuat-mcp-rehberi.md`, `knowledge/references/yargi-mcp-rehberi.md`, `knowledge/references/reg-feed-haftalik-sablon.md`, `knowledge/references/source-catalog.md`, `knowledge/skills/regulatory-legal__skills.md`. The connector address is unchanged; after connecting call `status` — `backend_status.tr.version` must be 0.4.0 or later.

Upgrading from 1.8.0: only knowledge files changed (criminal-procedure deadlines under Law 7499). Replace these five files in Project knowledge: `knowledge/references/cmk-rehberi.md`, `knowledge/references/cmk-gorevli-rehberi.md`, `knowledge/references/dilekce-teknikleri-rehberi.md`, `knowledge/skills/advocacy-legal__skills.md`, `knowledge/skills/criminal-defense__skills.md`. `SYSTEM_PROMPT.md` changed only in its version label; pasting it again is optional. Connector URLs are unchanged.

Upgrading from v1.7.0: paste `SYSTEM_PROMPT.md` into Custom Instructions again (new section 9, ArthurMask) and add `knowledge/references/arthur-mask-rehberi.md` to Project knowledge. To use ArthurMask, follow Step 5 and open the Project from Claude Desktop. Connector addresses are unchanged.

Feedback and support: Open an issue on the project's GitHub page.
