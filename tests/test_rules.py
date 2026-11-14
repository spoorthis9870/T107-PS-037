import sys
from pathlib import Path

sys.path.insert(
    0,
    str(Path(__file__).parent.parent / "src")
)

from booking import (
    validate_dates,
    validate_room_type,
    check_room_availability,
    check_allotment,
    create_booking
)

def test_valid_dates():
    assert validate_dates("2028-02-10", 2)[0] == True


def test_invalid_dates():
    assert validate_dates("2028-02-10", 0)[0] == False


def test_valid_room_type():
    rooms = [
        {"room_type": "RT-STD"},
        {"room_type": "RT-DLX"}
    ]

    assert validate_room_type("RT-STD", rooms)[0] == True


def test_invalid_room_type():
    rooms = [
        {"room_type": "RT-STD"}
    ]

    assert validate_room_type("RT-XXX", rooms)[0] == False


from booking import check_room_availability, check_allotment


def test_room_available():
    rooms = [
        {"room_type": "RT-STD", "physical_rooms": 10}
    ]

    bookings = []

    result, message = check_room_availability(
        "RT-STD",
        "2028-02-10",
        2,
        rooms,
        bookings
    )

    assert result == True


def test_room_unavailable():
    rooms = [
        {"room_type": "RT-STD", "physical_rooms": 1}
    ]

    bookings = [
        {
            "room_type": "RT-STD",
            "check_in": "2028-02-10",
            "nights": 2,
            "status": "CONFIRMED"
        }
    ]

    result, message = check_room_availability(
        "RT-STD",
        "2028-02-10",
        2,
        rooms,
        bookings
    )

    assert result == False


def test_allotment_available():
    allotments = [
        {
            "channel_id": "DIRECT",
            "room_type": "RT-STD",
            "from_date": "2028-02-01",
            "to_date": "2028-02-28",
            "rooms_per_night": 5
        }
    ]

    bookings = []

    result, message = check_allotment(
        "DIRECT",
        "RT-STD",
        "2028-02-10",
        2,
        allotments,
        bookings
    )

    assert result == True


def test_allotment_exhausted():
    allotments = [
        {
            "channel_id": "DIRECT",
            "room_type": "RT-STD",
            "from_date": "2028-02-01",
            "to_date": "2028-02-28",
            "rooms_per_night": 1
        }
    ]

    bookings = [
        {
            "channel_id": "DIRECT",
            "room_type": "RT-STD",
            "check_in": "2028-02-10",
            "nights": 2,
            "status": "CONFIRMED"
        }
    ]

    result, message = check_allotment(
        "DIRECT",
        "RT-STD",
        "2028-02-10",
        2,
        allotments,
        bookings
    )

    assert result == False



if __name__ == "__main__":
    test_valid_dates()
    test_invalid_dates()
    test_valid_room_type()
    test_invalid_room_type()
    test_room_available()
    test_room_unavailable()
    test_allotment_available()
    test_allotment_exhausted()

    print("All 8 tests passed successfully!")
