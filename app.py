
import streamlit as st
import pandas as pd
import os
from datetime import date

from src.booking import (
    generate_booking_id,
    create_booking,
    save_booking,
    modify_booking,
    cancel_booking,
    get_all_bookings,
    check_room_availability,
    check_allotment
)

from src.pricing import (
    calculate_total_price,
    calculate_net_revenue
)

st.set_page_config(
    page_title="Hotel Revenue Management",
    page_icon="🏨",
    layout="wide"
)


# Custom dashboard styling
st.markdown("""
<style>
    .block-container {
        padding-top: 2rem;
        padding-bottom: 2rem;
    }

    h1 {
        color: #1E3A5F;
        font-weight: 700;
    }

    h2, h3 {
        color: #28527A;
    }

    [data-testid="stMetric"] {
    background-color: #243447;
    border: 1px solid #3B536B;
    padding: 18px;
    border-radius: 12px;
    color: white;
}

[data-testid="stMetricLabel"] p {
    color: #DCE6F1 !important;
}

[data-testid="stMetricValue"] {
    color: white !important;
}

    div.stButton > button {
        border-radius: 8px;
        font-weight: 600;
    }
</style>
""", unsafe_allow_html=True)


BOOKINGS_FILE = "data/on_the_books.csv"

st.title("🏨 Hotel Revenue Management System")
st.markdown("---")


# -----------------------------
# DATA LOADING
# -----------------------------

@st.cache_data
def load_csv(filename):
    path = os.path.join("data", filename)

    if not os.path.exists(path):
        return []

    return pd.read_csv(path).to_dict("records")


@st.cache_data
def load_bookings():
    if not os.path.exists(BOOKINGS_FILE):
        return pd.DataFrame()

    df = pd.read_csv(BOOKINGS_FILE)

    for col in ["total_price", "commission_amount", "net_revenue"]:
        df[col] = pd.to_numeric(
            df[col], errors="coerce"
        ).fillna(0)

    return df


def refresh_dashboard():
    st.cache_data.clear()
    st.rerun()


# Display success messages after rerun
if "flash_message" in st.session_state:
    st.success(st.session_state.pop("flash_message"))


if st.button("🔄 Refresh Dashboard"):
    refresh_dashboard()


# Load reference data
room_types = load_csv("room_types.csv")
seasons = load_csv("seasons.csv")
channels = load_csv("channels.csv")
allotments = load_csv("allotments.csv")

df = load_bookings()

if df.empty:
    st.warning("No booking data found.")
    st.stop()


# -----------------------------
# REVENUE OVERVIEW
# -----------------------------

confirmed = df[
    df["status"].astype(str).str.upper() == "CONFIRMED"
].copy()

total_bookings = len(confirmed)
gross_revenue = confirmed["total_price"].sum()
commission = confirmed["commission_amount"].sum()
net_revenue = confirmed["net_revenue"].sum()

st.subheader("📊 Revenue Overview")

col1, col2, col3, col4 = st.columns(4)

col1.metric("Total Bookings", total_bookings)
col2.metric("Gross Revenue", f"₹ {gross_revenue:,.2f}")
col3.metric("Commission", f"₹ {commission:,.2f}")
col4.metric("Net Revenue", f"₹ {net_revenue:,.2f}")

st.markdown("---")


# -----------------------------
# CHANNEL-WISE REVENUE
# -----------------------------

st.subheader("🏷️ Channel-wise Revenue")

channel_report = confirmed.groupby("channel_id").agg(
    Bookings=("reservation_id", "count"),
    Gross_Revenue=("total_price", "sum"),
    Commission=("commission_amount", "sum"),
    Net_Revenue=("net_revenue", "sum")
)

st.bar_chart(channel_report["Net_Revenue"])

st.dataframe(
    channel_report,
    use_container_width=True
)

st.markdown("---")


# -----------------------------
# MONTHLY REVENUE
# -----------------------------

st.subheader("📅 Monthly Revenue")

confirmed["Month"] = confirmed["check_in"].astype(str).str[:7]

monthly_report = confirmed.groupby("Month").agg(
    Gross_Revenue=("total_price", "sum"),
    Net_Revenue=("net_revenue", "sum")
)

st.line_chart(monthly_report)

st.markdown("---")


# -----------------------------
# ROOM AVAILABILITY DASHBOARD
# -----------------------------

st.markdown("---")
st.header("🛏️ Room Availability Dashboard")

from datetime import timedelta

availability_date = st.date_input(
    "Select Check-in Date",
    value=date(2028, 2, 10),
    key="availability_date"
)

availability_nights = st.number_input(
    "Select Number of Nights",
    min_value=1,
    max_value=30,
    value=2,
    key="availability_nights"
)

availability_channel = st.selectbox(
    "Select Booking Channel",
    [c["channel_id"] for c in channels],
    key="availability_channel"
)

if st.button("Check Room Availability"):

    existing_bookings = get_all_bookings()

    availability_rows = []

    for room in room_types:

        room_id = room["room_type"]
        total_rooms = int(room["physical_rooms"])

        occupied = 0

        start = availability_date
        end = start + timedelta(days=int(availability_nights))

        for booking in existing_bookings:

            if (
                booking.get("room_type") != room_id
                or booking.get("status", "").upper()
                not in ("CONFIRMED", "CHECKED_IN")
            ):
                continue

            try:
                booking_start = date.fromisoformat(
                    booking["check_in"]
                )

                booking_end = booking_start + timedelta(
                    days=int(booking["nights"])
                )

            except (ValueError, TypeError, KeyError):
                continue

            if start < booking_end and end > booking_start:
                occupied += 1

        available_rooms = max(0, total_rooms - occupied)

        physical_available, physical_message = check_room_availability(
            room_id,
            start.isoformat(),
            availability_nights,
            room_types,
            existing_bookings
        )

        allotment_available, allotment_message = check_allotment(
            availability_channel,
            room_id,
            start.isoformat(),
            availability_nights,
            allotments,
            existing_bookings
        )

        availability_rows.append({
            "Room Type": room_id,
            "Total Rooms": total_rooms,
            "Occupied Rooms": occupied,
            "Available Rooms (Approx.)": available_rooms,
            "Physical Availability": (
                "Available" if physical_available else "Unavailable"
            ),
            "Channel Allotment": (
                "Available" if allotment_available else "Unavailable"
            )
        })

    availability_df = pd.DataFrame(availability_rows)

    st.subheader("Availability Summary")

    total_physical = availability_df["Total Rooms"].sum()
    total_occupied = availability_df["Occupied Rooms"].sum()
    total_available = availability_df[
        "Available Rooms (Approx.)"
    ].sum()

    col1, col2, col3 = st.columns(3)

    col1.metric("Total Physical Rooms", total_physical)
    col2.metric("Occupied Rooms", total_occupied)
    col3.metric("Available Rooms (Approx.)", total_available)

    st.subheader("Room-wise Availability")

    st.dataframe(
        availability_df,
        use_container_width=True,
        hide_index=True
    )

    st.bar_chart(
        availability_df.set_index("Room Type")[
            ["Occupied Rooms", "Available Rooms (Approx.)"]
        ]
    )

    st.caption(
        "Availability is checked across the entire selected stay. "
        "Room counts are approximate because the current backend "
        "checks overlapping bookings without assigning individual rooms."
    )


# -----------------------------
# BOOKING ANALYTICS DASHBOARD
# -----------------------------

st.markdown("---")
st.header("📊 Booking Analytics Dashboard")

if df.empty:
    st.info("No booking data available for analytics.")

else:
    analytics_df = df.copy()

    # Prepare booking data
    analytics_df["status"] = (
        analytics_df["status"].fillna("UNKNOWN").astype(str).str.upper()
    )

    analytics_df["room_type"] = (
        analytics_df["room_type"].fillna("UNKNOWN")
    )

    analytics_df["channel_id"] = (
        analytics_df["channel_id"].fillna("UNKNOWN")
    )

    # Booking statistics
    total_bookings = len(analytics_df)
    confirmed_count = (analytics_df["status"] == "CONFIRMED").sum()
    cancelled_count = (analytics_df["status"] == "CANCELLED").sum()

    col1, col2, col3 = st.columns(3)

    col1.metric("Total Bookings", total_bookings)
    col2.metric("Confirmed Bookings", int(confirmed_count))
    col3.metric("Cancelled Bookings", int(cancelled_count))

    st.markdown("---")

    # Status-wise analysis
    st.subheader("Booking Status Analysis")

    status_counts = analytics_df["status"].value_counts()
    st.bar_chart(status_counts)

    # Room-type analysis
    st.subheader("Room Type-wise Bookings")

    room_counts = analytics_df["room_type"].value_counts()
    st.bar_chart(room_counts)

    # Channel-wise booking analysis
    st.subheader("Booking Channel Analysis")

    channel_counts = analytics_df["channel_id"].value_counts()
    st.bar_chart(channel_counts)

# -----------------------------
# BOOKING SEARCH AND FILTERS
# -----------------------------

st.subheader("🔍 Booking Search and Filters")

search_id = st.text_input(
    "Search by Reservation ID",
    placeholder="Enter reservation ID..."
)

col1, col2, col3 = st.columns(3)

with col1:
    status_options = sorted(
        df["status"].dropna().astype(str).unique()
    )

    selected_status = st.multiselect(
        "Booking Status",
        status_options,
        default=status_options
    )

with col2:
    channel_options = sorted(
        df["channel_id"].dropna().astype(str).unique()
    )

    selected_channels = st.multiselect(
        "Booking Channel",
        channel_options,
        default=channel_options
    )

with col3:
    room_options = sorted(
        df["room_type"].dropna().astype(str).unique()
    )

    selected_rooms = st.multiselect(
        "Room Type",
        room_options,
        default=room_options
    )

filtered_df = df[
    df["status"].astype(str).isin(selected_status)
    & df["channel_id"].astype(str).isin(selected_channels)
    & df["room_type"].astype(str).isin(selected_rooms)
].copy()

if search_id.strip():
    filtered_df = filtered_df[
        filtered_df["reservation_id"].astype(str)
        .str.contains(
            search_id.strip(),
            case=False,
            na=False
        )
    ]

st.write(f"**Bookings Found: {len(filtered_df)}**")

if filtered_df.empty:
    st.warning("No matching bookings found.")
else:
    st.dataframe(
        filtered_df,
        use_container_width=True,
        hide_index=True
    )


st.markdown("---")


# -----------------------------
# BOOKING MANAGEMENT
# -----------------------------

st.header("🛎️ Booking Management")

tab1, tab2, tab3 = st.tabs([
    "➕ Create Booking",
    "✏️ Modify Booking",
    "❌ Cancel Booking"
])


# -----------------------------
# CREATE BOOKING
# -----------------------------

with tab1:

    st.subheader("Create New Booking")

    if not room_types or not channels:
        st.error("Room type or channel data is missing.")
    else:

        with st.form("create_booking_form"):

            channel_ids = [
                c["channel_id"] for c in channels
            ]

            room_ids = [
                r["room_type"] for r in room_types
            ]

            new_channel = st.selectbox(
                "Booking Channel",
                channel_ids
            )

            new_room = st.selectbox(
                "Room Type",
                room_ids
            )

            new_check_in = st.date_input(
                "Check-in Date",
                value=date(2028, 2, 10)
            )

            new_nights = st.number_input(
                "Number of Nights",
                min_value=1,
                max_value=30,
                value=2
            )

            create_button = st.form_submit_button(
                "Create Booking"
            )

        if create_button:

            existing_bookings = get_all_bookings()

            reservation_id = generate_booking_id()

            result = create_booking(
                reservation_id,
                new_channel,
                new_room,
                new_check_in.isoformat(),
                new_nights,
                room_types,
                existing_bookings,
                allotments
            )

            if result.get("status") == "REJECTED":

                st.error(result["message"])

            else:

                total_price, price_message = calculate_total_price(
                    new_room,
                    new_check_in.isoformat(),
                    new_nights,
                    room_types,
                    seasons
                )

                if total_price is None:

                    st.error(price_message)

                else:

                    net, revenue_message = calculate_net_revenue(
                        total_price,
                        new_channel,
                        channels
                    )

                    if net is None:

                        st.error(revenue_message)

                    else:

                        result["total_price"] = total_price
                        result["commission_amount"] = round(
                            total_price - net, 2
                        )
                        result["net_revenue"] = net

                        try:
                            save_booking(result)

                            st.session_state["flash_message"] = (
                                f"Booking created successfully! "
                                f"Reservation ID: {reservation_id}"
                            )

                            refresh_dashboard()

                        except (OSError, ValueError) as error:
                            st.error(f"Could not save booking: {error}")


# -----------------------------
# MODIFY BOOKING
# -----------------------------

with tab2:

    st.subheader("Modify Existing Booking")

    confirmed_bookings = df[
        df["status"].astype(str).str.upper() == "CONFIRMED"
    ]

    if confirmed_bookings.empty:

        st.info("No confirmed bookings available for modification.")

    else:

        booking_ids = confirmed_bookings[
            "reservation_id"
        ].astype(str).tolist()

        selected_id = st.selectbox(
            "Select Reservation ID",
            booking_ids,
            key="modify_id"
        )

        selected_booking = confirmed_bookings[
            confirmed_bookings["reservation_id"].astype(str)
            == selected_id
        ].iloc[0]

        with st.form("modify_booking_form"):

            st.write(
                f"Current Channel: **{selected_booking['channel_id']}**"
            )

            st.write(
                f"Current Room: **{selected_booking['room_type']}**"
            )

            current_date = pd.to_datetime(
                selected_booking["check_in"]
            ).date()

            updated_date = st.date_input(
                "New Check-in Date",
                value=current_date
            )

            updated_nights = st.number_input(
                "New Number of Nights",
                min_value=1,
                max_value=30,
                value=int(selected_booking["nights"])
            )

            updated_room = st.selectbox(
                "New Room Type",
                [r["room_type"] for r in room_types],
                index=[
                    r["room_type"] for r in room_types
                ].index(selected_booking["room_type"])
            )

            modify_button = st.form_submit_button(
                "Update Booking"
            )

        if modify_button:

            channel_id = selected_booking["channel_id"]

            total_price, price_message = calculate_total_price(
                updated_room,
                updated_date.isoformat(),
                updated_nights,
                room_types,
                seasons
            )

            if total_price is None:

                st.error(price_message)

            else:

                net, revenue_message = calculate_net_revenue(
                    total_price,
                    channel_id,
                    channels
                )

                if net is None:

                    st.error(revenue_message)

                else:

                    success, message = modify_booking(
                        selected_id,
                        updated_date.isoformat(),
                        updated_nights,
                        updated_room,
                        room_types,
                        allotments
                    )

                    if success:

                        try:
                            updated_df = pd.read_csv(
                                BOOKINGS_FILE,
                                dtype=str
                            )

                            mask = (
                                updated_df["reservation_id"].str.strip()
                                == selected_id
                            )

                            updated_df.loc[mask, "total_price"] = (
                                str(total_price)
                            )

                            updated_df.loc[mask, "commission_amount"] = (
                                str(round(total_price - net, 2))
                            )

                            updated_df.loc[mask, "net_revenue"] = (
                                str(net)
                            )

                            updated_df.to_csv(
                                BOOKINGS_FILE,
                                index=False
                            )

                            st.session_state["flash_message"] = (
                                f"Booking {selected_id} modified successfully!"
                            )

                            refresh_dashboard()

                        except (OSError, ValueError) as error:
                            st.error(
                                f"Booking was modified, but pricing "
                                f"could not be saved: {error}"
                            )

                    else:

                        st.error(message)


# -----------------------------
# CANCEL BOOKING
# -----------------------------

with tab3:

    st.subheader("Cancel Existing Booking")

    active_bookings = df[
        df["status"].astype(str).str.upper() == "CONFIRMED"
    ]

    if active_bookings.empty:

        st.info("No confirmed bookings available for cancellation.")

    else:

        cancel_ids = active_bookings[
            "reservation_id"
        ].astype(str).tolist()

        cancel_id = st.selectbox(
            "Select Reservation ID to Cancel",
            cancel_ids,
            key="cancel_id"
        )

        st.warning(
            "Please verify the reservation ID before cancelling."
        )

        confirm_cancel = st.checkbox(
            "I confirm that I want to cancel this booking."
        )

        if st.button(
            "Cancel Booking",
            disabled=not confirm_cancel
        ):

            success, message = cancel_booking(cancel_id)

            if success:

                st.session_state["flash_message"] = (
                    f"Booking {cancel_id} cancelled successfully!"
                )

                refresh_dashboard()

            else:

                st.error(message)


# -----------------------------
# FOOTER
# -----------------------------

st.markdown("---")

st.caption(
    "Hotel Revenue Management System | Dashboard"
)
