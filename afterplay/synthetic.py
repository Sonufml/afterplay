import json
import random
from datetime import datetime, timedelta, timezone
from pathlib import Path

# Three planted "eras": (first day, artists this listener loves from then on)
ERAS = [
    (datetime(2025, 1, 1, tzinfo=timezone.utc), ["Neon Harbour", "Glass Parade", "Mira Volt"]),
    (datetime(2025, 6, 1, tzinfo=timezone.utc), ["Paper Monsoon", "Old Quarry", "Tala Reed"]),
    (datetime(2025, 11, 1, tzinfo=timezone.utc), ["Static Bloom", "Kite Theory", "Mira Volt"]),
]
END = datetime(2026, 12, 1, tzinfo=timezone.utc)


def favourites(day):
    """Return the artists of the latest era that has started by this day."""
    return [artists for start, artists in ERAS if start <= day][-1]


def make_history(seed=42):
    rng = random.Random(seed)
    rows = []
    day = ERAS[0][0]
    while day < END:
        clock = day + timedelta(hours=rng.choice([7, 8, 17, 20, 22]), minutes=rng.randint(0, 59))
        for _ in range(rng.randint(5, 25)):
            artist = rng.choice(favourites(day))
            song = rng.randint(1, 12)
            skipped = rng.random() < 0.2
            ms = rng.randint(2_000, 25_000) if skipped else rng.randint(150_000, 260_000)
            clock += timedelta(milliseconds=ms)
            rows.append({
                "ts": clock.strftime("%Y-%m-%dT%H:%M:%SZ"),
                "ms_played": ms,
                "conn_country": "DE",
                "ip_addr": "192.0.2.1",
                "master_metadata_track_name": f"Song {song}",
                "master_metadata_album_artist_name": artist,
                "master_metadata_album_album_name": f"{artist} LP",
                "spotify_track_uri": f"spotify:track:{artist.replace(' ', '')}{song}",
                "reason_start": "trackdone",
                "reason_end": "fwdbtn" if skipped else "trackdone",
                "shuffle": rng.random() < 0.5,
                "skipped": skipped,
                "incognito_mode": False,
            })
        day += timedelta(days=1)
    return rows


if __name__ == "__main__":
    out = Path("data/synthetic/Streaming_History_Audio_demo.json")
    out.parent.mkdir(parents=True, exist_ok=True)
    rows = make_history()
    out.write_text(json.dumps(rows), encoding="utf-8")
    print(f"Wrote {len(rows)} plays to {out}")