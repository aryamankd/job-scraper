"""
Job Listings Scraper — Tier 1 (Free APIs)
Scrapes Strategy & Ops / GTM / BizOps roles from Greenhouse, Ashby, and SmartRecruiters.
"""

import csv
import re
import time
import json

import requests

# ── Companies Config ──────────────────────────────────────────────────────────

GREENHOUSE_BOARDS = {
    "DoorDash": "doordashusa",
    "Databricks": "databricks",
    "Figma": "figma",
    "MongoDB": "mongodb",
    "Brex": "brex",
    "Airbnb": "airbnb",
    "Okta": "okta",
    "Unqork": "unqork",
}

ASHBY_BOARDS = {
    "Ramp": "ramp",
}

SMARTRECRUITERS_BOARDS = {
    "ServiceNow": "ServiceNow",
    "Palo Alto Networks": "PaloAltoNetworks2",
}

# ── Keyword Filtering ─────────────────────────────────────────────────────────

TITLE_PATTERNS = [
    re.compile(r"strateg\w*.*(?:operations|ops)", re.IGNORECASE),
    re.compile(r"(?:operations|ops).*strateg", re.IGNORECASE),
    re.compile(r"\bGTM\b", re.IGNORECASE),
    re.compile(r"go.to.market", re.IGNORECASE),
    re.compile(r"business\s*operations", re.IGNORECASE),
    re.compile(r"\bbiz\s*ops\b", re.IGNORECASE),
    re.compile(r"revenue\s*operations", re.IGNORECASE),
    re.compile(r"\brev\s*ops\b", re.IGNORECASE),
    re.compile(r"monetization", re.IGNORECASE),
]

TITLE_EXCLUDE = re.compile(
    r"\b(accountant|accounting|M&A|valuation|FP&A|controller|audit|tax\b|treasury|bookkeep"
    r"|senior\s*manager|sr\.?\s*manager|director|VP|vice\s*president|SVP|head\s+of|chief)",
    re.IGNORECASE,
)

# US state abbreviations for location matching
US_STATES = {
    "AL","AK","AZ","AR","CA","CO","CT","DE","FL","GA","HI","ID","IL","IN","IA",
    "KS","KY","LA","ME","MD","MA","MI","MN","MS","MO","MT","NE","NV","NH","NJ",
    "NM","NY","NC","ND","OH","OK","OR","PA","RI","SC","SD","TN","TX","UT","VT",
    "VA","WA","WV","WI","WY","DC",
}
US_LOCATION_RE = re.compile(
    r"United States|USA|\b(" + "|".join(US_STATES) + r")\b"
)


def matches_keywords(title: str) -> bool:
    if not any(p.search(title) for p in TITLE_PATTERNS):
        return False
    if TITLE_EXCLUDE.search(title):
        return False
    return True


def is_us_location(location: str) -> bool:
    if not location:
        return False
    return bool(US_LOCATION_RE.search(location))


# ── API Fetchers ──────────────────────────────────────────────────────────────

def _get_json(url: str) -> dict:
    resp = requests.get(url, headers={"User-Agent": "JobScraper/1.0"}, timeout=30)
    resp.raise_for_status()
    return resp.json()


def fetch_greenhouse(company: str, board_slug: str) -> list[dict]:
    url = f"https://boards-api.greenhouse.io/v1/boards/{board_slug}/jobs"
    data = _get_json(url)
    results = []
    for job in data.get("jobs", []):
        title = job.get("title", "")
        if not matches_keywords(title):
            continue
        location = job.get("location", {}).get("name", "")
        if not is_us_location(location):
            continue
        departments = job.get("departments", [])
        dept = departments[0]["name"] if departments else ""
        results.append({
            "company": company,
            "title": title,
            "location": location,
            "department": dept,
            "url": job.get("absolute_url", ""),
            "date_posted": (job.get("first_published") or job.get("updated_at", ""))[:10],
        })
    return results


def fetch_ashby(company: str, board_slug: str) -> list[dict]:
    url = f"https://api.ashbyhq.com/posting-api/job-board/{board_slug}"
    data = _get_json(url)
    results = []
    for job in data.get("jobs", []):
        title = job.get("title", "")
        if not matches_keywords(title):
            continue
        location = job.get("location", "")
        if not is_us_location(location):
            continue
        results.append({
            "company": company,
            "title": title,
            "location": location,
            "department": job.get("department", ""),
            "url": job.get("jobUrl", ""),
            "date_posted": (job.get("publishedAt") or "")[:10],
        })
    return results


def fetch_smartrecruiters(company: str, company_id: str) -> list[dict]:
    results = []
    offset = 0
    limit = 100
    while True:
        url = f"https://api.smartrecruiters.com/v1/companies/{company_id}/postings?offset={offset}&limit={limit}"
        data = _get_json(url)
        postings = data.get("content", [])
        for job in postings:
            title = job.get("name", "")
            if not matches_keywords(title):
                continue
            loc = job.get("location", {})
            if loc.get("country", "").lower() != "us":
                continue
            location_str = ", ".join(
                filter(None, [loc.get("city", ""), loc.get("region", "")])
            )
            dept = job.get("department", {})
            dept_name = dept.get("label", "") if isinstance(dept, dict) else str(dept)
            job_id = job.get("id") or job.get("uuid", "")
            posting_url = f"https://jobs.smartrecruiters.com/{company_id}/{job_id}" if job_id else ""
            results.append({
                "company": company,
                "title": title,
                "location": location_str,
                "department": dept_name,
                "url": posting_url,
                "date_posted": (job.get("releasedDate") or "")[:10],
            })
        total = data.get("totalFound", 0)
        offset += limit
        if offset >= total or not postings:
            break
        time.sleep(0.2)
    return results


# ── Main ──────────────────────────────────────────────────────────────────────

def main():
    all_jobs = []
    errors = []

    # Greenhouse
    for company, slug in GREENHOUSE_BOARDS.items():
        try:
            jobs = fetch_greenhouse(company, slug)
            print(f"  {company}: {len(jobs)} matching jobs")
            all_jobs.extend(jobs)
        except (requests.RequestException, json.JSONDecodeError, KeyError) as e:
            errors.append(f"{company} (Greenhouse): {e}")
        time.sleep(0.3)

    # Ashby
    for company, slug in ASHBY_BOARDS.items():
        try:
            jobs = fetch_ashby(company, slug)
            print(f"  {company}: {len(jobs)} matching jobs")
            all_jobs.extend(jobs)
        except (requests.RequestException, json.JSONDecodeError, KeyError) as e:
            errors.append(f"{company} (Ashby): {e}")
        time.sleep(0.3)

    # SmartRecruiters
    for company, cid in SMARTRECRUITERS_BOARDS.items():
        try:
            jobs = fetch_smartrecruiters(company, cid)
            print(f"  {company}: {len(jobs)} matching jobs")
            all_jobs.extend(jobs)
        except (requests.RequestException, json.JSONDecodeError, KeyError) as e:
            errors.append(f"{company} (SmartRecruiters): {e}")
        time.sleep(0.3)

    # Write CSV
    output_path = "/Users/aryamankd/jobs/listings.csv"
    fieldnames = ["company", "title", "location", "department", "url", "date_posted"]
    with open(output_path, "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(sorted(all_jobs, key=lambda x: x["company"]))

    print(f"\nTotal: {len(all_jobs)} matching jobs → {output_path}")

    if errors:
        print(f"\nErrors ({len(errors)}):")
        for e in errors:
            print(f"  - {e}")


if __name__ == "__main__":
    main()
