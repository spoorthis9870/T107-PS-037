
import csv


def generate_revenue_report(file_path):

    with open(file_path, "r", newline="", encoding="utf-8") as file:
        reader = csv.DictReader(file)
        bookings = list(reader)

    total_bookings = 0
    priced_bookings = 0
    gross_revenue = 0.0
    total_commission = 0.0
    net_revenue = 0.0

    channel_report = {}

    for booking in bookings:

        if booking.get("status") != "CONFIRMED":
            continue

        total_bookings += 1

        channel = booking.get("channel_id", "UNKNOWN")

        if channel not in channel_report:
            channel_report[channel] = {
                "bookings": 0,
                "gross": 0.0,
                "commission": 0.0,
                "net": 0.0
            }

        channel_report[channel]["bookings"] += 1

        try:
            gross = float(booking.get("total_price") or 0)

            commission_value = booking.get("commission_amount")
            net_value = booking.get("net_revenue")

            # Skip incomplete revenue records
            if commission_value in (None, "") or net_value in (None, ""):
                continue

            commission = float(commission_value)
            net = float(net_value)

        except (ValueError, TypeError):
            continue

        priced_bookings += 1

        gross_revenue += gross
        total_commission += commission
        net_revenue += net

        channel_report[channel]["gross"] += gross
        channel_report[channel]["commission"] += commission
        channel_report[channel]["net"] += net

    print("\n================================")
    print("       HOTEL REVENUE REPORT")
    print("================================")

    print("Total Confirmed Bookings:", total_bookings)
    print("Bookings with Recorded Pricing:", priced_bookings)

    print("Gross Revenue: ₹", round(gross_revenue, 2))
    print("Total Commission: ₹", round(total_commission, 2))
    print("Net Hotel Revenue: ₹", round(net_revenue, 2))

    print("\nCHANNEL-WISE REVENUE")
    print("--------------------------------")

    for channel, data in channel_report.items():

        print("\nChannel:", channel)
        print("Bookings:", data["bookings"])
        print("Gross Revenue: ₹", round(data["gross"], 2))
        print("Commission: ₹", round(data["commission"], 2))
        print("Net Revenue: ₹", round(data["net"], 2))

    return {
        "total_bookings": total_bookings,
        "priced_bookings": priced_bookings,
        "gross_revenue": round(gross_revenue, 2),
        "total_commission": round(total_commission, 2),
        "net_revenue": round(net_revenue, 2),
        "channel_report": channel_report
    }
