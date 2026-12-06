# sun-times

**Sunrise, sunset, solar noon and twilight times** for any place and date, from the terminal. One Python file, standard library only.

## Usage

```bash
python suntimes.py 48.8566 2.3522 --tz Europe/Paris --date 2026-06-21
```

```
2026-06-21  lat 48.8566, lon 2.3522  (Europe/Paris)

                         morning   evening
Astronomical twilight      --:--     --:--
Nautical twilight          04:03     23:41
Civil twilight             05:04     22:40
Sunrise / sunset           05:47     21:57
Solar noon                 13:52
Day length                 16h11

--:-- means the sun doesn't reach that position on this date.
```

In Paris around the June solstice the sun never gets 18° below the horizon, so there is no astronomical night: that's what the `--:--` means.

Add any custom sun depression angle with `--depression`:

```bash
python suntimes.py 36.8065 10.1815 --tz Africa/Tunis --depression 15
```

## What the rows mean

| Row | Sun position | Meaning |
|---|---|---|
| Sunrise / sunset | −0.833° | Upper edge of the sun on the horizon (accounts for refraction and the sun's radius) |
| Civil twilight | −6° | Bright enough for most outdoor activities without lights |
| Nautical twilight | −12° | Horizon still visible at sea |
| Astronomical twilight | −18° | Sky fully dark for astronomy |
| Solar noon | highest point | Sun crosses the local meridian |

## How it works

1. Compute the sun's **declination** and the **equation of time** for the date (low-precision formulas from the US Naval Observatory / Meeus).
2. Solar noon = 12:00 − longitude/15 − equation of time.
3. For each target altitude, solve the **hour angle**: `cos H = (sin a − sin φ · sin δ) / (cos φ · cos δ)`. If `|cos H| > 1`, the sun never reaches that altitude that day.
4. Event time = solar noon ± H, converted to the requested time zone with `zoneinfo`.

## Real-world use: prayer times

Several of the five daily Islamic prayer times are defined by exactly these sun positions: Dhuhr follows solar noon, Maghrib is sunset, and Fajr and Isha use a twilight angle (for example 18° below the horizon). Try `--depression 18` to see where those angles fall for your city. For complete daily timetables computed with each country's official angles and adjustments (Tunisia, Algeria, Morocco), see **[Awkat Salat](https://awkat-salat.com/)**.

## Accuracy

Tested against the [astral](https://pypi.org/project/astral/) library on 300 random places (latitudes ±55°) and dates: maximum difference about **2 minutes**, typically well under one. Good enough for planning and dashboards; use a full ephemeris library if you need seconds.

## License

[MIT](LICENSE)
