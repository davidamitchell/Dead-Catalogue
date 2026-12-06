-- Grateful Dead archive — schema
--
-- Models live recordings of Grateful Dead concerts and their setlists, sourced
-- from archive.org. Consumed by the grateful-smapi Sonos service (misonos repo).
--
-- Column order matches the data emitted by seed.sql, so the column-less
-- `INSERT INTO <table> VALUES (...)` statements in the seed load cleanly.
--
-- Foreign keys are declared for documentation and integrity; enable them at
-- load time with `PRAGMA foreign_keys = ON` (build.sh does this).

PRAGMA foreign_keys = OFF;  -- toggled ON by build.sh once data is loaded

-- A performance location. title is unique in the source data.
CREATE TABLE venue (
  id    TEXT PRIMARY KEY,
  title TEXT NOT NULL
);

-- A canonical song. title is unique; setlist rows resolve to a song by title.
CREATE TABLE song (
  id    TEXT PRIMARY KEY,
  title TEXT NOT NULL
);

-- A concert (one date at one venue). venue_id may be empty for ~1% of shows.
CREATE TABLE concert (
  id       TEXT PRIMARY KEY,
  date     TEXT,               -- ISO 'YYYY-MM-DD'
  venue_id TEXT REFERENCES venue (id)
);

-- A specific taped recording of a concert. A concert can have many recordings.
CREATE TABLE recording (
  id         TEXT PRIMARY KEY,
  concert_id TEXT REFERENCES concert (id)
);

-- Streaming metadata for a recording (archive.org item title and server/dir).
CREATE TABLE recording_stream (
  recording_id TEXT PRIMARY KEY REFERENCES recording (id),
  title        TEXT,
  server       TEXT,
  maindir      TEXT
);

-- One track within a recording's setlist.
--   song_id   is empty in the source; build.sh resolves it from title.
--   is_transition marks a track that segues (>) into the next.
--   duration  is 'MM:SS' or 'HH:MM:SS'.
CREATE TABLE setlist (
  recording_id  TEXT NOT NULL REFERENCES recording (id),
  tracknumber   INTEGER NOT NULL,
  is_transition INTEGER,
  title         TEXT,
  song_id       TEXT REFERENCES song (id),
  duration      TEXT,
  mp3           TEXT,
  ogg           TEXT,
  PRIMARY KEY (recording_id, tracknumber)
);

-- Cover art for a concert, sourced from the Grateful Dead Archive Online (GDAO,
-- gdao.org — UC Santa Cruz). archive.org has no real cover art for these shows
-- (its thumbnail is an audio waveform), so we bake a GDAO image URL per concert:
-- a photo/poster matching the show date when one exists, otherwise a poster
-- drawn from GDAO's poster collection. Populated by tools/build-gdao-art.mjs and
-- loaded from gdao-art.sql (kept separate from the archive.org seed). url is a
-- GDAO square-thumbnail URL; source records how it was chosen.
CREATE TABLE concert_image (
  concert_id TEXT PRIMARY KEY REFERENCES concert (id),
  url        TEXT NOT NULL,
  source     TEXT NOT NULL   -- 'gdao-date' (date-matched) | 'gdao-poster' (fallback)
);

-- Indexes covering every join/filter the grateful-smapi queries perform.
CREATE INDEX idx_concert_venue   ON concert   (venue_id);
CREATE INDEX idx_concert_date    ON concert   (date);
CREATE INDEX idx_recording_concert ON recording (concert_id);
CREATE INDEX idx_setlist_song    ON setlist   (song_id);
CREATE INDEX idx_setlist_title   ON setlist   (title);
CREATE INDEX idx_song_title      ON song      (title);
CREATE INDEX idx_venue_title     ON venue     (title);
