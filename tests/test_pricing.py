
import sys
from pathlib import Path
from datetime import date

sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from pricing import (
    get_season,
    calculate_nightly_price,
    calculate_total_price,
)

ROOM_TYPES = [
    {
        "room_type": "RT-STD",
        "base_tariff": "2000"
    }
]

SEASONS = [
    {
        "season_id": "S1",
        "from_date": "2028-02-01",
        "to_date": "2028-02-28",
        "season_type": "NORMAL",
        "multiplier": "1.0",
        "event_name": ""
    },
    {
        "season_id": "S2",
        "from_date": "2028-03-01",
        "to_date": "2028-03-31",
        "season_type": "PEAK",
        "multiplier": "1.5",
        "event_name": "Festival"
    }
]


def test_get_season():
    season = get_season(date(2028, 2, 10), SEASONS)
    assert season["season_id"] == "S1"


def test_normal_season_price():
    price, message = calculate_nightly_price(
        "RT-STD", date(2028, 2, 10), ROOM_TYPES, SEASONS
    )
    assert price == 2000.0


def test_peak_season_price():
    price, message = calculate_nightly_price(
        "RT-STD", date(2028, 3, 10), ROOM_TYPES, SEASONS
    )
    assert price == 3000.0


def test_total_price():
    total, message = calculate_total_price(
        "RT-STD", "2028-02-10", 2, ROOM_TYPES, SEASONS
    )
    assert total == 4000.0


def test_invalid_room_price():
    price, message = calculate_nightly_price(
        "INVALID", date(2028, 2, 10), ROOM_TYPES, SEASONS
    )
    assert price is None


def test_missing_season():
    price, message = calculate_nightly_price(
        "RT-STD", date(2029, 1, 10), ROOM_TYPES, SEASONS
    )
    assert price is None


from pricing import calculate_net_revenue

CHANNELS = [
    {"channel_id": "DIRECT", "commission_pct": "0.0"},
    {"channel_id": "OTA_A", "commission_pct": "18.0"},
    {"channel_id": "OTA_B", "commission_pct": "22.0"},
]


def test_direct_net_revenue():
    revenue, message = calculate_net_revenue(
        8400, "DIRECT", CHANNELS
    )
    assert revenue == 8400.0


def test_ota_a_net_revenue():
    revenue, message = calculate_net_revenue(
        8400, "OTA_A", CHANNELS
    )
    assert revenue == 6888.0


def test_ota_b_net_revenue():
    revenue, message = calculate_net_revenue(
        8400, "OTA_B", CHANNELS
    )
    assert revenue == 6552.0


def test_invalid_channel():
    revenue, message = calculate_net_revenue(
        8400, "UNKNOWN", CHANNELS
    )
    assert revenue is None
