
import sys
import csv
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from monthly_report import generate_monthly_report


def create_monthly_csv(tmp_path, bookings):
    file_path = tmp_path / "monthly_test.csv"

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


def test_monthly_revenue_calculation(tmp_path):
    bookings = [
        {
            "reservation_id": "BK001",
            "check_in": "2028-02-01",
            "status": "CONFIRMED",
            "total_price": "10000",
            "commission_amount": "1800",
            "net_revenue": "8200"
        },
        {
            "reservation_id": "BK002",
            "check_in": "2028-02-10",
            "status": "CONFIRMED",
            "total_price": "5000",
            "commission_amount": "0",
            "net_revenue": "5000"
        }
    ]

    file_path = create_monthly_csv(tmp_path, bookings)
    report = generate_monthly_report(file_path)

    assert report["2028-02"]["bookings"] == 2
    assert report["2028-02"]["gross"] == 15000
    assert report["2028-02"]["commission"] == 1800
    assert report["2028-02"]["net"] == 13200


def test_multiple_months(tmp_path):
    bookings = [
        {
            "reservation_id": "BK001",
            "check_in": "2028-02-01",
            "status": "CONFIRMED",
            "total_price": "10000",
            "commission_amount": "0",
            "net_revenue": "10000"
        },
        {
            "reservation_id": "BK002",
            "check_in": "2028-03-05",
            "status": "CONFIRMED",
            "total_price": "8000",
            "commission_amount": "1440",
            "net_revenue": "6560"
        }
    ]

    file_path = create_monthly_csv(tmp_path, bookings)
    report = generate_monthly_report(file_path)

    assert "2028-02" in report
    assert "2028-03" in report
    assert report["2028-02"]["gross"] == 10000
    assert report["2028-03"]["gross"] == 8000


def test_cancelled_booking_excluded(tmp_path):
    bookings = [
        {
            "reservation_id": "BK001",
            "check_in": "2028-02-01",
            "status": "CONFIRMED",
            "total_price": "5000",
            "commission_amount": "0",
            "net_revenue": "5000"
        },
        {
            "reservation_id": "BK002",
            "check_in": "2028-02-05",
            "status": "CANCELLED",
            "total_price": "8000",
            "commission_amount": "1440",
            "net_revenue": "6560"
        }
    ]

    file_path = create_monthly_csv(tmp_path, bookings)
    report = generate_monthly_report(file_path)

    assert report["2028-02"]["bookings"] == 1
    assert report["2028-02"]["gross"] == 5000


def test_incomplete_pricing_defaults_to_zero(tmp_path):
    bookings = [
        {
            "reservation_id": "BK001",
            "check_in": "2028-02-01",
            "status": "CONFIRMED",
            "total_price": "",
            "commission_amount": "",
            "net_revenue": ""
        }
    ]

    file_path = create_monthly_csv(tmp_path, bookings)
    report = generate_monthly_report(file_path)

    assert report["2028-02"]["bookings"] == 1
    assert report["2028-02"]["gross"] == 0
    assert report["2028-02"]["commission"] == 0
    assert report["2028-02"]["net"] == 0


def test_empty_monthly_report(tmp_path):
    bookings = []

    file_path = create_monthly_csv(tmp_path, bookings)
    report = generate_monthly_report(file_path)

    assert len(report) == 0
