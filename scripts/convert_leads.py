#!/usr/bin/env python3
"""Convert a lead export CSV (input-leads/) into the AWS lead import format (output-leads/).

Usage:
    python3 scripts/convert_leads.py                  # converts INPUT_FILE set below
    python3 scripts/convert_leads.py other-file.csv   # converts a different file
    python3 scripts/convert_leads.py --valid-only --use-case "Cloud Migration"
"""
import argparse
import csv
import sys
from pathlib import Path

# Change this to the file you want to convert (a file name in input-leads/).
INPUT_FILE = "ceocto_europe-2026-11-27_11-46-38-page-1-5.csv"

ROOT = Path(__file__).resolve().parent.parent  # project root (script is in scripts/)
INPUT_DIR = ROOT / "input-leads"
OUTPUT_DIR = ROOT / "output-leads"
TEMPLATE = INPUT_DIR / "import-leads-template-aws.csv"

REQUIRED_SOURCE_COLUMNS = {
    "First name", "Last name", "Email", "Email Status", "Title",
    "City", "State", "Country",
    "Company Name", "Company Website", "Company Industry", "Company Status",
    "Company Headquarters", "Company Country", "Company City",
}

COUNTRY_CODES = {
    "argentina": "AR", "australia": "AU", "austria": "AT", "bahrain": "BH",
    "bangladesh": "BD", "belgium": "BE", "brazil": "BR", "bulgaria": "BG",
    "canada": "CA", "chile": "CL", "china": "CN", "colombia": "CO",
    "croatia": "HR", "cyprus": "CY", "czechia": "CZ", "czech republic": "CZ",
    "denmark": "DK", "egypt": "EG", "estonia": "EE", "finland": "FI",
    "france": "FR", "germany": "DE", "greece": "GR", "hong kong": "HK",
    "hungary": "HU", "iceland": "IS", "india": "IN", "indonesia": "ID",
    "ireland": "IE", "israel": "IL", "italy": "IT", "japan": "JP",
    "jordan": "JO", "kenya": "KE", "kuwait": "KW", "latvia": "LV",
    "lithuania": "LT", "luxembourg": "LU", "malaysia": "MY", "malta": "MT",
    "mexico": "MX", "morocco": "MA", "netherlands": "NL", "new zealand": "NZ",
    "nigeria": "NG", "norway": "NO", "oman": "OM", "pakistan": "PK",
    "peru": "PE", "philippines": "PH", "poland": "PL", "portugal": "PT",
    "qatar": "QA", "romania": "RO", "saudi arabia": "SA", "serbia": "RS",
    "singapore": "SG", "slovakia": "SK", "slovenia": "SI", "south africa": "ZA",
    "south korea": "KR", "spain": "ES", "sri lanka": "LK", "sweden": "SE",
    "switzerland": "CH", "taiwan": "TW", "thailand": "TH", "timor-leste": "TL",
    "turkey": "TR", "ukraine": "UA", "united arab emirates": "AE",
    "united kingdom": "GB", "united states": "US", "vietnam": "VN",
}

# Source (LinkedIn) industry -> AWS industry value. Anything unlisted becomes "Other".
INDUSTRIES = {
    "accounting": "Professional Services",
    "artificial intelligence": "Software and Internet",
    "banking": "Financial Services",
    "business consulting and services": "Professional Services",
    "business content": "Media and Entertainment",
    "capital markets": "Financial Services",
    "chemical manufacturing": "Manufacturing",
    "climate technology product manufacturing": "Manufacturing",
    "data infrastructure and analytics": "Software and Internet",
    "financial services": "Financial Services",
    "hospitals and health care": "Healthcare",
    "human resources services": "Professional Services",
    "information technology & services": "Software and Internet",
    "insurance": "Financial Services",
    "it services and it consulting": "Software and Internet",
    "market research": "Professional Services",
    "marketing services": "Marketing and Advertising",
    "online audio and video media": "Media and Entertainment",
    "pharmaceutical manufacturing": "Life Sciences",
    "professional training and coaching": "Education",
    "public relations and communications services": "Marketing and Advertising",
    "software development": "Software and Internet",
    "spectator sports": "Media and Entertainment",
    "technology, information and internet": "Software and Internet",
    "technology, information and media": "Software and Internet",
    "telecommunications": "Telecommunications",
    "transportation, logistics, supply chain and storage": "Transportation and Logistics",
}


def find_input(name):
    """Accept a path, a file name in input-leads/, or a unique name prefix."""
    for candidate in (Path(name), INPUT_DIR / name, INPUT_DIR / f"{name}.csv"):
        if candidate.is_file():
            return candidate.resolve()
    matches = sorted(p for p in INPUT_DIR.glob("*.csv")
                     if p.name.startswith(name) and p != TEMPLATE)
    if len(matches) == 1:
        return matches[0]
    if matches:
        sys.exit(f"'{name}' matches several files, give the full name:\n  "
                 + "\n  ".join(p.name for p in matches))
    sys.exit(f"No input file found for '{name}' in {INPUT_DIR}")


def location(lead):
    """Return (country, city, state), preferring the company's address.

    Falls back to the person's location only when the company country is missing,
    and never combines a city or state from a different country.
    """
    country = lead["Company Country"]
    if not country:
        return lead["Country"], lead["City"], lead["State"]

    same_country = lead["Country"] == country
    city = lead["Company City"] or (lead["City"] if same_country else "")

    state = ""
    if same_country and city.casefold() == lead["City"].casefold():
        state = lead["State"]
    if not state:
        # Headquarters looks like "City, State, Country"
        parts = [p.strip() for p in lead["Company Headquarters"].split(",")]
        if country in parts and parts.index(country) >= 2:
            state = parts[1]

    return country, city[:1].upper() + city[1:], state


def convert(lead, row_id, args, unmapped):
    country, city, state = location(lead)

    code = COUNTRY_CODES.get(country.casefold(), "")
    if country and not code:
        unmapped["countries"].add(country)

    source_industry = lead["Company Industry"]
    industry = INDUSTRIES.get(source_industry.casefold(), "Other")
    if source_industry and industry == "Other":
        unmapped["industries"].add(source_industry)

    return {
        "Row ID": row_id,
        "Company Name": lead["Company Name"],
        "Country Code": code,
        "City": city,
        "State or Region": state,
        "Postal Code": "",  # not in the source export
        "Industry": industry,
        "Website URL": lead["Company Website"],
        "First Name": lead["First name"],
        "Last Name": lead["Last name"],
        "Email": lead["Email"],
        "Business Title": lead["Title"],
        "Phone": "",  # not in the source export
        "Use Case": args.use_case,
        "Business Problem": args.business_problem,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("input", nargs="?", default=INPUT_FILE,
                        help="input CSV: path, file name in input-leads/, or name prefix "
                             "(default: INPUT_FILE in this script)")
    parser.add_argument("-o", "--output", help="output file (default: output-leads/<input>-aws.csv)")
    parser.add_argument("--valid-only", action="store_true",
                        help="keep only leads whose Email Status is 'Valid'")
    parser.add_argument("--use-case", default="", help="value for the Use Case column")
    parser.add_argument("--business-problem", default="", help="value for the Business Problem column")
    args = parser.parse_args()

    source = find_input(args.input)

    with TEMPLATE.open(newline="", encoding="utf-8-sig") as f:
        columns = next(csv.reader(f))

    with source.open(newline="", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)
        missing = REQUIRED_SOURCE_COLUMNS - set(reader.fieldnames or [])
        if missing:
            sys.exit(f"{source.name} is missing columns: {', '.join(sorted(missing))}")
        leads = [{k: (v or "").strip() for k, v in row.items() if k} for row in reader]

    unmapped = {"countries": set(), "industries": set()}
    rows, warnings, seen = [], [], set()
    skipped_status = skipped_email = 0

    for lead in leads:
        email = lead["Email"].casefold()
        if not email or email in seen:
            skipped_email += 1
            continue
        if args.valid_only and lead["Email Status"] != "Valid":
            skipped_status += 1
            continue
        seen.add(email)
        row = convert(lead, len(rows) + 1, args, unmapped)
        unknown = [c for c in columns if c not in row]
        if unknown:
            sys.exit(f"Template has columns this script does not fill: {', '.join(unknown)}")
        rows.append(row)

        label = f"row {row['Row ID']} ({row['Company Name']})"
        if lead["Company Status"] == "Closed":
            warnings.append(f"{label}: company is marked Closed")
        if len(row["Last Name"].rstrip(".")) <= 1:
            warnings.append(f"{label}: last name is only '{row['Last Name']}'")

    output = Path(args.output) if args.output else OUTPUT_DIR / f"{source.stem}-aws.csv"
    output.parent.mkdir(parents=True, exist_ok=True)
    with output.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=columns, extrasaction="ignore")
        writer.writeheader()
        writer.writerows(rows)

    print(f"Read {len(leads)} leads from {source.name}")
    print(f"Wrote {len(rows)} leads to {output}")
    if skipped_email:
        print(f"Skipped {skipped_email} with a missing or duplicate email")
    if skipped_status:
        print(f"Skipped {skipped_status} whose email status is not Valid")
    for column in columns:
        blank = sum(1 for r in rows if r[column] == "")
        if blank:
            print(f"Blank '{column}': {blank}")
    for kind, values in unmapped.items():
        if values:
            print(f"Unmapped {kind} (add to the script): {', '.join(sorted(values))}")
    for warning in warnings:
        print(f"Check {warning}")


if __name__ == "__main__":
    main()
