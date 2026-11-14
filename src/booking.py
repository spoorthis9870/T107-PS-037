
from datetime import datetime, timedelta
from uuid import uuid4
import csv
from pathlib import Path


def generate_booking_id():
    """Generate a unique booking ID."""
    return "BK-" + uuid4().hex[:8].upper()


def validate_dates(check_in, nights):
    """Validate check-in date and number of nights."""
    try:
        date = datetime.strptime(check_in, "%Y-%m-%d").date()
        nights = int(nights)

        if nights <= 0:
            return False, "Nights must be greater than zero"

        check_out = date + timedelta(days=nights)
        return True, check_out.isoformat()

    except (ValueError, TypeError):
        return False, "Invalid check-in date or nights"


def validate_room_type(room_type, room_types):
    """Check whether the requested room type exists."""
    for room in room_types:
        if room.get("room_type") == room_type:
            return True, "Valid room type"

    return False, "Invalid room type"


def check_room_availability(
    room_type,
    check_in,
    nights,
    room_types,
    existing_bookings
):
    """Check physical room availability for the requested dates."""

    valid, message = validate_dates(check_in, nights)

    if not valid:
        return False, message

    valid, message = validate_room_type(room_type, room_types)

    if not valid:
        return False, message

    room = next(
        r for r in room_types
        if r.get("room_type") == room_type
    )

    try:
        total_rooms = int(room.get("physical_rooms", 0))
        start = datetime.strptime(check_in, "%Y-%m-%d").date()
        end = start + timedelta(days=int(nights))
    except (ValueError, TypeError):
        return False, "Invalid room configuration"

    if total_rooms <= 0:
        return False, "No physical rooms available"

    occupied = 0

    for booking in existing_bookings:
        if booking.get("room_type") != room_type:
            continue

        if booking.get("status", "CONFIRMED") not in (
            "CONFIRMED", "CHECKED_IN"
        ):
            continue

        try:
            booking_start = datetime.strptime(
                booking["check_in"], "%Y-%m-%d"
            ).date()

            booking_end = booking_start + timedelta(
                days=int(booking["nights"])
            )
        except (ValueError, TypeError, KeyError):
            continue

        if start < booking_end and end > booking_start:
            occupied += 1

    if occupied >= total_rooms:
        return False, "No physical rooms available"

    return True, "Room available"


def check_allotment(
    channel_id,
    room_type,
    check_in,
    nights,
    allotments,
    existing_bookings
):
    """Check channel allotment availability for every requested night."""

    valid, message = validate_dates(check_in, nights)

    if not valid:
        return False, message

    try:
        start = datetime.strptime(check_in, "%Y-%m-%d").date()
        nights = int(nights)
    except (ValueError, TypeError):
        return False, "Invalid dates"

    matching_allotments = []

    for allotment in allotments:
        if (
            allotment.get("channel_id") == channel_id
            and allotment.get("room_type") == room_type
        ):
            matching_allotments.append(allotment)

    if not matching_allotments:
        return False, "No allotment configured for this channel"

    for i in range(nights):
        current_date = start + timedelta(days=i)

        matching = None

        for allotment in matching_allotments:
            try:
                from_date = datetime.strptime(
                    allotment["from_date"], "%Y-%m-%d"
                ).date()

                to_date = datetime.strptime(
                    allotment["to_date"], "%Y-%m-%d"
                ).date()
            except (ValueError, TypeError, KeyError):
                continue

            if from_date <= current_date <= to_date:
                matching = allotment
                break

        if matching is None:
            return False, f"No allotment for {current_date}"

        try:
            total_allotment = int(matching["rooms_per_night"])
        except (ValueError, TypeError, KeyError):
            return False, "Invalid allotment configuration"

        booked = 0

        for booking in existing_bookings:
            if (
                booking.get("channel_id") != channel_id
                or booking.get("room_type") != room_type
                or booking.get("status", "CONFIRMED")
                not in ("CONFIRMED", "CHECKED_IN")
            ):
                continue

            try:
                booking_start = datetime.strptime(
                    booking["check_in"], "%Y-%m-%d"
                ).date()

                booking_end = booking_start + timedelta(
                    days=int(booking["nights"])
                )
            except (ValueError, TypeError, KeyError):
                continue

            if booking_start <= current_date < booking_end:
                booked += 1

        if booked >= total_allotment:
            return False, f"Allotment exhausted for {current_date}"

    return True, "Allotment available"


def create_booking(
    reservation_id,
    channel_id,
    room_type,
    check_in,
    nights,
    room_types,
    existing_bookings,
    allotments
):
    """Validate and create a hotel reservation."""

    valid, message = validate_dates(check_in, nights)

    if not valid:
        return {"status": "REJECTED", "message": message}

    valid, message = validate_room_type(room_type, room_types)

    if not valid:
        return {"status": "REJECTED", "message": message}

    valid, message = check_room_availability(
        room_type,
        check_in,
        nights,
        room_types,
        existing_bookings
    )

    if not valid:
        return {"status": "REJECTED", "message": message}

    valid, message = check_allotment(
        channel_id,
        room_type,
        check_in,
        nights,
        allotments,
        existing_bookings
    )

    if not valid:
        return {"status": "REJECTED", "message": message}

    booking = {
        "reservation_id": reservation_id,
        "channel_id": channel_id,
        "room_type": room_type,
        "check_in": check_in,
        "nights": str(nights),
        "status": "CONFIRMED"
    }

    existing_bookings.append(booking)

    return booking


def save_booking(booking):
    """Save booking with complete revenue details."""

    data_folder = Path(__file__).parent.parent / "data"
    file_path = data_folder / "on_the_books.csv"

    with open(file_path, "r", newline="", encoding="utf-8") as file:
        reader = csv.DictReader(file)
        fieldnames = list(reader.fieldnames or [])
        existing_bookings = list(reader)

    for key in booking.keys():
        if key not in fieldnames:
            fieldnames.append(key)

    existing_bookings = [
        {key: value for key, value in row.items() if key is not None}
        for row in existing_bookings
    ]

    with open(file_path, "w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(
            file,
            fieldnames=fieldnames,
            extrasaction="ignore"
        )
        writer.writeheader()
        writer.writerows(existing_bookings)

    with open(file_path, "a", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=fieldnames)
        writer.writerow(booking)

    print("Booking saved successfully!")


def cancel_booking(reservation_id, file_path=None):
    """Cancel an existing confirmed booking."""

    if file_path is None:
        data_folder = Path(__file__).parent.parent / "data"
        file_path = data_folder / "on_the_books.csv"

    with open(file_path, "r", newline="", encoding="utf-8") as file:
        reader = csv.DictReader(file)
        fieldnames = reader.fieldnames
        bookings = list(reader)

    for booking in bookings:
        if booking["reservation_id"].strip() == reservation_id.strip():

            if booking["status"] != "CONFIRMED":
                return False, "Booking is already cancelled or inactive"

            booking["status"] = "CANCELLED"

            with open(file_path, "w", newline="", encoding="utf-8") as file:
                writer = csv.DictWriter(file, fieldnames=fieldnames)
                writer.writeheader()
                writer.writerows(bookings)

            return True, "Booking cancelled successfully!"

    return False, "Reservation ID not found"


def search_booking(reservation_id, file_path=None):
    """Search for a booking using its reservation ID."""

    if file_path is None:
        data_folder = Path(__file__).parent.parent / "data"
        file_path = data_folder / "on_the_books.csv"

    with open(file_path, "r", newline="", encoding="utf-8") as file:
        reader = csv.DictReader(file)

        for booking in reader:
            if booking["reservation_id"].strip() == reservation_id.strip():
                return booking, "Booking found successfully!"

    return None, "Reservation ID not found"


def get_all_bookings(file_path=None):
    """Return all bookings from the CSV file."""

    if file_path is None:
        data_folder = Path(__file__).parent.parent / "data"
        file_path = data_folder / "on_the_books.csv"

    with open(file_path, "r", newline="", encoding="utf-8") as file:
        reader = csv.DictReader(file)
        bookings = list(reader)

    return bookings


def modify_booking(
    reservation_id,
    new_check_in,
    new_nights,
    new_room_type,
    room_types,
    allotments,
    file_path=None
):
    """Modify an existing confirmed booking."""

    if file_path is None:
        data_folder = Path(__file__).parent.parent / "data"
        file_path = data_folder / "on_the_books.csv"

    with open(file_path, "r", newline="", encoding="utf-8") as file:
        reader = csv.DictReader(file)
        fieldnames = reader.fieldnames
        bookings = list(reader)

    target_booking = None

    for booking in bookings:
        if booking["reservation_id"].strip() == reservation_id.strip():
            target_booking = booking
            break

    if target_booking is None:
        return False, "Reservation ID not found"

    if target_booking["status"] != "CONFIRMED":
        return False, "Only confirmed bookings can be modified"

    valid, message = validate_dates(new_check_in, new_nights)

    if not valid:
        return False, message

    valid, message = validate_room_type(new_room_type, room_types)

    if not valid:
        return False, message

    other_bookings = [
        item for item in bookings
        if item["reservation_id"].strip() != reservation_id.strip()
    ]

    available, message = check_room_availability(
        new_room_type,
        new_check_in,
        new_nights,
        room_types,
        other_bookings
    )

    if not available:
        return False, message

    available, message = check_allotment(
        target_booking["channel_id"],
        new_room_type,
        new_check_in,
        new_nights,
        allotments,
        other_bookings
    )

    if not available:
        return False, message

    target_booking["check_in"] = new_check_in
    target_booking["nights"] = str(new_nights)
    target_booking["room_type"] = new_room_type

    target_booking["total_price"] = ""
    target_booking["commission_amount"] = ""
    target_booking["net_revenue"] = ""

    with open(file_path, "w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(bookings)

    return True, "Booking modified successfully!"

