
import requests

BASE_URL = "https://api.agmarknet.gov.in/v1/price-trend"

HEADERS = {
    "Accept": "application/json, text/plain, */*",
    "Origin": "https://agmarknet.gov.in",
    "Referer": "https://agmarknet.gov.in/",
    "User-Agent": "Mozilla/5.0"
}

params = {
    "report_mode": "MarketwiseAll",
    "commodity": 35,
    "year": 2020,
    "month": 4,
    "state": 32,
    "export": "false"
}

url = BASE_URL + "/wholesale-arrivals-monthly"

response = requests.get(
    url, headers=HEADERS, params=params, timeout=30
)

print("HTTP STATUS:", response.status_code)

data = response.json()

print("\nTOP-LEVEL KEYS:", list(data.keys()))

print("\nSUCCESS:", data.get("success"))
print("MESSAGE:", data.get("message"))

print("\nTOTAL OBJECT:")
print(data.get("total"))

rows = data.get("rows", [])

arrival_key = "arrivals_april_2020"

available = [
    row for row in rows
    if row.get(arrival_key) is not None
]

print("\nTOTAL MARKETS:", len(rows))
print("MARKETS WITH APRIL ARRIVALS:", len(available))

print("\nFIRST 10 AVAILABLE MARKET VALUES:")

for row in available[:10]:
    print(row.get("market"), ":", row.get(arrival_key))
