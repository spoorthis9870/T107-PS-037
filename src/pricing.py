
from datetime import datetime, timedelta


def get_season(date, seasons):
    """Find the season applicable to a particular date."""

    for season in seasons:
        start = datetime.strptime(
            season["from_date"], "%Y-%m-%d"
        ).date()

        end = datetime.strptime(
            season["to_date"], "%Y-%m-%d"
        ).date()

        if start <= date <= end:
            return season

    return None


def calculate_nightly_price(room_type, date, room_types, seasons):
    """Calculate room price for a single night."""

    room = next(
        (r for r in room_types if r["room_type"] == room_type),
        None
    )

    if room is None:
        return None, "Invalid room type"

    season = get_season(date, seasons)

    if season is None:
        return None, "No season configured for this date"

    try:
        base_tariff = float(room["base_tariff"])
        multiplier = float(season["multiplier"])
    except (ValueError, TypeError, KeyError):
        return None, "Invalid pricing configuration"

    price = base_tariff * multiplier

    return round(price, 2), "Price calculated successfully"


def calculate_total_price(
    room_type,
    check_in,
    nights,
    room_types,
    seasons
):
    """Calculate total booking price across all nights."""

    try:
        start = datetime.strptime(check_in, "%Y-%m-%d").date()
        nights = int(nights)

        if nights <= 0:
            return None, "Nights must be greater than zero"

    except (ValueError, TypeError):
        return None, "Invalid dates or nights"

    total = 0

    for i in range(nights):
        current_date = start + timedelta(days=i)

        price, message = calculate_nightly_price(
            room_type,
            current_date,
            room_types,
            seasons
        )

        if price is None:
            return None, message

        total += price

    return round(total, 2), "Total price calculated successfully"


def calculate_net_revenue(total_price, channel_id, channels):
    """Calculate hotel revenue after channel commission."""

    channel = next(
        (c for c in channels if c["channel_id"] == channel_id),
        None
    )

    if channel is None:
        return None, "Invalid booking channel"

    try:
        commission_pct = float(channel["commission_pct"])
    except (ValueError, TypeError, KeyError):
        return None, "Invalid commission configuration"

    if not 0 <= commission_pct <= 100:
        return None, "Commission percentage must be between 0 and 100"

    commission_amount = total_price * commission_pct / 100
    net_revenue = total_price - commission_amount

    return round(net_revenue, 2), "Revenue calculated successfully"
