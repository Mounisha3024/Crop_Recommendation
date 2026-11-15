
import requests
import csv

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
month = 11

price_key = "prices_november_2020"
arrivals_key = "arrivals_november_2020"

rows = []

for crop, commodity_id in crops.items():

    print(f"\nFetching {crop}...")

    price_url = (
        f"{BASE_URL}/wholesale-prices-monthly"
        f"?report_mode=Statewise&commodity={commodity_id}"
        f"&year={year}&month={month}&state=32&export=false"
    )

    arrivals_url = (
        f"{BASE_URL}/wholesale-arrivals-monthly"
        f"?report_mode=MarketwiseAll&commodity={commodity_id}"
        f"&year={year}&month={month}&state=32&export=false"
    )

    try:
        price_response = requests.get(
            price_url, headers=HEADERS, timeout=30
        )
        arrivals_response = requests.get(
            arrivals_url, headers=HEADERS, timeout=30
        )

        price_response.raise_for_status()
        arrivals_response.raise_for_status()

        price_data = price_response.json()
        arrivals_data = arrivals_response.json()

        telangana = next(
            (row for row in price_data.get("rows", [])
             if row.get("state") == "Telangana"),
            {}
        )

        price = telangana.get(price_key)

        arrivals = arrivals_data.get(
            "total", {}
        ).get(arrivals_key)

        rows.append({
            "Crop": crop,
            "State": "Telangana",
            "Year": year,
            "Month": month,
            "Price_Per_Quintal": price,
            "Total_Arrivals": arrivals
        })

        print("Price:", price)
        print("Arrivals:", arrivals)

    except (requests.RequestException, ValueError) as error:
        print("Error:", error)

if rows:
    with open(
        "agmarknet_historical_data.csv",
        "w",
        newline="",
        encoding="utf-8"
    ) as file:

        writer = csv.DictWriter(
            file,
            fieldnames=rows[0].keys()
        )

        writer.writeheader()
        writer.writerows(rows)

    print("\nCSV dataset created successfully!")
    print("Total records:", len(rows))
