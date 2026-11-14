
import csv
from collections import defaultdict


def generate_monthly_report(file_path):

    monthly_data = defaultdict(lambda: {
        "bookings": 0,
        "gross": 0.0,
        "commission": 0.0,
        "net": 0.0
    })

    with open(file_path, "r", newline="", encoding="utf-8") as file:
        reader = csv.DictReader(file)

        for booking in reader:

            if booking.get("status") != "CONFIRMED":
                continue

            try:
                month = booking["check_in"][:7]

                gross = float(booking.get("total_price") or 0)
                commission = float(
                    booking.get("commission_amount") or 0
                )
                net = float(booking.get("net_revenue") or 0)

            except (ValueError, TypeError, KeyError):
                continue

            monthly_data[month]["bookings"] += 1
            monthly_data[month]["gross"] += gross
            monthly_data[month]["commission"] += commission
            monthly_data[month]["net"] += net

    print("\n================================")
    print("       MONTHLY REVENUE REPORT")
    print("================================")

    for month, data in sorted(monthly_data.items()):

        print("\nMonth:", month)
        print("Bookings:", data["bookings"])
        print("Gross Revenue: ₹", round(data["gross"], 2))
        print("Commission: ₹", round(data["commission"], 2))
        print("Net Revenue: ₹", round(data["net"], 2))

    return monthly_data
