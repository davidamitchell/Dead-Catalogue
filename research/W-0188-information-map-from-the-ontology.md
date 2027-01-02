# What goes on which page, starting from the ontology (W-0188)

Plan, 2027-01-02. Question: if the site follows the [ontology](https://github.com/davidamitchell/Dead-Catalogue/blob/984c004/docs/ontology.md), which things get a page, what does each hold, how do they link, what happens to today's pages, and in what order is it built? It proposes an information map. It builds nothing and changes no page, name or address.

It reads the ontology as it stands at commit 984c004 (pull request 15, not yet merged). Where it leans on a line marked proposed or open there, it says so. Today's pages and sections are taken from [W-0178](W-0178-what-the-site-holds-now.md), and the four ways from [W-0179](W-0179-ways-to-organise-the-site.md).

---

## The plan in short

- **A page for each thing the ontology names and the catalogue can say something about**: each composition, show and person now; each venue later. The one band held is what the home page is about.
- **A performance is a line on its show's page with its own address**, not a page of its own. So is a set.
- **Years, months, seasons, weekdays and states are not things in the ontology.** They are ways of grouping shows, and their pages sit under Shows and Places.
- **Charts are questions asked of many things**, not things. They sit together on one Charts page, and each is also linked from the list and the pages it is about.
- **Every relation is a link in both directions.**
- **Menu**: Songs, Shows, Years, People, Places, Charts, Search.

## The test for a page

A thing gets its own page when all three hold: the ontology says when two mentions are the same one; a reader would want to point to it; and the catalogue holds something of its own to say about it. A thing that passes the first two and not the third keeps a place in the map and gets no page until the data is there. This test is proposed here, not taken from the ontology.

## Each concept

"Held" is what the catalogue's data can fill today.

| Concept | Address | What it is for | What it holds | Held |
|---|---|---|---|---|
| Composition (the site says "song") | A page each | Everything about one piece of music | How often and when it was played; what came before and after; what it never led into; where it sat in a show; its length over the years; what shared its shows; every performance | Yes, except who wrote it |
| Performance | A line on its show's page, with an address | One playing, that others can point to | Its composition, set, place in the set, length, whether it ran into the next | Yes, except who sang or played on it |
| Show | A page each, early and late apart | Everything about one night | Venue, sets in order, segues and returns, who the sources name, runs, what else happened on the date, how unusual it was and which shows it resembles | Yes |
| Set | A part of the show page, with an address | Order within a show | Its performances in order | Yes |
| Person | A page each | Everything about one person, in every role | Years, instruments, stints, shows, who they played alongside, what arrived and left in their time | Yes, for musicians. Writers are not held |
| Band | The home page, while one band is held; a page each after that | What the catalogue holds for it | Figures and the way into everything | One band held |
| Venue | A page each, later | Everything about one place | Shows there, what was played there | No: 1,051 spellings not yet matched to places |
| Recording | None | | | No: recordings were removed (ADR-0027) |
| A person hearing a performance | None yet | | | No: listening data is a later phase |

Composition is settled as the thing performed; the wording of its rule is proposed. The band rule is proposed.

**Drums and Space are compositions.** The ontology page states this as settled for Drums; for Space it follows from the proposed rule. Today they have no page and are left out of song counts. Under this map each gets a page and is counted, listed under Songs, because that is the word listeners use for the list. That changes the song counts and positions shown on several pages.

**A free one-off jam is a performance of no composition** (settled), so it gets a line on its show's page and no composition page. The data has one entry, "Jam", at 499 shows, and cannot say which were free, which sat inside a song and which were planned. "Jam" has no page today; it stays that way, and the site does not claim to count one-off jams. That something is a jam is said of the performance (proposed), and the data does not record it.

**Performances without a show**, at a soundcheck or a studio session, are allowed by the ontology. The data holds some such sets and the site leaves them out. They stay out in this phase, because every page here is reached through shows.

## Other relations, and how pages link

| Relation | Shown on | Links to | Held |
|---|---|---|---|
| Performance of a composition | Show page setlist; composition page, every performance | Each other | Yes |
| Performance at a show | Composition page, every performance, to the line on the show page | The show | Yes, but only a composition's first playing in a show has an address today |
| One composition followed by another | Composition page, before and after; Charts | Both compositions, and the shows where it happened | Yes |
| A performance resumes another | Show page, on both lines; across two shows is proposed | Each other | No: the data shows a song twice, not that it was left unfinished |
| A person performed | Show page, musicians; person page, every show | Each other | By show, not by performance |
| A person belongs to a band | Person page, stints | The band | Stints are held. The rule is proposed, so the page does not call anyone a member |
| A person wrote a composition | Composition page and person page | Each other | No |
| A person formed a band; one band renamed, carries on or covers another | Person and band pages | Each other | No: one band held |
| A show at a venue | Show page; venue page | Each other | The venue's name is shown; no page to link |

A link says what it means: the words around it name the relation ("comes after", "played at"), and where HTML has a `rel` value that says it, such as `next` and `prev` for the shows either side, the link carries it.

## Charts and groupings

**Charts.** Eight, each comparing many compositions or many shows. One Charts page lists them under two headings, and the Songs and Shows lists each link their own four. A thing's page links every chart it appears in, opened at that thing where the chart can be.

| Under Songs | Under Shows |
|---|---|
| Songs by year | Shows over the years |
| Openers, closers and encores | Unusual shows |
| Songs played together | Similar shows and eras |
| New and dropped songs | Runs of shows |

**Groupings of shows.** Years, months, seasons and weekdays come from a show's date, which is the day it started (settled). A year gets a page each and a Years entry in the menu, because it is how a reader narrows 2,362 shows first; months, seasons and weekdays are listed under Shows. States sit under Places and become the way down to venues.

**The question "what was played only once?"** is answered on the Songs list, by ordering on number of performances.

## What happens to each page we have

| Today | Under this map |
|---|---|
| Home | Stays. Shorter list, in the menu's order |
| Songs, and Bustouts | Stay. Songs gains Drums and Space, and its four charts |
| Each song | Stays; gains the sections from Song walker, Slots and Song length |
| Shows, and each show | Stay; a show gains One show's sections, its unusualness score and its nearest shows |
| People, and each person | Stay; gain Lineup's sections |
| States, each state | Stay, under Places |
| Months, seasons, each one | Stay, under Shows |
| Year in review | Becomes a page per year, with a list of years |
| Weekdays | A list, and a page per weekday, under Shows |
| One show | Folded into the show pages; its date picker and Random show go to the Shows page |
| Song walker | Before, after and never: to song pages. Chain from one song to another: to Songs played together. Most typical show of each year: to year pages |
| Slots, Set two | One chart, Openers, closers and encores; a year's openers to its year page |
| Song length | To song pages; how much is timed to What the numbers mean |
| Suites, Affinity | One chart, Songs played together |
| Across the years | Its song charts to Songs by year; its show charts to Shows over the years |
| Repertoire | Songs by year; its top 25 to the Songs list |
| Turnover | New and dropped songs; its river to Songs by year |
| Oddities, Show map, Runs | Charts, renamed Unusual shows, Similar shows and eras, Runs of shows |
| Lineup | Stints and changes to the People list; keyboard chair and with and without to person pages |
| Setlist search | Search, in the menu |
| Measures | What the numbers mean |

Every old address keeps working: the old file stays and forwards, as W-0178 describes. No section is dropped; W-0179's table places all 54.

## How this relates to the four ways

Ways 2 and 3 in W-0179 have the same pages and differ only in where charts are listed. **This map is both**: way 3's Charts page, plus way 2's links from each list to its own charts. A chart still has one address, so listing it twice adds two short lists and no pages.

The ontology supports that pair over the others. Way 1 keeps pages that are kinds of chart with a box for picking a thing, so a composition stays spread over them although it is one thing. Way 4 organises by question; the ontology's own questions are answered here by a list or a chart, without chapters that every new question would have to fit into.

## What changes in phase 4

Phase 4 converts 18 older pages to complete HTML, one item each. Several would be converted and then folded away.

| Item | Change |
|---|---|
| W-0160 One show, W-0163 Song walker, W-0164 Song length, W-0165 Lineup | Not converted as pages. Their content is built complete into the show, song and person pages and the People list, and their recorded faults move with it |
| W-0162 Slots with W-0167 Set two; W-0168 Suites with W-0173 Affinity | One item per pair |
| W-0157 Year in review, W-0159 Weekdays | Become the year and weekday pages, as phase 4 already intends |
| W-0169 Across the years, W-0170 Turnover, W-0161 Repertoire | Converted as the charts named above |
| W-0158, W-0166, W-0171, W-0172, W-0174, W-0175 | As written |

Phase 4's Done when would be rewritten: 1 and 6 name 18 pages; 3 would have the date picker and Random show keep working on the Shows page instead of One show; 4 and 5 name pages and faults that move.

## The next phase

**Outcome** (proposed): every thing the catalogue can speak about has one page at one address; each relation it holds is a link both ways; no page asks a reader to pick a thing that has a page of its own; and the menu fits a phone screen with nothing hidden.

**Done when** (proposed):

1. Each composition, Drums and Space included, each show, person, year, month, season, state and weekday has one page, and each performance has an address on its show's page.
2. No page needs a pick from a box to show what has its own page. Find boxes, Search and a chart's own picker for comparing two stay.
3. Every relation the tables above mark as held is a link from both ends.
4. The menu shows all its entries on a 390 pixel screen without sideways scrolling. This needs the menu to wrap, which it does not today, over two rows, or three with the link home.
5. Every old address still leads to its content.
6. The pages are built complete, as phase 4 requires.

**Items**, in order. Each is one slice that can be previewed on a phone and stopped after. None is added to the backlog until the map is agreed.

| # | Slice | Why here |
|---|---|---|
| 1 | Trial one song page holding everything, on a preview: Playing in the Band, the heaviest of them | The longest page is the biggest risk, and it decides the shape of every song page |
| 2 | The menu, with today's pages behind it: Songs, Shows, Years (Year in review), People, Places (States), Charts (a page listing today's chart pages), Search; Shows links Months and Seasons | Cheap, visible, and fixes the menu at once |
| 3 | Every performance has an address | Later slices link to it |
| 4 | Show pages take One show's sections; old addresses forward; the date picker and Random show move to Shows | The clearest duplicate |
| 5 | A page per year and a list of years, without the two sections that come from other pages | Takes Year in review's seven sections |
| 6 | Song pages take Song walker's before, after and never | Follows the shape slice 1 settled |
| 7 | Song pages take Slots' one song | Same |
| 8 | Song pages take Song length | Same |
| 9 | Year pages take the most typical show and that year's openers | Closes Song walker's and Slots' year sections |
| 10 | Drums and Space as compositions; the Songs list can be ordered by number of performances | A counting change, reviewed on its own |
| 11 | Person pages and the People list take Lineup | Small |
| 12 | One chart: Openers, closers and encores, from Slots and Set two | Merge |
| 13 | One chart: Songs played together, from Suites, Affinity and Song walker's chain | Merge |
| 14 | Songs by year, from Repertoire, Turnover's river and the song charts of Across the years | Splits Across the years |
| 15 | Shows over the years, and New and dropped songs | The rest of Across the years and Turnover |
| 16 | Rename Unusual shows, Similar shows and eras and Runs of shows; each show page gets its unusualness score and nearest shows | The chart and the show then agree |
| 17 | Every thing page links the charts it appears in, and each band, before-and-after and person link goes both ways | Closes the pages nothing links to |
| 18 | Weekday pages | Small |
| 19 to 24 | The rest of phase 4, one item a slice: the glossary (W-0158), key figures (W-0175), Runs (W-0166), Unusual shows (W-0171), Similar shows (W-0172), Search (W-0174) | Pages that keep their shape |

Later, each needing data first: venue pages (W-0068, W-0091), writers, more bands and their relations, listening.

## Where a phone tests the map

The ontology says what exists, not what is usable. Each of these can send the map back for a change:

- **Song page** (slice 1): can a reader reach the section they want without scrolling through the others? Today Bertha's page is 8.7 phone screens before gaining anything. If not, the page splits into a few addresses under the one song, and "everything on one page" is wrong.
- **Menu and Charts** (slice 2): can a reader find which songs opened shows in two taps from home? If not, the charts belong under Songs and Shows only, which is way 2.
- **Show page** (slice 4): does the setlist stay first on the screen with the added sections?
- **Names** (slices 2 and 12 to 16): does each say what the page holds to someone who has not seen it?

Taps and screens are measured as in W-0179, so before and after compare.

## What the ontology does not yet decide, where the plan needs it

| Question | If yes | If no |
|---|---|---|
| Are Feedback and named jams such as Blues Jam compositions? It turns on how much must be settled beforehand, which is open | Each has a page and is counted (the named jams already do) | Feedback stays a line in setlists, and named jams other than Spanish Jam lose their pages and become lines |
| Is the proposed rule for belonging accepted? | Person pages say who was a member and who played with the band | Pages show stints and no label, which is the plan until then |

No other open point changes a page the catalogue can build with what it holds.

## Limits

- Nothing has been built or tried on a phone. Page lengths under this map are unknown.
- The one-off jam question cannot be answered from the data held.
