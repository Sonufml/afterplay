import json
from pathlib import Path

import polars as pl

# Export field -> our column name. Anything not listed (like ip_addr) is never loaded.
SCHEMA = {
    "ts": ("ended_at", pl.String),
    "ms_played": ("ms_played", pl.Int64),
    "master_metadata_track_name": ("track", pl.String),
    "master_metadata_album_artist_name": ("artist", pl.String),
    "master_metadata_album_album_name": ("album", pl.String),
    "spotify_track_uri": ("track_uri", pl.String),
    "reason_end": ("reason_end", pl.String),
    "shuffle": ("shuffle", pl.Boolean),
}
MIN_PLAY_MS = 30_000


def read_export(folder):
    """Read every audio history file in a folder and keep only the safe fields."""
    files = sorted(Path(folder).glob("Streaming_History_Audio_*.json"))
    if not files:
        raise FileNotFoundError(f"No Streaming_History_Audio_*.json files in {folder}")
    rows = []
    for file in files:
        for raw in json.loads(file.read_text(encoding="utf-8")):
            rows.append({new: raw.get(old) for old, (new, _) in SCHEMA.items()})
    return pl.DataFrame(rows, schema=dict(SCHEMA.values()))


def clean(df, tz="Europe/Berlin"):
    """Turn raw rows into one clean row per stream, in local time."""
    return (
        df.filter(pl.col("track_uri").is_not_null())
        .unique()
        .with_columns(
            pl.col("ended_at")
            .str.to_datetime("%Y-%m-%dT%H:%M:%SZ", time_zone="UTC")
            .dt.convert_time_zone(tz)
        )
        .with_columns(
            started_at=pl.col("ended_at") - pl.duration(milliseconds=pl.col("ms_played")),
            is_play=pl.col("ms_played") >= MIN_PLAY_MS,
            is_skip=(pl.col("reason_end") == "fwdbtn") & (pl.col("ms_played") < MIN_PLAY_MS),
        )
        .sort("started_at")
    )


if __name__ == "__main__":
    plays = clean(read_export("data/synthetic"))
    print(plays.select("started_at", "artist", "track", "ms_played", "is_play").head())
    top = (
        plays.group_by("artist")
        .agg(hours=(pl.col("ms_played").sum() / 3_600_000).round(1))
        .sort("hours", descending=True)
    )
    print(top)