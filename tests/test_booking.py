
import sys
from pathlib import Path
import csv


sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from booking import (
    validate_dates,
    validate_room_type,
    check_room_availability,
    check_allotment,
    create_booking,
    modify_booking,
    cancel_booking,
    search_booking,
    get_all_bookings
)

# Sample test data
ROOM_TYPES = [
    {"room_type": "RT-STD", "physical_rooms": "5"}
]

ALLOTMENTS = [
    {
        "channel_id": "DIRECT",
        "room_type": "RT-STD",
        "from_date": "2028-01-01",
        "to_date": "2028-12-31",
        "rooms_per_night": "3"
    }
]

BOOKINGS = []


def test_valid_dates():
    valid, result = validate_dates("2028-02-10", 2)
    assert valid is True
    assert result == "2028-02-12"


def test_invalid_dates():
    valid, message = validate_dates("invalid-date", 2)
    assert valid is False


def test_zero_nights():
    valid, message = validate_dates("2028-02-10", 0)
    assert valid is False


def test_valid_room_type():
    valid, message = validate_room_type("RT-STD", ROOM_TYPES)
    assert valid is True


def test_invalid_room_type():
    valid, message = validate_room_type("RT-DELUXE", ROOM_TYPES)
    assert valid is False


def test_room_available():
    valid, message = check_room_availability(
        "RT-STD",
        "2028-02-10",
        2,
        ROOM_TYPES,
        BOOKINGS
    )
    assert valid is True


def test_allotment_available():
    valid, message = check_allotment(
        "DIRECT",
        "RT-STD",
        "2028-02-10",
        2,
        ALLOTMENTS,
        BOOKINGS
    )
    assert valid is True


def test_create_booking():
    bookings = []

    result = create_booking(
        "BK-TEST001",
        "DIRECT",
        "RT-STD",
        "2028-02-10",
        2,
        ROOM_TYPES,
        bookings,
        ALLOTMENTS
    )

    assert result["status"] == "CONFIRMED"
    assert len(bookings) == 1

def test_no_physical_rooms_available():
    bookings = [
        {
            "room_type": "RT-STD",
            "check_in": "2028-02-10",
            "nights": "2",
            "status": "CONFIRMED"
        }
    ]

    rooms = [
        {"room_type": "RT-STD", "physical_rooms": "1"}
    ]

    valid, message = check_room_availability(
        "RT-STD",
        "2028-02-10",
        2,
        rooms,
        bookings
    )

    assert valid is False
    assert message == "No physical rooms available"


def test_allotment_exhausted():
    bookings = [
        {
            "channel_id": "DIRECT",
            "room_type": "RT-STD",
            "check_in": "2028-02-10",
            "nights": "2",
            "status": "CONFIRMED"
        },
        {
            "channel_id": "DIRECT",
            "room_type": "RT-STD",
            "check_in": "2028-02-10",
            "nights": "2",
            "status": "CONFIRMED"
        },
        {
            "channel_id": "DIRECT",
            "room_type": "RT-STD",
            "check_in": "2028-02-10",
            "nights": "2",
            "status": "CONFIRMED"
        }
    ]

    valid, message = check_allotment(
        "DIRECT",
        "RT-STD",
        "2028-02-10",
        2,
        ALLOTMENTS,
        bookings
    )

    assert valid is False
    assert "Allotment exhausted" in message


def test_booking_outside_allotment_period():
    valid, message = check_allotment(
        "DIRECT",
        "RT-STD",
        "2029-02-10",
        2,
        ALLOTMENTS,
        []
    )

    assert valid is False
    assert "No allotment" in message


def test_invalid_booking_rejected():
    bookings = []

    result = create_booking(
        "BK-TEST002",
        "DIRECT",
        "RT-INVALID",
        "2028-02-10",
        2,
        ROOM_TYPES,
        bookings,
        ALLOTMENTS
    )

    assert result["status"] == "REJECTED"
    assert len(bookings) == 0

def test_modify_booking_success():
    bookings = [
        {
            "reservation_id": "BK-TEST003",
            "channel_id": "DIRECT",
            "room_type": "RT-STD",
            "check_in": "2028-02-10",
            "nights": "2",
            "status": "CONFIRMED",
            "total_price": "8400",
            "commission_amount": "0",
            "net_revenue": "8400"
        }
    ]

    from unittest.mock import patch

    with patch("booking.open") as mock_file:
        mock_file.return_value.__enter__.return_value.__iter__.return_value = iter([
            "reservation_id,channel_id,room_type,check_in,nights,status,total_price,commission_amount,net_revenue\n",
            "BK-TEST003,DIRECT,RT-STD,2028-02-10,2,CONFIRMED,8400,0,8400\n"
        ])

        success, message = modify_booking(
            "BK-TEST003",
            "2028-02-12",
            "2",
            "RT-STD",
            ROOM_TYPES,
            ALLOTMENTS
        )

    assert success is True
    assert "successfully" in message.lower()

def create_test_csv(tmp_path, status="CONFIRMED"):
    file_path = tmp_path / "test_bookings.csv"

    bookings = [
        {
            "reservation_id": "BK-TEST003",
            "channel_id": "DIRECT",
            "room_type": "RT-STD",
            "check_in": "2028-02-10",
            "nights": "2",
            "status": status,
            "total_price": "8400",
            "commission_amount": "0",
            "net_revenue": "8400"
        }
    ]

    with open(file_path, "w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=bookings[0].keys())
        writer.writeheader()
        writer.writerows(bookings)

    return file_path

def test_modify_booking_success(tmp_path):
    file_path = create_test_csv(tmp_path)

    success, message = modify_booking(
        "BK-TEST003",
        "2028-02-12",
        2,
        "RT-STD",
        ROOM_TYPES,
        ALLOTMENTS,
        file_path
    )

    assert success is True
    assert message == "Booking modified successfully!"

    with open(file_path, "r", newline="", encoding="utf-8") as file:
        booking = next(csv.DictReader(file))

    assert booking["check_in"] == "2028-02-12"
    assert booking["nights"] == "2"
    assert booking["room_type"] == "RT-STD"
    assert booking["total_price"] == ""


def test_modify_booking_invalid_id(tmp_path):
    file_path = create_test_csv(tmp_path)

    success, message = modify_booking(
        "INVALID-ID", "2028-02-12", 2,
        "RT-STD", ROOM_TYPES, ALLOTMENTS, file_path
    )

    assert success is False
    assert message == "Reservation ID not found"


def test_modify_cancelled_booking(tmp_path):
    file_path = create_test_csv(tmp_path, status="CANCELLED")

    success, message = modify_booking(
        "BK-TEST003", "2028-02-12", 2,
        "RT-STD", ROOM_TYPES, ALLOTMENTS, file_path
    )

    assert success is False
    assert message == "Only confirmed bookings can be modified"


def test_modify_booking_invalid_room_type(tmp_path):
    file_path = create_test_csv(tmp_path)

    success, message = modify_booking(
        "BK-TEST003", "2028-02-12", 2,
        "RT-INVALID", ROOM_TYPES, ALLOTMENTS, file_path
    )

    assert success is False
    assert message == "Invalid room type"


def test_modify_booking_exhausted_allotment(tmp_path):
    file_path = create_test_csv(tmp_path)

    bookings = [
        {
            "channel_id": "DIRECT",
            "room_type": "RT-STD",
            "check_in": "2028-02-12",
            "nights": "2",
            "status": "CONFIRMED"
        }
        for _ in range(3)
    ]

    with open(file_path, "r", newline="", encoding="utf-8") as file:
        original = list(csv.DictReader(file))

    with open(file_path, "w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=original[0].keys())
        writer.writeheader()
        writer.writerows(original + bookings)

    success, message = modify_booking(
        "BK-TEST003", "2028-02-12", 2,
        "RT-STD", ROOM_TYPES, ALLOTMENTS, file_path
    )

    assert success is False
    assert "Allotment exhausted" in message

def test_cancel_booking_success(tmp_path):
    file_path = create_test_csv(tmp_path)

    result = cancel_booking("BK-TEST003", file_path)

    assert result[0] is True

    with open(file_path, "r", newline="", encoding="utf-8") as file:
        booking = next(csv.DictReader(file))

    assert booking["status"] == "CANCELLED"


def test_cancel_booking_invalid_id(tmp_path):
    file_path = create_test_csv(tmp_path)

    result = cancel_booking("INVALID-ID", file_path)

    assert result[0] is False

def test_search_booking_success(tmp_path):
    file_path = create_test_csv(tmp_path)

    booking, message = search_booking("BK-TEST003", file_path)

    assert booking is not None
    assert booking["reservation_id"] == "BK-TEST003"
    assert message == "Booking found successfully!"

def test_search_booking_not_found(tmp_path):
    file_path = create_test_csv(tmp_path)

    booking, message = search_booking("INVALID-ID", file_path)

    assert booking is None
    assert message == "Reservation ID not found"

def test_get_all_bookings(tmp_path):
    file_path = create_test_csv(tmp_path)

    bookings = get_all_bookings(file_path)

    assert len(bookings) == 1
    assert bookings[0]["reservation_id"] == "BK-TEST003"