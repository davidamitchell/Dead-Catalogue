# Audit of the method text on the view pages (W-0113)

2026-12-20. The owner's view: the pages' method text "should be behind a 'more info' or '?' Or 'about'", and "right now do not really do what you think they do, as it's really just AI trying to sound like it know what it's doing, it's behavioural rigour, it's fake and it's not really helpful for me". He did not list the problems, so that they would be found rather than patched one by one.

**How it was audited.** For each of the 15 view pages, I read the text in the page (static HTML) and the explanatory strings its script writes. I compared each claim with the code that computes the view (`src/*.py` module docstrings and `config/explore.yaml`). I judged each paragraph against one test: does it help the owner read this page? Sections 1 to 5 group the problems by kind; the table at the end judges every paragraph, one row each. No page changes.

---

## What is wrong, in five kinds

### 1. Purpose and method are mixed in the opening text

Counted from the opening paragraph of each of the 15 pages, using the kinds in the table at the end:

- **Purpose with no method (6):** Across the years, Affinity, Song length, Lineup, Slots and Turnover say what the page is for, with at most how to read it or where the data comes from.
- **Purpose joined to method (3):** Oddities ("bits above expected"), Runs ("set against chance") and Song walker ("× chance").
- **Purpose joined to unsupported claims (1):** Show map (section 3).
- **How to read joined to a wrong model, with no purpose line (1):** Repertoire ("spread evenly").
- **Definition stated with an interpretation (1):** Suites.
- **Assumption stated as finding (1):** Set two opens with "The second set had a shape" (section 3).
- **No opening text (2):** Year in review and One show.

So most pages say what they are for. The problem is on the seven where method, a wrong model or an unsupported claim sits in the same paragraph as the purpose, above the chart. No opening paragraph states a finding from the data. Three paragraphs on the site do, all below their charts: Turnover's song survival (the share played only once, a year on, 5 and 20 years on), Lineup's count of songs below 5% against the count chance gives, and Set two's share of second sets with Drums or Space.

### 2. Text that sounds rigorous and gives the reader nothing to act on

These sentences name a statistic without saying what a high or low value means for the shows or the songs:

| Page | Text | What the reader needs and does not get |
|---|---|---|
| Oddities | "'Bits above expected' shows the raw score: zero is a show as predictable as that period's own mix, one step up means its average song was half as likely." | What a score of 1 or 2 looks like in a setlist; which end of the scale holds the shows worth hearing |
| Affinity (script) | "Colour is (observed minus expected) over the square root of expected." | How strong a pairing has to be to matter |
| Lineup (script) | "Chance is a two-sided hypergeometric test per song, with no correction for testing many songs; the count against chance above is the check." | Whether any song's arrival with a player is more than chance, in one line |
| Turnover (script) | "The effective number of songs is exp of the entropy of the year's song shares" | That a year with a low number leaned on a few songs |
| Song walker | "'× chance' compares each count with what chance would give, keeping each song's traffic within its decade and kind of set." | Whether "3× chance" is a strong habit or noise |

None of these is wrong. Each states how the number was made, in terms that do not help the owner read it.

### 3. Claims the code does not support

| Page | Text | What the code does | Problem |
|---|---|---|---|
| Repertoire | "the top rows are songs whose longest gap would be very unlikely if their plays were spread evenly" (page text; the notes repeat "assumes plays spread evenly" in `docs/js/repertoire.js` line 227) | `repertoire.py`: the chance is that, if the song's plays fell **at random** among the shows from its debut to the end of the data, some gap would be at least this long. It is computed as a union bound capped at 1, which is an upper limit and not the probability | "Spread evenly" is a different model: evenly spread plays leave equal gaps. The text names the wrong comparison and calls an upper limit a likelihood |
| Show map | "the eras: the months where the mix of songs shifted, found from the data alone" | `eras.py`: change points depend on chosen settings: 10 principal components, a penalty per change, a minimum era of 6 months, and months with few shows merged | "From the data alone" hides the settings that decide how many eras there are |
| Oddities | "one step up means its average song was half as likely" | `surprise.py`: the score is the mean of minus log2 of each song's share. One bit above the baseline means the geometric mean of the song shares is half that of a typical show for the period | "Its average song" is loose: the average is a geometric mean of song shares, and it is measured against the period's baseline. The text needs both words to say what is computed |
| Set two | "The second set had a shape: an opener, songs building into Drums and Space, a song coming out of them, and a closer." | `settwo.py` defines these four stages and counts the songs in each. It does not test that second sets followed this shape | An assumption of the code is stated as a finding about the band |
| Suites | "Both say which songs the band treated as one piece of music." | `suites.py`: a run of at least 3 songs adjacent in the same order in at least 5 shows | It is an interpretation stated as fact; the measure is adjacency |
| Show map | "A show far from its own year's cloud played songs from another time." | `showmap.py`: classical scaling of Jaccard distances to two dimensions | Two dimensions distort distances, and the page's own notes say so ("far does not always mean very different", `docs/js/showmap.js` line 153). Shows under 8 songs are not placed (`full_setlist_min_songs: 8`), so the limit is distortion, plus partial setlists of 8 songs or more. The lede states as fact what its own note qualifies |
| Song length (script) | "for a song that segued it usually includes the transition" | No measurement of how often | "Usually" has no count behind it |

### 4. Labels of rigour used unevenly

Taken from the notes each script writes:

| Page | Label | Where |
|---|---|---|
| Oddities | "What this shows is observed, not tested" | `oddities.js` 204 |
| Affinity | "Counts are observed, not tested" | `affinity.js` 151 |
| Song walker | "patterns here are observed, not tested" | `walker.js` 97 |
| Suites | "Counts are observed; how often common songs would line up by chance is not yet tested" | `suites.js` 82 |
| Show map | "Whether the eras line up with lineup changes more than chance is not yet tested" | `showmap.js` 155 |
| Runs | "Observed against this null, not a significance test" | `runs.js` 132 |
| Turnover, Slots | "Counts are observed" | `turnover.js` 210, `slots.js` 166 |
| Lineup | "observed, not a claim that the player caused it"; a per-song test is run | `lineup.js` 171 to 172 |
| Set two, Repertoire, Song length, Across the years, Year in review, One show | none | |

Seven wordings for one idea. Only Suites and Show map name what is untested; the others say "observed" without saying what test would settle the claim. Set two, which makes the strongest unsupported claim (section 3), carries no label. Repertoire calls its ranking "a conjecture to check" without saying how.

### 5. The caveat that matters is at the bottom

Each page ends with a block of notes on the data. On Oddities the most useful line for the reader is "a high score can come from a special event, a guest, or a gap in the data before it", and it sits under the chart after the counts of unmatched rows. On Song length, "one setlist source (deadlyarchive) records no segues" changes how the orange dots read, and it sits at the very bottom.

---

## A proposal for where method text goes

1. **On the first screen:**
   - the page's name and one line saying what it is for
   - the controls
   - the chart, with a subtitle naming the measure, unit and period (W-0110)

   No formulas.
2. **One "How this is worked out" panel** per page, closed by default. It uses the browser's own disclosure element (`<details>`), so it works without a script and does not touch the back button. It holds four parts, in plain words:
   - what is counted
   - what it is compared with
   - the settings used, with their values
   - the limits that change how to read the result
3. **A "?" beside a measure's label** opens that measure's one-line meaning in the same panel. The glossary page from W-0109 holds every measure's definition in one place.
4. **Each claim says what kind it is.** "Tested against chance (how)", "not yet tested: would need (test)" or "a reading of the picture", in one wording across the site.
5. **The text claims nothing the code does not do.** Each sentence in the panel names the function or setting it describes, so a test can check that the text and the setting agree, such as "6 months" in the text against `min_segment: 6`.

## Proposed items (not added)

1. Correct the seven claims in section 3 to say what the code does. This is a text change, with a test per claim that the number quoted matches the setting.
2. Move each page's method text into a closed "How this is worked out" panel, leaving one line of purpose on the first screen.
3. Add a glossary of measures, linked by "?" from each label (shared with W-0109).

---

## Every paragraph, judged

One row per paragraph of each view page: the static text in `docs/<page>.html` and the explanatory text its script writes (`docs/js/<page>.js`, line given). Kind: P purpose, R how to read, M method, D data limit, F finding. Helps: whether it helps the owner read the page. Holds: whether the code does what it says. Error messages and tooltips are left out.

| Page | Where | Opens with | Kind | Helps | Holds |
|---|---|---|---|---|---|
| Across the years | html | "Thirty years of shows at a glance" | P | Yes | Yes |
| Across the years | html | "One row per year, one cell per week" | R | Yes | Yes |
| Across the years | js 123 | "The N most played songs. Each line is the share" | R, D | Yes | Yes |
| Across the years | js 157 | "For each year, the bar spans the middle half" | R | Yes | Yes |
| Across the years | js 187 | "N shows are tagged as officially released" | D | Yes: a tag can mean part of a show | Yes |
| Across the years | js 196 | "From N shows with a setlist; a song counts once per show" | D | Partly | Yes |
| Affinity | html | "Which songs turned up in the same shows more often than chance" | P, R | Yes | Yes: rows are in average-linkage cluster order (`affinity.py`) |
| Affinity | js 148 to 149 | "Chance keeps each song's number of shows ... Colour is (observed minus expected) over the square root of expected" | M | No: gives the formula, not what a strong colour means | Yes |
| Affinity | js 150 | "The repertoire changed over time, so songs from different years look apart" | D | Yes: the most useful line on the page, at the bottom | Yes |
| Affinity | js 151 | "A pair segues when ... Counts are observed, not tested" | M, label | Partly | Yes |
| Song length | html | "How long each song ran, year by year" | P, D | Yes | Yes: soundboard identifiers are tried first (`durations_run.py`) |
| Song length | html | "Share of each year's song performances that have a time" | R | Yes | Yes |
| Song length | js 119 to 120 | "N timed performances. The line is each year's median" | R | Yes | "usually includes the transition" has no count |
| Song length | js 197 to 200 | "N of M song performances have a time ... deadlyarchive records no segues" | D | Yes: changes how the orange dots read; at the bottom | "usually" has no count |
| Lineup | html | "Who was in the band at each show" | P | Yes | Yes |
| Lineup | html | "One row per musician; each bar runs from a stint's first show" | R | Yes | Yes |
| Lineup | html | "Tap a chair to open it ... each count is also given per 100 shows" | R | Yes | Yes |
| Lineup | js 136 to 137 | "N songs tested: chance alone would put about M below 5%" | M, F | Yes: the one line that says whether anything beat chance | Yes |
| Lineup | js 167 to 171 | "Presence comes from each show's personnel facts" | M, D | Partly | Yes |
| Lineup | js 172 | "Chance is a two-sided hypergeometric test per song" | M | No | Yes |
| Oddities | html | "Each show's songs are judged against what the band played in the months before" | P, M | First two sentences yes; the "bits" sentence no | "average song" loose (section 3) |
| Oddities | js 176 to 177 | "Odder than N% of the full shows within ..." | R | Yes | Yes |
| Oddities | js 201 to 203 | "N shows have a setlist; M have at least ..." | D | Partly | Yes |
| Oddities | js 204 | "observed, not tested: a high score can come from a special event, a guest, or a gap" | D, label | Yes: at the bottom | Yes |
| Repertoire | html | "One row per song, one column per year" | R, M | Partly: the sort descriptions help; the chance model is wrong | No: "spread evenly" (section 3) |
| Repertoire | js 224 to 226 | "N of M songs shown ... a gap can also be a hole in the data" | D | Yes | Yes |
| Repertoire | js 227 | "The absence ranking assumes plays spread evenly ... a conjecture to check" | D, label | Partly | No: repeats the wrong model |
| Runs | html | "When the band played several nights at one venue, did it repeat songs?" | P, M | Yes | Yes (`runs.py`) |
| Runs | html | "Each dot is a run ... Below 100% means fewer repeats than chance" | R | Yes | Yes |
| Runs | js 130 to 132 | "N runs: two or more shows in a row at the same venue name ... not a significance test" | M, D | Partly: "a long run must repeat some songs" matters | Yes |
| Set two | html | "The second set had a shape" | assumption as F | No | No (section 3) |
| Set two | js 32 | "N second sets; M had Drums or Space" | F | Yes | Yes |
| Set two | js 68 to 69 | "A second set is a set labelled as the second ... Before 1980 fewer second sets list Drums or Space" | D | Yes | Yes |
| One show | js 113 to 114 | "N shows have a setlist; this is the setlist the catalogue chose" | D | Yes | Yes |
| Show map | html | "Every show with a full setlist, placed so that shows with similar songs sit close" | P, R, two claims | Partly | No: "far ... another time" and "from the data alone" (section 3) |
| Show map | js 153 | "N of M shows have at least 8 songs ... far does not always mean very different" | M, D | Yes: corrects its own lede | Yes |
| Show map | js 154 | "Eras: each month's song shares ... PELT" | M | No | Yes, and it lists the settings the lede says are not there |
| Show map | js 155 | "Whether the eras line up with lineup changes more than chance is not yet tested" | D | Yes | Yes |
| Slots | html | "Where in the show a song was played" | P | Yes | Yes |
| Slots | js 164 to 166 | "The first song of a show is its opener whatever its set" | M | Yes: needed to read the slots | Yes |
| Suites | html | "A suite is a run of songs played back to back ... treated as one piece of music" | R, interpretation | Partly | Interpretation stated as fact (section 3) |
| Suites | js 79 to 82 | "A suite is at least 3 songs in the same order ... not yet tested" | M, D | Partly | Yes |
| Turnover | html | "The repertoire as a whole: how big it was each year" | P | Yes | Yes |
| Turnover | html | "How many shows with a setlist fell between one play of a song and its next" | R | Yes | Yes |
| Turnover | js 154 | "The N most played songs, each a band as thick as its share" | R | Yes | Yes |
| Turnover | js 180 to 182 | "Of N songs, the share still being played ... N% were played only on the day they debuted" | F | Yes: one of three stated findings, all below their charts | Yes |
| Turnover | js 207 to 210 | "The effective number of songs is exp of the entropy ... rarefaction ... Jaccard" | M | Partly: the rarefaction reason helps, the entropy line does not | Yes |
| Song walker | html | "Pick a song to see what came before and after it ... '× chance'" | P, M | Partly: "× chance" has no sense of strength | Yes |
| Song walker | html | "Pick a song above and a song here to see the likeliest way" | R | Yes | Yes |
| Song walker | js 80 | "Songs never played straight after ... two closers count as avoiding each other" | D | Yes | Yes |
| Song walker | js 95 to 97 | "A set break is not a transition ... observed, not tested" | M, D, label | Partly | Yes |
| Song walker | js 158 | "For each year, the show ... whose song-to-song steps were likeliest" | M, D | Partly | Yes |
| Year in review | js 65 | "Each square is a day, weeks run left to right" | R | Yes | Yes |
| Year in review | js 167 to 168 | "Counts are of shows with a setlist ... The oddest show is ranked against" | D, M | Partly | Yes |

Counts: 54 paragraphs. Helps: 34 yes, 16 partly, 4 no. Holds: 46 yes; 8 paragraphs carry the 7 claims of section 3 (Repertoire and Song length each in two). Three of the four "no" for helps are method paragraphs that name a formula; the fourth is Set two's opening assumption. Five of the 8 paragraphs that do not hold are the opening text above the chart.

Coverage: every page's static paragraphs and every explanatory string its script writes were read. Labels, buttons, tooltips, error messages and the B versions (years-b, slots-b) were not judged.
