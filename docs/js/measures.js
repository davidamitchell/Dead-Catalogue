// The measures named on the view pages (W-0124): the one source for the glossary page and for
// any "?" beside a measure's label, so the two cannot drift apart. Each entry says what is
// counted, what a high and a low value mean, and which pages use it. Settings quoted here
// (12 months, 20 shows, 8 songs) are the values in config/explore.yaml.
"use strict";

const MEASURES = [
  {
    id: "share-of-shows", name: "Share of shows",
    counts: "Of a year's shows with a setlist, the share that played the song. A song played twice in one show counts once.",
    high: "The song was in most of that year's shows: a staple.",
    low: "The song was rare that year, or not yet or no longer played.",
    pages: ["across", "repertoire", "years"],
  },
  {
    id: "for-its-time", name: "For its time (odder than this % of shows)",
    counts: "Where a show's surprise ranks among the full shows within 12 months either side of it, as a percentage.",
    high: "Near 100%: odder than almost every show around it.",
    low: "Near 0%: one of the most predictable shows of its time.",
    pages: ["oddities", "years"],
  },
  {
    id: "bits-above-expected", name: "Bits above expected",
    counts: "A show's surprise (the mean over its songs of minus log2 of each song's share of plays in the 12 months before) minus what a show following that period's own mix would score.",
    high: "Each step up halves the geometric mean of its songs' shares against that mix: the show leaned on songs rarely played in the months before.",
    low: "Zero is a show as predictable as the period's mix; below zero, more predictable.",
    pages: ["oddities"],
  },
  {
    id: "longest-absence", name: "Longest absence",
    counts: "The most shows with a setlist between two plays of the song.",
    high: "A long gap: a retirement and return, or a hole in the data.",
    low: "The song never went long without a play.",
    pages: ["repertoire"],
  },
  {
    id: "absence-chance", name: "Chance if at random (at most)",
    counts: "An upper limit on the chance that some gap would be this long if the song's plays had fallen at random among the shows from its debut to the end of the data.",
    high: "A gap of that length is unremarkable for how often the song was played.",
    low: "A gap that long is rare for the song's rate: worth checking against eras or the data.",
    pages: ["repertoire"],
  },
  {
    id: "x-chance", name: "× chance",
    counts: "How often one song followed another, divided by what chance gives when each song's traffic is kept within its decade and kind of set.",
    high: "Above 1: the pair followed each other more than chance; the band had a habit.",
    low: "Below 1: less than chance; the pair kept apart.",
    pages: ["walker"],
  },
  {
    id: "segue-share", name: "Segue share",
    counts: "Of the times one song followed another, the share where it ran straight in, from sources that record segues.",
    high: "Near 100%: the pair almost always segued.",
    low: "Near 0%: a stop between them, or a source that does not record segues.",
    pages: ["walker", "affinity", "suites"],
  },
  {
    id: "deviation", name: "Together against chance (standardised difference)",
    counts: "For two songs, the shows they shared minus the shows chance gives (each song's show count kept), divided by the square root of the chance figure.",
    high: "Positive: together more than chance; blue on Affinity.",
    low: "Negative: apart more than chance; orange. Across all years, eras alone push songs apart.",
    pages: ["affinity"],
  },
  {
    id: "repeats-against-chance", name: "Repeats against chance",
    counts: "In a run of nights at one venue, the songs played on two or more nights, as a share of what the shows within the months around it would give if the nights were picked independently.",
    high: "Above 100%: the run repeated more songs than chance.",
    low: "Below 100%: fewer repeats than chance; the band varied the nights.",
    pages: ["runs"],
  },
  {
    id: "songs-in-20", name: "Different songs in 20 shows",
    counts: "The number of different songs expected in 20 of the year's shows drawn at random, so years with more shows are not favoured.",
    high: "A broad rotation.",
    low: "A narrow rotation: the same songs came round often.",
    pages: ["turnover"],
  },
  {
    id: "effective-songs", name: "Effective number of songs",
    counts: "The exponential of the entropy of the year's song shares: the number of equally played songs that would give the same spread.",
    high: "Plays spread across many songs.",
    low: "A few songs took most of the plays.",
    pages: ["turnover"],
  },
  {
    id: "changed", name: "Changed from the year before",
    counts: "One minus the overlap (Jaccard) of the year's songs with the previous year's.",
    high: "Much of the repertoire was new or dropped.",
    low: "The same songs as the year before.",
    pages: ["turnover"],
  },
  {
    id: "still-played", name: "Still played",
    counts: "Of the songs that debuted, the share still being played a given number of years after the debut. A song still played in the last year counts as not yet ended.",
    high: "Songs stayed in rotation.",
    low: "Songs dropped out soon after they arrived.",
    pages: ["turnover"],
  },
  {
    id: "era", name: "Era",
    counts: "A stretch of months whose song mix stayed alike, split where the mix shifted most, under set settings (10 components, at least 6 months per era).",
    high: "A long era: the mix held steady.",
    low: "A short era: the mix changed quickly.",
    pages: ["showmap"],
  },
  {
    id: "map-distance", name: "Distance on the map",
    counts: "One minus the share of songs two shows have in common, flattened to two dimensions. Only shows of 8 songs or more are placed.",
    high: "Far apart: few songs in common, though the flat map keeps distances only roughly.",
    low: "Close: more songs in common, though shows side by side may still share few.",
    pages: ["showmap"],
  },
  {
    id: "suite", name: "Suite",
    counts: "At least 3 songs played back to back in the same order within a set, in at least 5 shows.",
    high: "More shows: a sequence the band kept returning to.",
    low: "Fewer shows: a sequence that appeared a handful of times.",
    pages: ["suites"],
  },
  {
    id: "return", name: "Return",
    counts: "A song played again later in the same show, not straight after itself.",
    high: "More shows with the return: a habit of coming back to the song.",
    low: "A one-off.",
    pages: ["suites", "show"],
  },
  {
    id: "slot", name: "Slot",
    counts: "Where a play sat: the show's opener, a set's opener or closer, the middle of a set, or the encore.",
    high: "A large share in one slot: the song had a fixed place.",
    low: "Spread across slots: the song moved around.",
    pages: ["slots", "settwo"],
  },
  {
    id: "stint", name: "Stint",
    counts: "A run of shows with a musician present, where a short absence does not end it and a very short run is a guest spot.",
    high: "A long stint.",
    low: "A short stint.",
    pages: ["lineup"],
  },
  {
    id: "below-5", name: "Songs below 5% (Lineup)",
    counts: "On With and without, the songs whose plays split between the shows with a musician and the other shows of the same months that unevenly less than 5% of the time if the song were equally likely at every one of those shows (a two-sided hypergeometric test), set against the count chance alone would give (about 1 in 20 of the songs tested).",
    high: "Many more than chance: what the band played changed with that musician.",
    low: "About as many as chance: no sign of that.",
    pages: ["lineup"],
  },
  {
    id: "length", name: "Length",
    counts: "The length of a song's track on one archive.org recording per show, soundboards tried first; it includes applause or tuning at the edges, and may include a segue's transition.",
    high: "A long version.",
    low: "A short version.",
    pages: ["lengths"],
  },
  {
    id: "typical-show", name: "Most typical show",
    counts: "For a year, the show of at least a minimum number of songs whose song-to-song steps were likeliest given that year's other shows.",
    high: "Its steps were the likeliest of the year: the year's habits in one show.",
    low: "A year with few shows gives a weak model, so its typical show says less.",
    pages: ["walker", "years"],
  },
];

const PAGE_NAMES = {
  across: "Across the years", affinity: "Affinity", lengths: "Song length", lineup: "Lineup",
  oddities: "Oddities", repertoire: "Repertoire", runs: "Runs", settwo: "Set two", show: "One show",
  showmap: "Show map", slots: "Slots", suites: "Suites", turnover: "Turnover", walker: "Song walker",
  years: "Year in review",
};
