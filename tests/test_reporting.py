
import sys
import csv
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from reporting import generate_revenue_report


def create_report_csv(tmp_path, bookings):
    file_path = tmp_path / "test_revenue.csv"

    fieldnames = [
        "reservation_id",
        "channel_id",
        "room_type",
        "check_in",
        "nights",
        "status",
        "total_price",
        "commission_amount",
        "net_revenue"
    ]

    with open(file_path, "w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(bookings)

    return file_path


def test_revenue_report_calculation(tmp_path):
    bookings = [
        {
            "reservation_id": "BK001",
            "channel_id": "DIRECT",
            "status": "CONFIRMED",
            "total_price": "10000",
            "commission_amount": "0",
            "net_revenue": "10000"
        },
        {
            "reservation_id": "BK002",
            "channel_id": "OTA_A",
            "status": "CONFIRMED",
            "total_price": "10000",
            "commission_amount": "1800",
            "net_revenue": "8200"
        }
    ]

    file_path = create_report_csv(tmp_path, bookings)
    report = generate_revenue_report(file_path)

    assert report["total_bookings"] == 2
    assert report["priced_bookings"] == 2
    assert report["gross_revenue"] == 20000
    assert report["total_commission"] == 1800
    assert report["net_revenue"] == 18200


def test_cancelled_booking_excluded(tmp_path):
    bookings = [
        {
            "reservation_id": "BK001",
            "channel_id": "DIRECT",
            "status": "CONFIRMED",
            "total_price": "5000",
            "commission_amount": "0",
            "net_revenue": "5000"
        },
        {
            "reservation_id": "BK002",
            "channel_id": "OTA_A",
            "status": "CANCELLED",
            "total_price": "8000",
            "commission_amount": "1440",
            "net_revenue": "6560"
        }
    ]

    file_path = create_report_csv(tmp_path, bookings)
    report = generate_revenue_report(file_path)

    assert report["total_bookings"] == 1
    assert report["gross_revenue"] == 5000
    assert report["net_revenue"] == 5000


def test_incomplete_pricing_excluded(tmp_path):
    bookings = [
        {
            "reservation_id": "BK001",
            "channel_id": "DIRECT",
            "status": "CONFIRMED",
            "total_price": "",
            "commission_amount": "",
            "net_revenue": ""
        }
    ]

    file_path = create_report_csv(tmp_path, bookings)
    report = generate_revenue_report(file_path)

    assert report["total_bookings"] == 1
    assert report["priced_bookings"] == 0
    assert report["gross_revenue"] == 0
    assert report["net_revenue"] == 0


def test_channel_wise_revenue(tmp_path):
    bookings = [
        {
            "reservation_id": "BK001",
            "channel_id": "DIRECT",
            "status": "CONFIRMED",
            "total_price": "6000",
            "commission_amount": "0",
            "net_revenue": "6000"
        },
        {
            "reservation_id": "BK002",
            "channel_id": "OTA_B",
            "status": "CONFIRMED",
            "total_price": "10000",
            "commission_amount": "2200",
            "net_revenue": "7800"
        }
    ]

    file_path = create_report_csv(tmp_path, bookings)
    report = generate_revenue_report(file_path)

    assert report["channel_report"]["DIRECT"]["gross"] == 6000
    assert report["channel_report"]["OTA_B"]["commission"] == 2200
    assert report["channel_report"]["OTA_B"]["net"] == 7800


def test_no_confirmed_bookings(tmp_path):
    bookings = [
        {
            "reservation_id": "BK001",
            "channel_id": "DIRECT",
            "status": "CANCELLED",
            "total_price": "5000",
            "commission_amount": "0",
            "net_revenue": "5000"
        }
    ]

    file_path = create_report_csv(tmp_path, bookings)
    report = generate_revenue_report(file_path)

    assert report["total_bookings"] == 0
    assert report["priced_bookings"] == 0
    assert report["gross_revenue"] == 0
    assert report["total_commission"] == 0
    assert report["net_revenue"] == 0
