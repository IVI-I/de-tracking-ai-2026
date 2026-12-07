# Tracking, Consent, Mobile UX, and AI Crawlers on 972 Google Ads Advertiser Websites in Germany

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.24899638.svg)](https://doi.org/10.5281/zenodo.24899638)
[![License: CC BY 4.0](https://img.shields.io/badge/Data%20License-CC%20BY%204.0-lightgrey.svg)](https://creativecommons.org/licenses/by/4.0/)
[![License: MIT](https://img.shields.io/badge/Code%20License-MIT-blue.svg)](./LICENSE)

Open replication package, de-identified 972-row analysis dataset, bilingual methodology codebooks, and verification script for Technical Report **FW-TR-2026-01 (Version 1.0)**.

- **Permanent Technical Report (36-page PDF & Zenodo Archive):** [doi:10.5281/zenodo.24899638](https://doi.org/10.5281/zenodo.24899638)
- **Interactive Web Edition (English):** [flipworks.de/en/insights/tracking-consent-ai-study-2026/](https://flipworks.de/en/insights/tracking-consent-ai-study-2026/)
- **Interactive Web Edition (German):** [flipworks.de/insights/tracking-consent-ai-studie-2026/](https://flipworks.de/insights/tracking-consent-ai-studie-2026/)
- **Author:** Matthias Huber ([ORCID 0009-0006-9464-7842](https://orcid.org/0009-0006-9464-7842))

---

## Study Overview

Between **3 and 4 December 2026**, we ran a three-state automated Chromium audit (Cold Load, Post-Reject, and clean-profile Post-Accept), DNS IP-prefix analysis, synthetic `?gclid=` redirect probes, `390×844 px` mobile viewport checks, Google CrUX 28-day field lookups, and `robots.txt` / `/llms.txt` inspections across **1,000 active Google Ads advertisers in Germany** (ten predefined verticals: five e-commerce, five B2B; verified via the Google Ads Transparency Center without clicking any ads). After removing 28 network/HTTP/WAF dropouts (`2.8%`), the final evaluable sample comprises **`n = 972`** homepages (`492` e-commerce, `480` B2B).

---

## Key Empirical Findings (`n = 972`)

| Dimension | Metric | Observed (`k / N`) | Share (95% Wilson CI) |
|---|---|---:|---:|
| **Cold-Load Consent** | Tier 1 pre-consent tracking cookies or unguarded beacons | `325 / 972` | **33.4%** (`30.5–36.5%`) |
| **Cold-Load Consent** | Tier 1 tracking cookies set before interaction | `225 / 972` | **23.1%** (`20.6–25.9%`) |
| **Consent UI** | Detected CMP lacking an explicit layer-1 reject button | `264 / 844` | **31.3%** (`28.2–34.5%`) |
| **Server-Side Tracking** | sGTM / first-party proxy detected | `201 / 972` | **20.7%** (`18.3–23.3%`) |
| **Server-Side Tracking** | Subdomain sGTM setups with DNS IP-prefix mismatch (`/16` IPv4, `/64` IPv6) | `140 / 155` | **90.3%** (`84.6–94.0%`) |
| **Click-ID Integrity** | Verified `?gclid=` stripping across redirect chains or client JS | `42 / 972` | **4.3%** (`3.2–5.8%`) |
| **Mobile UX (`390 px`)** | Combined mobile flag (full-screen backdrop or detected H1 obstruction) | `506 / 972` | **52.1%** (`48.9–55.2%`) |
| **AI Crawlability** | Valid `/llms.txt` present (`119` match Shopify's default template) | `354 / 972` | **36.4%** (`33.5–39.5%`) |
| **AI Directives** | Cloudflare `Content-Signal` in `robots.txt` (`25/43 = 58.1%` split across 2 `User-Agent: *` groups) | `43 / 972` | **4.4%** (`3.3–5.9%`) |
| **AI Directives** | IETF `aipref` `Content-Usage` in `robots.txt` | `1 / 972` | **0.1%** (`0.0–0.6%`) |
| **AI Bot Policies** | `GPTBot` / `ClaudeBot` / `OAI-SearchBot` disallowed in `robots.txt` | `44` / `45` / `5` | **4.5%** / **4.6%** / **0.5%** |
| **Raw HTML** | Missing `<h1>` in initial server HTML before JavaScript execution | `257 / 972` | **26.4%** (`23.8–29.3%`) |
| **Cross-Pillar Silos** | Homepages with at least 1 of 5 core risk flags (`>= 2` flags: `39.3%`) | `775 / 972` | **79.7%** (`77.1–82.1%`) |

Cross-pillar correlations across the four scored domains (`tracking`, `consent`, `mobile`, `ai`) are near zero (pairwise Spearman `rho` between `-0.054` and `+0.091`), showing that technical investment in one silo rarely predicts hygiene in the others.

---

## Quick Verification

The verification script uses only the Python 3 standard library (zero external dependencies) and reproduces all headline proportions, 95% Wilson intervals, mutually exclusive cold-load tiers, composite risk counts, and four-pillar Spearman correlations directly from `data/analyse-datensatz-studie-2026-v1.0.csv`, cross-checking every value against `data/aggregate-daten-studie-2026-v1.0.json`:

```bash
python scripts/reproduce_metrics.py
```

> **Note on CMP vendor splits:** To reproduce published CMP vendor tables (`n = 844`), always filter `cmp_detected == 1` first, as `16` rows carry a passive CMP script footprint without an active banner (`cmp_detected == 0`). See `docs/codebook-study-2026-v1.0-en.txt`, Section 6.

---

## Repository Contents

```text
├── CITATION.cff                                      # Machine-readable citation metadata (DOI + ORCID)
├── LICENSE                                           # CC BY 4.0 (data & docs) / MIT (scripts)
├── README.md
├── data/
│   ├── analyse-datensatz-studie-2026-v1.0.csv        # De-identified 972 × 43 analysis dataset
│   ├── aggregate-daten-studie-2026-v1.0.json         # Complete published aggregate tables & Wilson CIs
│   ├── industry-overview-study-2026-v1.0-en.csv      # 10-vertical summary (English)
│   └── branchen-uebersicht-studie-2026-v1.0.csv      # 10-vertical summary (German)
├── docs/
│   ├── codebook-study-2026-v1.0-en.txt               # Full English methodology codebook & data dictionary
│   └── codebook-studie-2026-v1.0.txt                 # Full German methodology codebook & data dictionary
└── scripts/
    └── reproduce_metrics.py                          # Zero-dependency Python verification script
```

---

## Scope, Privacy & Limitations

- **De-identification:** Direct domain identifiers, raw URLs, exact traffic/ad counts, network HAR traces, screenshots, and uncoarsened CrUX timings are excluded. CrUX metrics are published as coarsened classes/bands.
- **Not legal advice:** Pre-consent and post-reject findings document observable browser network requests and cookies; legal assessment under GDPR and Germany's § 25 TDDDG depends on individual circumstances.
- **Measurement proxies:** sGTM IP-prefix mismatch indicates DNS exposure to WebKit's CNAME/IP-cloaking defense and does not directly measure multi-day Safari cookie persistence. `robots.txt` policies document declared rules rather than verified HTTP edge blocks.
- **Funding & disclosure:** Self-funded by [flipworks](https://flipworks.de) with no external sponsorship. Full QA audit precision/recall metrics (`n = 50` HAR/DNS audit, `n = 50` mobile screenshot review, and `100%` exhaustive verification of broken consent, post-reject hits, GCLID stripping, and `Content-Signal`/`Content-Usage`) are documented in `docs/codebook-study-2026-v1.0-en.txt`.

---

## Citation

**APA:**
> Huber, M. (2026). *Tracking, consent, mobile UX, and AI crawlers on 972 Google Ads advertiser websites in Germany* (Technical Report No. FW-TR-2026-01, Version 1.0). flipworks. https://doi.org/10.5281/zenodo.24899638

**BibTeX:**
```bibtex
@techreport{huber2026tracking,
  author      = {Huber, Matthias},
  title       = {Tracking, consent, mobile UX, and AI crawlers on 972 Google Ads advertiser websites in Germany},
  institution = {flipworks},
  number      = {FW-TR-2026-01},
  version     = {1.0},
  year        = {2026},
  month       = dec,
  doi         = {10.5281/zenodo.24899638},
  url         = {https://doi.org/10.5281/zenodo.24899638}
}
```
