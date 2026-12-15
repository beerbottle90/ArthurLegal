# Installation: Arthur Academician Assistant v1.1.12

> English installation guide. Türkçe → [KURULUM.md](KURULUM.md)
>
> Target environment: [Claude.ai Projects](https://claude.ai/projects) (web).
> Time required: ~15 minutes.

> **On Windows and Mac, with one file:** download and run [ArthurLegal-Kurulum.exe](https://github.com/beerbottle90/ArthurLegal/releases/latest/download/ArthurLegal-Kurulum.exe) (Windows)
> or [ArthurLegal-Kurulum.pkg](https://github.com/beerbottle90/ArthurLegal/releases/latest/download/ArthurLegal-Kurulum.pkg) (macOS 11 or later)
> and tick **Academician** on the **Choose modules** screen. The package connects to Claude Desktop by itself; the
> steps below (project, instructions, file upload) are not needed and updates arrive in the background.
> Illustrated guide: [download section of the main page](https://github.com/beerbottle90/ArthurLegal#download).
> The manual installation below is for claude.ai on the web.

---

## Step 1 — Create a Claude.ai Project

1. [claude.ai](https://claude.ai) → sidebar → **Projects** → **Create Project**
2. Name: `Arthur Academician` (or your preference)
3. Description: `Research & writing assistant for legal academics`

## Step 2 — Paste the system instructions

1. In the project, open **Set custom instructions** (or ⚙️ → Instructions)
2. Copy and paste the **entire** [`SYSTEM_PROMPT.md`](SYSTEM_PROMPT.md) file
3. Save

> The file is written in Turkish, but the assistant answers in whichever language you
> write in — and honours the `Çıktı dili` (output language) field in your profile.

## Step 3 — Upload the knowledge files

In the project, **Add content / Upload** everything under `knowledge/`:

```
knowledge/
├─ akademisyen-profili.md      ← fill this in first (Step 4)
├─ skills/      (8 files)
├─ references/  (24 files)
└─ agents/      (4 files)
```

Drag the folder in if bulk upload is available. Upload order does not matter.

## Step 4 — Fill in your profile

Complete [`knowledge/akademisyen-profili.md`](knowledge/akademisyen-profili.md) **before**
uploading it. The package ships every field as a `[DOLDUR]` (fill-in) placeholder and
contains **no real personal or institutional data**.

The four fields that matter most:

| Field | Why it matters |
|---|---|
| **Doctorate date** | The "post-doctorate" threshold in associate-professorship scoring depends on it |
| **Citation style** | Classic Turkish full-footnote / OSCOLA / Bluebook — determines output form |
| **Role flags** (reviewer / editor / panellist / examiner) | Triggers the confidentiality rule |
| **ÜAK period PDF confirmed?** | Without `Yes`, no definitive promotion score is produced |

## Step 5 — Add MCP connectors (optional, recommended)

Add via Claude.ai → **Settings → Connectors**:

| Server | Purpose | Required |
|---|---|---|
| **Arthur MCP** (`arthurlegal-mcp.fly.dev/mcp`, no auth; Türkiye under the `tr_` prefix) | Turkish legislation with gerekçe, Court of Cassation / Council of State / Constitutional Court, Official Gazette, eight regulators, semantic archive; plus seven foreign countries (`de_` Germany case law, `fr_`, `it_`, `ch_`, `at_`, `nl_`, `us_`) and the ECtHR (`echr_`); no Arthur tool for scholarship, DOAJ, Crossref and OpenAlex by WebFetch (`akademik-api-rehberi.md`) | Yes, for Turkish law work |
| TR Legal MCP (yargi-mcp-pro, OAuth) | Only ECHR, KİK, Sayıştay, Reklam Kurulu, KDK, TBB, HSK | No |
| **CourtListener** | US case law (comparative work) | No |
| **Fedlex** | Swiss federal legislation | No |
| **OpenCaseLaw.ch** | Swiss case law + scholarship bridge | No |

> **Connect directly, without the package.** The same endpoint works on its own in any MCP client
> (Streamable HTTP, no auth):
> - **Claude (claude.ai / Claude Desktop):** Settings → Connectors → Add custom connector, URL `https://arthurlegal-mcp.fly.dev/mcp`
> - **Claude Code:** `claude mcp add --transport http arthurlegal https://arthurlegal-mcp.fly.dev/mcp`
> - **Clients with a JSON config such as Cursor or VS Code:** `{"mcpServers": {"arthurlegal": {"url": "https://arthurlegal-mcp.fly.dev/mcp"}}}`
> - **Clients that only launch local (stdio) servers:** use `npx -y mcp-remote https://arthurlegal-mcp.fly.dev/mcp` as the command
>
> Once connected, call the `status` tool. Details: [github.com/beerbottle90/arthurlegal-mcp](https://github.com/beerbottle90/arthurlegal-mcp#use-it-directly)

Without connectors the assistant still runs, but it **will not cite**. Every proposition is
tagged `UYARI: veri çekilemedi, teyidiniz gerekli: <bağlantı>` (*warning: data could not be retrieved, please verify at the link*) and you are asked to
verify manually. This is the rule working as intended: what cannot be retrieved is marked
instead of made up. The model can still make mistakes.

> **No API key needed.** Crossref, OpenAlex, Semantic Scholar, DOAJ, ORCID and
> HUDOC are reached over WebFetch without keys; EU law (EUR-Lex) comes by WebFetch
> through the CELLAR steps in `eu-legislation-rehberi.md`; Arthur MCP has no EU tool. This package embeds no API keys.

## Step 6 — Try it

In the project, type:

```
/yayin-etigi:uyz-beyani
```

The assistant should ask for the tool version, date and scope of use, then produce an AI
use statement formatted for your target venue (TÜBİTAK / TR Dizin / international journal /
thesis).

Then try:

```
/arastirma-tasarim:etik-kurul-triyaji
```

It should determine, by questioning, whether your study requires ethics-committee approval.

---

## Frequently encountered

**The assistant refuses to cite and says "UYARI: veri çekilemedi".**
Expected. If no connector is present, or the source could not be retrieved, the assistant
marks it with the UYARI line instead of making one up; the model can still make mistakes. Add the connector, or verify the source yourself.

**I pasted a manuscript I'm peer-reviewing and it refused.**
Correct behaviour. Entering a manuscript under evaluation into a generative AI tool
breaches confidentiality (TÜBİTAK GenAI Guide § 2.2.1; NIH NOT-OD-23-149; NSF; Elsevier;
Springer Nature; Wiley; ICMJE). Use `/hakemlik-editorluk:hakem-rubrigi`, which builds a
report skeleton **without** the manuscript.

**It won't compute my associate-professorship score.**
Your profile must have `Başvuru dönemi ÜAK PDF'i teyit edildi mi?` set to `Evet`. Criteria
change between application periods; the assistant will not give a definitive figure from a
stale table.

**My similarity score is 18% — is that fine?**
The assistant will not give you a threshold, and should not. There is **no universally
accepted percentage**; your institution or journal sets it. `/yayin-etigi:benzerlik-yorumu`
reads the report **qualitatively**: which matches are legitimate quotation, which are not.

**Wrong output language.**
Set the `Çıktı dili` field in `akademisyen-profili.md`.

---

## Updating

On a new release, replace `SYSTEM_PROMPT.md` and the `knowledge/` files, but **keep** your
own `akademisyen-profili.md` — it holds your data.
Release notes → [CHANGELOG.md](CHANGELOG.md)
