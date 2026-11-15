
import requests
import csv
import calendar
import time
import os
from datetime import datetime, timezone
from email.utils import parsedate_to_datetime

BASE_URL = "https://api.agmarknet.gov.in/v1/price-trend"

HEADERS = {
    "Accept": "application/json, text/plain, */*",
    "Origin": "https://agmarknet.gov.in",
    "Referer": "https://agmarknet.gov.in/",
    "User-Agent": "Mozilla/5.0"
}

crops = {
    "Maize": 4,
    "Cotton": 15,
    "Turmeric": 35
}

year = 2020
state_id = 32

filename = "agmarknet_history_2020.csv"

columns = [
    "Crop", "State", "Year", "Month",
    "Price_Per_Quintal", "Total_Arrivals"
]

session = requests.Session()
session.headers.update(HEADERS)


def fetch_data(url):

    for attempt in range(1, 6):

        try:
            response = session.get(url, timeout=30)

            if response.status_code == 429:

                retry_after = response.headers.get("Retry-After")

                if retry_after:
                    try:
                        wait = float(retry_after)
                    except ValueError:
                        try:
                            retry_date = parsedate_to_datetime(
                                retry_after
                            )
                            wait = max(
                                0,
                                (retry_date - datetime.now(
                                    timezone.utc
                                )).total_seconds()
                            )
                        except (ValueError, TypeError):
                            wait = 60 * attempt
                else:
                    wait = 60 * attempt

                print(
                    f"Rate limited. Waiting {wait:.0f} seconds..."
                )

                if attempt == 5:
                    return None

                time.sleep(wait)
                continue

            response.raise_for_status()
            return response.json()

        except (requests.RequestException, ValueError) as error:
            print(f"Attempt {attempt} failed: {error}")

            if attempt < 5:
                time.sleep(10 * attempt)

    return None


# Load previously collected records

records = {}

if os.path.exists(filename):

    with open(filename, "r", newline="", encoding="utf-8") as file:

        reader = csv.DictReader(file)

        for row in reader:
            key = (
                row["Crop"],
                int(row["Year"]),
                int(row["Month"])
            )
            records[key] = row

print("Existing records:", len(records))


def save_csv():

    with open(
        filename, "w", newline="", encoding="utf-8"
    ) as file:

        writer = csv.DictWriter(
            file, fieldnames=columns
        )

        writer.writeheader()
        writer.writerows(records.values())


# Collect missing or incomplete records

for crop, commodity_id in crops.items():

    print(f"\n========== {crop} ==========")

    for month in range(1, 13):

        key = (crop, year, month)
        existing = records.get(key)

        # Skip only when both values are available

        if existing and all(
            existing.get(field, "").strip()
            for field in [
                "Price_Per_Quintal",
                "Total_Arrivals"
            ]
        ):
            print(
                f"Skipping {calendar.month_name[month]}: "
                "Already collected."
            )
            continue

        month_name = calendar.month_name[month].lower()

        print(f"\nFetching {month_name} {year}...")

        price_url = (
            f"{BASE_URL}/wholesale-prices-monthly"
            f"?report_mode=Statewise"
            f"&commodity={commodity_id}"
            f"&year={year}&month={month}"
            f"&state={state_id}&export=false"
        )

        arrivals_url = (
            f"{BASE_URL}/wholesale-arrivals-monthly"
            f"?report_mode=MarketwiseAll"
            f"&commodity={commodity_id}"
            f"&year={year}&month={month}"
            f"&state={state_id}&export=false"
        )

        price_data = fetch_data(price_url)

        time.sleep(5)

        arrivals_data = fetch_data(arrivals_url)

        if price_data is None and arrivals_data is None:
            print("Both requests failed. Moving ahead.")
            continue

        price = None
        arrivals = None

        if price_data is not None:

            price_key = f"prices_{month_name}_{year}"

            telangana = next(
                (
                    item for item in price_data.get("rows", [])
                    if item.get("state") == "Telangana"
                ),
                {}
            )

            price = telangana.get(price_key)

        if arrivals_data is not None:

            arrivals_key = f"arrivals_{month_name}_{year}"

            arrivals = arrivals_data.get(
                "total", {}
            ).get(arrivals_key)

        records[key] = {
            "Crop": crop,
            "State": "Telangana",
            "Year": year,
            "Month": month,
            "Price_Per_Quintal": (
                price if price is not None else ""
            ),
            "Total_Arrivals": (
                arrivals if arrivals is not None else ""
            )
        }

        # Save progress immediately

        save_csv()

        print("Price:", price)
        print("Arrivals:", arrivals)
        print("Progress saved.")

        time.sleep(5)

print("\n========== FINAL SUMMARY ==========")
print("CSV:", filename)
print("Total records:", len(records))
print("Expected maximum:", 36)

complete = sum(
    1 for row in records.values()
    if row["Price_Per_Quintal"] != ""
    and row["Total_Arrivals"] != ""
)

print("Records with both values:", complete)
print("Records needing further checking:", len(records) - complete)
