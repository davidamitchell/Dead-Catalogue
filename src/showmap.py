"""The show map (W-0064 point 1): shows placed so that similar setlists sit close.

Distance between two shows is the Jaccard distance of their song sets (1 minus shared songs
over all songs of either). Classical multidimensional scaling turns the distances into two
coordinates: the top two eigenvectors of the double-centred squared distances, scaled by the
square root of their eigenvalues. Each axis's sign is fixed so it rises with time, so two
builds of the same data give the same picture.
"""

from __future__ import annotations

from collections.abc import Sequence

import numpy as np

from src.showbook import Show


def show_map(
    shows: Sequence[Show], non_song: frozenset[str], min_songs: int
) -> list[tuple[Show, float, float]]:
    chosen = []
    for show in sorted(shows, key=lambda s: (s.date, s.number)):
        songs = {p.song for p in show.plays if p.song and p.song not in non_song}
        if len(songs) >= min_songs:
            chosen.append((show, songs))
    if len(chosen) < 3:
        return []
    vocabulary = sorted({s for _, songs in chosen for s in songs})
    at = {s: i for i, s in enumerate(vocabulary)}
    presence = np.zeros((len(chosen), len(vocabulary)))
    for row, (_, songs) in enumerate(chosen):
        presence[row, [at[s] for s in songs]] = 1.0
    shared = presence @ presence.T
    sizes = presence.sum(axis=1)
    union = sizes[:, None] + sizes[None, :] - shared
    distance = 1.0 - shared / union
    n = len(chosen)
    centre = np.eye(n) - np.full((n, n), 1.0 / n)
    b = -0.5 * centre @ (distance**2) @ centre
    values, vectors = np.linalg.eigh(b)
    top = np.argsort(values)[::-1][:2]
    coords = vectors[:, top] * np.sqrt(np.maximum(values[top], 0.0))
    order = np.arange(n)
    for axis in range(2):
        if np.corrcoef(order, coords[:, axis])[0, 1] < 0:
            coords[:, axis] *= -1
    return [
        (show, round(float(x), 3), round(float(y), 3))
        for (show, _), (x, y) in zip(chosen, coords, strict=True)
    ]
