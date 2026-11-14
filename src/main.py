
import csv
from pathlib import Path

from monthly_report import generate_monthly_report

from booking import (
    create_booking,
    generate_booking_id,
    check_allotment,
    check_room_availability,
    save_booking,
    cancel_booking,
    search_booking,
    get_all_bookings,
    modify_booking
)

from pricing import (
    calculate_total_price,
    calculate_net_revenue
)

from reporting import generate_revenue_report


# =================================
# FILE PATHS
# =================================

DATA_FOLDER = Path(__file__).parent.parent / "data"
BOOKINGS_FILE = DATA_FOLDER / "on_the_books.csv"

BOOKING_FIELDS = [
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


# =================================
# LOAD CSV FILES
# =================================

def load_csv(filename):
    file_path = DATA_FOLDER / filename

    with open(file_path, "r", newline="", encoding="utf-8") as file:
        reader = csv.DictReader(file)
        return list(reader)


def refresh_bookings():
    return load_csv("on_the_books.csv")


def save_all_bookings(bookings):
    with open(
        BOOKINGS_FILE,
        "w",
        newline="",
        encoding="utf-8"
    ) as file:

        writer = csv.DictWriter(
            file,
            fieldnames=BOOKING_FIELDS
        )

        writer.writeheader()
        writer.writerows(bookings)


# =================================
# BOOKING CREATION
# =================================

def create_new_booking(room_types, seasons, channels, allotments):

    print("\nSELECT BOOKING CHANNEL")
    print("1. DIRECT (0% commission)")
    print("2. OTA_A (18% commission)")
    print("3. OTA_B (22% commission)")

    channel_options = {
        "1": "DIRECT",
        "2": "OTA_A",
        "3": "OTA_B"
    }

    choice = input("Enter your choice (1-3): ").strip()

    if choice not in channel_options:
        print("Invalid channel selection.")
        return None

    channel_id = channel_options[choice]

    print("Selected Channel:", channel_id)

    existing_bookings = refresh_bookings()

    booking = create_booking(
        generate_booking_id(),
        channel_id,
        "RT-STD",
        "2028-02-10",
        2,
        room_types,
        existing_bookings,
        allotments
    )

    print("\nFinal Booking Result:")
    print(booking)

    if booking["status"] != "CONFIRMED":
        print("Booking was not confirmed.")
        return None

    # Calculate price before saving
    total_price, message = calculate_total_price(
        booking["room_type"],
        booking["check_in"],
        booking["nights"],
        room_types,
        seasons
    )

    if total_price is None:
        print("Pricing Error:", message)
        print("Booking was not saved.")
        return None

    net_revenue, message = calculate_net_revenue(
        total_price,
        booking["channel_id"],
        channels
    )

    if net_revenue is None:
        print("Revenue Error:", message)
        print("Booking was not saved.")
        return None

    commission = round(total_price - net_revenue, 2)

    booking["total_price"] = total_price
    booking["commission_amount"] = commission
    booking["net_revenue"] = net_revenue

    # Save only after all calculations succeed
    save_booking(booking)

    print("\nBOOKING REVENUE")
    print("------------------------------")
    print("Total Price: ₹", total_price)
    print("Commission: ₹", commission)
    print("Net Revenue: ₹", net_revenue)

    print("\nBooking saved successfully!")
    print("Reservation ID:", booking["reservation_id"])

    return booking


# =================================
# BOOKING MODIFICATION
# =================================

def modify_existing_booking(room_types, seasons, channels, allotments):

    print("\nBOOKING MODIFICATION")

    modify_choice = input(
        "Do you want to modify a booking? (y/n): "
    ).strip().lower()

    if modify_choice != "y":
        return

    reservation_id = input("Enter Reservation ID: ").strip()

    new_check_in = input(
        "Enter new check-in date (YYYY-MM-DD): "
    ).strip()

    new_nights_input = input(
        "Enter new number of nights: "
    ).strip()

    new_room_type = input(
        "Enter new room type: "
    ).strip().upper()

    # Validate nights before proceeding
    try:
        new_nights = int(new_nights_input)

        if new_nights <= 0:
            print("Number of nights must be greater than zero.")
            return

    except ValueError:
        print("Please enter a valid number of nights.")
        return

    # Find original booking to preserve its channel
    original_booking, message = search_booking(reservation_id)

    if original_booking is None:
        print(message)
        return

    if original_booking["status"] != "CONFIRMED":
        print("Only confirmed bookings can be modified.")
        return

    original_channel = original_booking["channel_id"]

    # Calculate new pricing before changing the booking
    try:
        new_total_price, price_message = calculate_total_price(
            new_room_type,
            new_check_in,
            new_nights,
            room_types,
            seasons
        )

    except (ValueError, TypeError):
        print("Invalid check-in date or booking details.")
        return

    if new_total_price is None:
        print("Pricing Error:", price_message)
        print("Booking was not modified.")
        return

    new_net_revenue, revenue_message = calculate_net_revenue(
        new_total_price,
        original_channel,
        channels
    )

    if new_net_revenue is None:
        print("Revenue Error:", revenue_message)
        print("Booking was not modified.")
        return

    new_commission = round(
        new_total_price - new_net_revenue, 2
    )

    # Modify only after pricing succeeds
    success, message = modify_booking(
        reservation_id,
        new_check_in,
        new_nights,
        new_room_type,
        room_types,
        allotments
    )

    print(message)

    if not success:
        return

    # Update revenue fields in the saved CSV
    all_bookings = refresh_bookings()

    for item in all_bookings:
        if item["reservation_id"].strip() == reservation_id:

            item["total_price"] = str(new_total_price)
            item["commission_amount"] = str(new_commission)
            item["net_revenue"] = str(new_net_revenue)

            break

    save_all_bookings(all_bookings)

    print("\nUPDATED BOOKING DETAILS")
    print("------------------------------")
    print("Reservation ID:", reservation_id)
    print("Channel:", original_channel)
    print("New Check-in:", new_check_in)
    print("New Nights:", new_nights)
    print("New Room Type:", new_room_type)
    print("New Total Price: ₹", new_total_price)
    print("Commission: ₹", new_commission)
    print("Net Revenue: ₹", new_net_revenue)


# =================================
# BOOKING CANCELLATION
# =================================

def cancel_existing_booking():

    print("\nBOOKING CANCELLATION")

    cancel_choice = input(
        "Do you want to cancel a booking? (y/n): "
    ).strip().lower()

    if cancel_choice != "y":
        return

    reservation_id = input("Enter Reservation ID: ").strip()

    success, message = cancel_booking(reservation_id)

    print(message)


# =================================
# VIEW ALL BOOKINGS
# =================================

def view_all_bookings():

    print("\nVIEW ALL BOOKINGS")

    view_choice = input(
        "Do you want to view all bookings? (y/n): "
    ).strip().lower()

    if view_choice != "y":
        return

    all_bookings = refresh_bookings()

    print("\nALL BOOKING DETAILS")
    print("=" * 100)

    if not all_bookings:
        print("No bookings found.")

    else:
        for item in all_bookings:

            print("\nReservation ID:", item["reservation_id"])
            print("Channel:", item["channel_id"])
            print("Room Type:", item["room_type"])
            print("Check-in:", item["check_in"])
            print("Nights:", item["nights"])
            print("Status:", item["status"])
            print("Total Price:", item.get("total_price") or "Not available")
            print("Commission:", item.get("commission_amount") or "Not available")
            print("Net Revenue:", item.get("net_revenue") or "Not available")

    print("=" * 100)


# =================================
# BOOKING SEARCH
# =================================

def search_existing_booking():

    print("\nBOOKING SEARCH")

    search_choice = input(
        "Do you want to search for a booking? (y/n): "
    ).strip().lower()

    if search_choice != "y":
        return

    reservation_id = input("Enter Reservation ID: ").strip()

    found_booking, message = search_booking(reservation_id)

    print(message)

    if found_booking:

        print("\nBOOKING DETAILS")
        print("---------------------------")
        print("Reservation ID:", found_booking["reservation_id"])
        print("Channel:", found_booking["channel_id"])
        print("Room Type:", found_booking["room_type"])
        print("Check-in:", found_booking["check_in"])
        print("Nights:", found_booking["nights"])
        print("Status:", found_booking["status"])
        print("Total Price:", found_booking.get("total_price") or "Not available")
        print("Commission:", found_booking.get("commission_amount") or "Not available")
        print("Net Revenue:", found_booking.get("net_revenue") or "Not available")


# =================================
# CHECK ROOM AVAILABILITY
# =================================

def check_availability(room_types, allotments):

    print("\nROOM AVAILABILITY CHECK")

    latest_bookings = refresh_bookings()

    available, message = check_room_availability(
        "RT-STD",
        "2028-02-10",
        2,
        room_types,
        latest_bookings
    )

    print("Available:", available)
    print("Message:", message)

    print("\nALLOTMENT QUANTITY CHECK")

    allotted, message = check_allotment(
        "DIRECT",
        "RT-STD",
        "2028-02-10",
        2,
        allotments,
        latest_bookings
    )

    print("Available:", allotted)
    print("Message:", message)


# =================================
# GENERATE REPORTS
# =================================

def generate_reports():

    print("\nGenerating Revenue Report...")
    generate_revenue_report(BOOKINGS_FILE)

    print("\nGenerating Monthly Report...")
    generate_monthly_report(BOOKINGS_FILE)


# =================================
# MAIN FUNCTION
# =================================

def main():

    # Load project data
    room_types = load_csv("room_types.csv")
    seasons = load_csv("seasons.csv")
    channels = load_csv("channels.csv")
    allotments = load_csv("allotments.csv")
    on_the_books = refresh_bookings()

    print("================================")
    print(" HOTEL REVENUE MANAGEMENT SYSTEM")
    print("================================")

    print("Sample data loaded successfully!")
    print("Room Types:", len(room_types))
    print("Seasons:", len(seasons))
    print("Channels:", len(channels))
    print("Allotments:", len(allotments))
    print("Existing Bookings:", len(on_the_books))

    # 1. Create booking
    create_new_booking(
        room_types,
        seasons,
        channels,
        allotments
    )

    # 2. Modify booking
    modify_existing_booking(
        room_types,
        seasons,
        channels,
        allotments
    )

    # 3. Cancel booking
    cancel_existing_booking()

    # 4. View bookings
    view_all_bookings()

    # 5. Search booking
    search_existing_booking()

    # 6. Check availability
    check_availability(
        room_types,
        allotments
    )

    # 7. Generate reports
    generate_reports()

    print("\n================================")
    print(" HOTEL REVENUE SYSTEM COMPLETED")
    print("================================")


if __name__ == "__main__":
    main()
