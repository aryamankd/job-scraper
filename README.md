# Job Listings Scraper

A Python scraper that pulls Strategy & Operations, GTM, and BizOps roles from tech company career pages using free, public ATS APIs — no API keys required.

![Architecture](architecture.png)

## What It Does

1. **Fetches job listings** from 11 companies across 3 ATS platforms (Greenhouse, Ashby, SmartRecruiters)
2. **Filters by keyword** — matches titles containing Strategy & Ops, GTM, BizOps, RevOps, Monetization
3. **Excludes irrelevant roles** — filters out Accountant, M&A, Director, VP, Sr Manager, and other non-target titles
4. **USA only** — drops non-US listings using location data from each API
5. **Exports to CSV** — normalized schema: company, title, location, department, URL, date posted

## Companies Covered

| ATS Platform | Companies |
|---|---|
| **Greenhouse** | DoorDash, Databricks, Figma, MongoDB, Brex, Airbnb, Okta, Unqork |
| **Ashby** | Ramp |
| **SmartRecruiters** | ServiceNow, Palo Alto Networks |

## Setup

```bash
pip install requests
```

No other dependencies — uses Python stdlib for CSV, regex, and JSON.

## Usage

```bash
python scraper.py
```

Output:
```
  DoorDash: 40 matching jobs
  Databricks: 2 matching jobs
  Figma: 7 matching jobs
  ...

Total: 69 matching jobs → listings.csv
```

Open `listings.csv` in Excel, Google Sheets, or any spreadsheet tool.

## Adding Companies

To add a new company, identify which ATS their careers page uses and add an entry to the corresponding dict in `scraper.py`:

```python
# Greenhouse (boards-api.greenhouse.io)
GREENHOUSE_BOARDS = {
    "CompanyName": "board-slug",  # from boards.greenhouse.io/{board-slug}
}

# Ashby (api.ashbyhq.com)
ASHBY_BOARDS = {
    "CompanyName": "company-slug",  # from jobs.ashbyhq.com/{company-slug}
}

# SmartRecruiters (api.smartrecruiters.com)
SMARTRECRUITERS_BOARDS = {
    "CompanyName": "CompanyId",  # from careers.smartrecruiters.com/{CompanyId}
}
```

## Customizing Filters

**Keywords** — edit `TITLE_PATTERNS` to change which job titles match.

**Exclusions** — edit `TITLE_EXCLUDE` to change which titles are filtered out.

**Location** — the scraper defaults to USA-only. Modify `is_us_location()` or the SmartRecruiters country check to change this.
