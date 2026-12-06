#!/usr/bin/env python3
"""
suntimes.py - Sunrise, sunset, solar noon and twilight times for any place and date.

Standard library only (Python 3.9+ for zoneinfo). Accuracy: about a minute or two
compared with full astronomical libraries, for latitudes below ~60°.

Usage:
    python suntimes.py 48.8566 2.3522 --tz Europe/Paris
    python suntimes.py 36.8065 10.1815 --tz Africa/Tunis --date 2026-06-21
    python suntimes.py 51.5 -0.13 --tz Europe/London --depression 15
"""

import argparse
import datetime as dt
import math
from zoneinfo import ZoneInfo


def sun_position(jd: float) -> tuple[float, float]:
    """Solar declination (degrees) and equation of time (minutes) for a Julian day."""
    d = jd - 2451545.0
    g = math.radians((357.529 + 0.98560028 * d) % 360)
    q = (280.459 + 0.98564736 * d) % 360
    lam = math.radians((q + 1.915 * math.sin(g) + 0.020 * math.sin(2 * g)) % 360)
    eps = math.radians(23.439 - 0.00000036 * d)
    ra = math.degrees(math.atan2(math.cos(eps) * math.sin(lam), math.cos(lam))) / 15
    decl = math.degrees(math.asin(math.sin(eps) * math.sin(lam)))
    eqt = (q / 15 - ((ra + 24) % 24) + 12) % 24 - 12
    return decl, eqt * 60


def hour_angle(lat: float, decl: float, altitude: float) -> float | None:
    """Hours from solar noon until the sun is at `altitude` degrees, or None if it never gets there."""
    phi, d = math.radians(lat), math.radians(decl)
    cos_h = (math.sin(math.radians(altitude)) - math.sin(phi) * math.sin(d)) / (math.cos(phi) * math.cos(d))
    if not -1 <= cos_h <= 1:
        return None
    return math.degrees(math.acos(cos_h)) / 15


def sun_times(date: dt.date, lat: float, lon: float, tz: str, extra_depression: float | None = None) -> dict:
    jd = date.toordinal() + 1721424.5 + 0.5 - lon / 360
    decl, eqt = sun_position(jd)
    noon = 12 - lon / 15 - eqt / 60  # hours UTC
    base = dt.datetime(date.year, date.month, date.day, tzinfo=dt.timezone.utc)
    zone = ZoneInfo(tz)

    def at(offset):
        return None if offset is None else (base + dt.timedelta(hours=noon + offset)).astimezone(zone)

    def pair(altitude):
        h = hour_angle(lat, decl, altitude)
        return (at(-h), at(h)) if h is not None else (None, None)

    rows = {}
    for label, alt in [("Astronomical twilight", -18), ("Nautical twilight", -12),
                       ("Civil twilight", -6), ("Sunrise / sunset", -0.833)]:
        rows[label] = pair(alt)
    if extra_depression is not None:
        rows[f"Sun at -{extra_depression:g}°"] = pair(-extra_depression)
    rows["Solar noon"] = (at(0.0), None)
    h = hour_angle(lat, decl, -0.833)
    rows["Day length"] = (None, None) if h is None else (2 * h, None)
    return rows


def fmt(t) -> str:
    return "  --:--" if t is None else t.strftime("%H:%M")


def main() -> None:
    p = argparse.ArgumentParser(description="Sunrise, sunset and twilight times.")
    p.add_argument("lat", type=float)
    p.add_argument("lon", type=float)
    p.add_argument("--tz", default="UTC", help="IANA time zone, e.g. Europe/Paris (default UTC)")
    p.add_argument("--date", type=dt.date.fromisoformat, default=dt.date.today(), help="YYYY-MM-DD")
    p.add_argument("--depression", type=float, help="also show when the sun is this many degrees below the horizon")
    a = p.parse_args()

    rows = sun_times(a.date, a.lat, a.lon, a.tz, a.depression)
    print(f"{a.date}  lat {a.lat}, lon {a.lon}  ({a.tz})\n")
    print(f"{'':<24}{'morning':>8}{'evening':>10}")
    for label, (m, e) in rows.items():
        if label == "Solar noon":
            print(f"{label:<24}{fmt(m):>8}")
        elif label == "Day length":
            print(f"{label:<24}{'--' if m is None else f'{int(m)}h{round(m % 1 * 60):02d}':>8}")
        else:
            print(f"{label:<24}{fmt(m):>8}{fmt(e):>10}")
    print("\n--:-- means the sun doesn't reach that position on this date.")


if __name__ == "__main__":
    main()
