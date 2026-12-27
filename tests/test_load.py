import json

from afterplay.load import clean, read_export


def make_row(**changes):
    row = {
        "ts": "2026-01-01T00:10:00Z",
        "ms_played": 200_000,
        "ip_addr": "192.0.2.1",
        "master_metadata_track_name": "Song 1",
        "master_metadata_album_artist_name": "Mira Volt",
        "master_metadata_album_album_name": "LP",
        "spotify_track_uri": "spotify:track:1",
        "reason_end": "trackdone",
        "shuffle": False,
    }
    return row | changes


def load(tmp_path, rows):
    file = tmp_path / "Streaming_History_Audio_test.json"
    file.write_text(json.dumps(rows), encoding="utf-8")
    return clean(read_export(tmp_path))


def test_ip_address_is_never_loaded(tmp_path):
    assert "ip_addr" not in load(tmp_path, [make_row()]).columns


def test_duplicates_and_podcasts_are_removed(tmp_path):
    podcast = make_row(spotify_track_uri=None)
    assert load(tmp_path, [make_row(), make_row(), podcast]).height == 1


def test_start_time_is_local_and_before_the_end(tmp_path):
    start = load(tmp_path, [make_row()])["started_at"][0]
    assert start.strftime("%Y-%m-%d %H:%M:%S") == "2026-01-01 01:06:40"


def test_short_forward_press_is_a_skip_not_a_play(tmp_path):
    row = load(tmp_path, [make_row(ms_played=5_000, reason_end="fwdbtn")]).row(0, named=True)
    assert row["is_skip"] and not row["is_play"]