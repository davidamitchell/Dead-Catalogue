"""Small helpers shared by the tests."""

from __future__ import annotations


def no_song_identity(source_id: str, ref: str) -> str | None:
    """A SongIdentity for a catalogue in which no source claims a song by its own reference."""
    return None
