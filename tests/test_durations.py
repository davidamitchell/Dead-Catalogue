"""Durations from archive.org track listings: tracks read and matched offline."""

from __future__ import annotations

from src.durations import match, tracks
from src.durations_run import candidates


def _file(name: str, title: str, length: str, fmt: str = "VBR MP3") -> dict[str, object]:
    return {"name": name, "title": title, "length": length, "format": fmt}


def test_only_one_mp3_copy_is_read_and_medley_tracks_time_nothing():
    files = [
        _file("t01.shn", "Tuning", "115.1", "Shorten"),  # original lengths can be wrong
        _file("t2.mp3", "02 - Bertha", "07:31"),
        _file("t2_vbr.mp3", "02 - Bertha", "07:31"),  # a second copy of the same track
        _file("t1.mp3", "01 - Tuning", "01:38"),
        _file("t10.mp3", "Dark Star>Eyes", "20:00"),
        _file("t11.mp3", "Bertha", "06:00"),
    ]
    setlist = [(1, "s-b", "Bertha"), (2, "s-d", "Dark Star"), (3, "s-b", "Bertha")]
    timed = [(t.position, t.track.seconds) for t in match(tracks(files), setlist)]
    assert timed == [(1, 451.0), (3, 360.0)]


def test_a_recording_of_one_set_pairs_with_that_set():
    files = [
        _file(f"t{i}.mp3", title, "300")
        for i, title in enumerate(["Drums >", "Space", "Not Fade Away"])
    ]
    setlist = [
        (1, "s-d", "Drums"),
        (2, "s-x", "Jack Straw"),
        (3, "s-d", "Drums"),
        (4, "s-s", "Space"),
        (5, "s-n", "Not Fade Away"),
    ]
    timed = [(t.position, t.track.segue) for t in match(tracks(files), setlist)]
    assert timed == [(3, True), (4, False), (5, False)]


def test_two_shows_on_a_date_use_only_recordings_named_for_each():
    ids = ["gd70-02-13.early.sbd", "gd70-02-13.late.sbd", "gd70-02-13.aud"]
    assert candidates(ids, 1, 2) == ["gd70-02-13.early.sbd"]
    assert candidates(ids, 2, 2) == ["gd70-02-13.late.sbd"]
    assert candidates(ids, 1, 1) == ids
