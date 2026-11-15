
import requests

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

for crop, commodity_id in crops.items():
    print(f"\n--- {crop} ---")

    price_url = (
        f"{BASE_URL}/wholesale-prices-monthly"
        f"?report_mode=Statewise&commodity={commodity_id}"
        f"&year={year}&month={month}&state=32&export=false"
    )

    try:
        r = requests.get(price_url, headers=HEADERS, timeout=30)
        print("Price HTTP:", r.status_code)

        if r.status_code == 200:
            data = r.json()
            key = f"prices_november_{year}"

            row = next(
                (x for x in data.get("rows", [])
                 if x.get("state") == "Telangana"),
                {}
            )
            print("Telangana price:", row.get(key))
        else:
            print("Price response:", r.text[:200])

    except Exception as e:
        print("Price error:", e)

    arrivals_url = (
        f"{BASE_URL}/wholesale-arrivals-monthly"
        f"?report_mode=MarketwiseAll&commodity={commodity_id}"
        f"&year={year}&month={month}&state=32&export=false"
    )

    try:
        r = requests.get(arrivals_url, headers=HEADERS, timeout=30)
        print("Arrivals HTTP:", r.status_code)

        if r.status_code == 200:
            data = r.json()
            key = f"arrivals_november_{year}"
            print("Total arrivals:", data.get("total", {}).get(key))
        else:
            print("Arrivals response:", r.text[:200])

    except Exception as e:
        print("Arrivals error:", e)
