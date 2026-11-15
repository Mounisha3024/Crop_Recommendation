
import os
import pandas as pd
import matplotlib.pyplot as plt

# Read historical AGMARKNET data
df = pd.read_csv("agmarknet_history_2020.csv")

# Convert data columns into numeric values
df["Month"] = pd.to_numeric(df["Month"], errors="coerce")
df["Price_Per_Quintal"] = pd.to_numeric(
    df["Price_Per_Quintal"], errors="coerce"
)
df["Total_Arrivals"] = pd.to_numeric(
    df["Total_Arrivals"], errors="coerce"
)

# Month names
months = list(range(1, 13))
month_names = [
    "Jan", "Feb", "Mar", "Apr", "May", "Jun",
    "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"
]

# Create output directory
output_folder = os.path.join(
    os.path.dirname(os.path.abspath(__file__)),
    "market_analysis_charts"
)
os.makedirs(output_folder, exist_ok=True)

# Analyze each crop
for crop in df["Crop"].dropna().unique():

    crop_data = df[df["Crop"] == crop].set_index("Month")
    monthly_data = crop_data.reindex(months)

    print(f"\n========== {crop} ==========")

    print(
        "Price records:",
        monthly_data["Price_Per_Quintal"].count()
    )
    print(
        "Arrivals records:",
        monthly_data["Total_Arrivals"].count()
    )

    # Price trend chart
    plt.figure(figsize=(10, 5))
    plt.plot(
        months,
        monthly_data["Price_Per_Quintal"],
        marker="o"
    )
    available = monthly_data["Price_Per_Quintal"].count()

    plt.title(
       f"{crop} - Monthly Price Trend (Telangana, 2020)\n"
       f"Data available: {available}/12 months | Source: AGMARKNET"
    )

    plt.xlabel("Month")
    plt.ylabel("Price (Rs. per Quintal)")
    plt.xticks(months, month_names)
    plt.grid(True)

    plt.tight_layout()
    plt.savefig(
        os.path.join(
            output_folder,
            f"{crop.lower()}_price_2020.png"
        )
    )
    plt.close()

    # Market arrivals chart
    plt.figure(figsize=(10, 5))
    plt.plot(
        months,
        monthly_data["Total_Arrivals"],
        marker="o"
    )
    plt.title(f"{crop} - Monthly Market Arrivals (2020)")
    plt.xlabel("Month")
    plt.ylabel("Arrivals (as reported by AGMARKNET)")
    plt.xticks(months, month_names)
    plt.grid(True)

    plt.tight_layout()
    plt.savefig(
        os.path.join(
            output_folder,
            f"{crop.lower()}_arrivals_2020.png"
        )
    )
    plt.close()

    print(f"{crop} charts generated successfully!")

print("\nMarket analysis completed!")
print("Charts saved in:", output_folder)
