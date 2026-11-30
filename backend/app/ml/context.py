import math
from datetime import date, datetime


def haversine_distance(lat1, lon1, lat2, lon2):

    earth_radius = 6371000

    lat1, lon1, lat2, lon2 = map(math.radians, [lat1, lon1, lat2, lon2])

    dlat = lat2 - lat1
    dlon = lon2 - lon1

    a = (
        math.sin(dlat / 2) ** 2
        + math.cos(lat1) * math.cos(lat2) * math.sin(dlon / 2) ** 2
    )

    a = max(0.0, min(1.0, a))

    c = 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))

    return earth_radius * c


def location_similarity(location_a, location_b, scale=250):

    if not location_a or not location_b:
        return None

    distance = haversine_distance(
        location_a[0], location_a[1], location_b[0], location_b[1]
    )

    return math.exp(-distance / scale)


def date_similarity(lost_date, found_date, scale=7):

    if not lost_date or not found_date:
        return None

    if isinstance(lost_date, str):
        lost_date = date.fromisoformat(lost_date)

    if isinstance(found_date, str):
        found_date = date.fromisoformat(found_date)

    if isinstance(lost_date, datetime):
        lost_date = lost_date.date()

    if isinstance(found_date, datetime):
        found_date = found_date.date()

    difference = (found_date - lost_date).days

    if difference < 0:
        return 0.0

    return math.exp(-difference / scale)


def category_similarity(category_a, category_b):

    if not category_a or not category_b:
        return None

    a = category_a.strip().lower()
    b = category_b.strip().lower()

    if a == "other" or b == "other":
        return None

    return float(a == b)
