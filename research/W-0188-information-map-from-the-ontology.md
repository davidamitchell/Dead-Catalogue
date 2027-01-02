# What goes on which page, starting from the ontology (W-0188)

Plan, 2027-01-02. Question: if the site follows the [ontology](../docs/ontology.md), which things get a page, what does each hold, how do they link, what happens to today's pages, and in what order is it built? It proposes an information map. It builds nothing and changes no page, name or address.

Where it leans on a line marked proposed or open there, it says so. Today's pages and sections are taken from [W-0178](W-0178-what-the-site-holds-now.md), and the four ways from [W-0179](W-0179-ways-to-organise-the-site.md).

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

**Drums and Space are compositions.** That is settled for both. Today they have no page and are left out of song counts. Under this map each gets a page and is counted, listed under Songs, because that is the word listeners use for the list. That changes the song counts and positions shown on several pages.

**The Main Ten and Playing in the Band are one composition** (settled). The site has a page for each: The Main Ten at 9 shows, 1969 to 1970, and Playing in the Band at 595, with no show on both. Under this map there is one page, Playing in the Band, counting both. Setlists keep showing "The Main Ten" where that was played, linked to the shared page, and `songs/the-main-ten.html` forwards there. The catalogue lists them as two songs, so this needs a recorded merge and a name kept per performance; today's song aliases only match spellings.

**A composition that is left and comes back later to be finished is two performances of it**, the second resuming the first (settled; that the song was left "unfinished" is proposed wording, and so is resuming at a later show). Two pages for reprises fit this and merge, as The Main Ten does:

- **Playing in the Band Reprise**, 17 shows, 1984 to 1993. Playing in the Band is not in the same setlist at any of them, and was played between one and five shows earlier at every one. This leans on the proposed line that resuming can cross shows.
- **Not Fade Away Reprise**, 26 shows, each with Not Fade Away earlier the same night.

Each keeps "Reprise" as its name in setlists, and its old address forwards to the song's page. Playing in the Band then counts 621 shows and Not Fade Away stays at 556. The map does not build the link from a reprise to the performance it resumes. **Hey Jude Reprise** does not fit: Hey Jude was played that night at only 1 of its 28 shows. It keeps its page and is listed as open below.

**A free one-off jam is a performance of no composition** (settled), so it gets a line on its show's page and no composition page. The data has one entry, "Jam", at 302 shows in the setlists the site uses (499 across all sources), and cannot say which were free, which sat inside a song and which were planned. "Jam" has no page today; it stays that way, and the site does not claim to count one-off jams. That something is a jam is said of the performance (proposed), and the data does not record it.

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
| Home | Stays. Shorter list, in the menu's order, changed with the menu |
| Songs, and Bustouts | Stay. Songs gains Drums and Space, and its four charts |
| Each song | Stays; gains the sections from Song walker, Slots and Song length |
| Shows, and each show | Stay; a show gains One show's sections, its unusualness score and its nearest shows |
| People, and each person | Stay; gain Lineup's sections |
| States, each state | Stay, under Places, including the page for the 66 shows with no state or province recorded |
| Months, seasons, each one | Stay, under Shows |
| Year in review | Becomes a page per year, with a list of years |
| Weekdays | A list, and a page per weekday, under Shows |
| One show | Folded into the show pages; its date picker and Random show go to the Shows page |
| Song walker | Before, after and never: to song pages. Chain from one song to another: to Songs played together. Most typical show of each year: to year pages |
| Slots, Set two | One chart, Openers, closers and encores; a year's openers to its year page; Set two's tables of songs into and out of Drums or Space, the two combined as they are today, also to both the Drums and Space pages |
| Song length | To song pages; how much is timed to What the numbers mean |
| Suites, Affinity | One chart, Songs played together |
| Across the years | Its song charts to Songs by year; its show charts to Shows over the years |
| Repertoire | Songs by year, with its top 25 |
| Turnover | New and dropped songs; its river to Songs by year |
| Oddities, Show map, Runs | Charts, renamed Unusual shows, Similar shows and eras, Runs of shows |
| Lineup | Stints and changes to the People list; keyboard chair and with and without to person pages |
| Setlist search | Search, in the menu |
| Measures | What the numbers mean |

No section is dropped; W-0179's table places all 54, and this map follows it except for Repertoire's top 25, which stays with Songs by year.

### Pages that move in more than one step

Song walker, Slots, Across the years and Turnover are emptied over several slices. The old page stays until its last section has moved. Each section that has gone is replaced there by a link to where it went, so nothing shows twice. Where the address names a song, a small script points that link at the song's page. The forwards below start with the last move.

### Where old addresses lead

Every old file stays and forwards, keeping the part of the address after `?` or `#`, which needs a small script (W-0178). Without scripts the old file shows a plain link.

| Old address | Leads to |
|---|---|
| `show.html`, `show.html#DATE` or `#DATE-2` | The Shows page; with a date, that show's page |
| `show.html?song=X#DATE` | That show's page, at the performance of X |
| `walker.html?song=X`, with or without `from` and `to` | Song X's page, at before and after, keeping the years |
| `walker.html`, with or without `from` and `to` | Songs played together, keeping the years |
| `slots.html?song=X` | Song X's page, at where it sat in a show |
| `slots.html` with `year` or `closer`, with or without `song` | Openers, closers and encores, keeping all of them |
| `slots.html`, `settwo.html` | Openers, closers and encores; Set two at its section |
| `lengths.html#Name` | That song's page, at length |
| `lengths.html` | Songs |
| `years.html#YYYY`, `years.html` | That year's page; the list of years |
| `weekdays.html?day=saturday`, `weekdays.html` | That weekday's page; the list of weekdays |
| `repertoire.html`, with or without `song` | Songs by year, keeping the song |
| `across.html` with `rank`, `as`, `from` or `to` | Songs by year, keeping them |
| `across.html` | Shows over the years, which links Songs by year |
| `turnover.html?river=share`, with or without `io` and `per` (`river` decides) | Songs by year, keeping the setting |
| `turnover.html`, with or without `io` and `per` | New and dropped songs, keeping them |
| `suites.html`, `affinity.html` with or without `from` and `to` | Songs played together, keeping the years |
| `lineup.html` | People |
| `songs/the-main-ten.html`, `songs/playing-in-the-band-reprise.html`, `songs/not-fade-away-reprise.html`, and any older address above that names one of those three, except `show.html?song=X#DATE`, which still goes to the show | The merged song's page |
| `oddities.html`, `showmap.html`, `runs.html`, with or without `#` | The same file under its new title; nothing forwards |
| `search.html` with its fields, `glossary.html#entry` | The same file |

## Controls

Every control stays, moved with its section, unless this table names it as dropped.

| Page and control | Where it goes |
|---|---|
| Song walker: From and To year menus; "Most often" and "Most above chance" | Both, on the song page's before and after, and on the chain in Songs played together |
| Song walker: song find box | On the chain, to choose where it starts. Dropped on song pages, which are one song |
| Song walker: "To" find box | The chain |
| Song walker: setlists that open under the most typical shows | Dropped: the year page links to the show page, which holds the setlist |
| Slots: year and set-one closer menus | Openers, closers and encores |
| Slots: table view of where a song sat | Song page |
| Slots: song find box | Dropped: the Songs page's find box reaches the song |
| Set two: decade buttons | Openers, closers and encores; the Drums and Space pages show the combined table with the same buttons |
| One show: date picker, Random show | Shows page |
| Year in review: calendar, press and hold then drag | Year page |
| Year in review: "Go to a year" menu | Dropped: the list of years, and previous and next |
| Year in review: "Every show this year, as a list" | Year page |
| Song length: song find box | Dropped, as for Slots |
| Song length: "Median and spread" and "Every performance"; press and hold | Song page, length |
| Weekdays: day buttons; "Every show" for the day | Links to the weekday pages; the list on each |
| Repertoire: four orders, find box, paging, and its top 25 in the chosen order | Songs by year |
| Across: "All shows" and "Officially released"; released shows by year | Shows over the years |
| Across: rank song menu; Rise and fall's two years and its switch | Songs by year |
| Turnover: Count or Share, Year or Decade, table view | New and dropped songs |
| Turnover: Activity or Share of plays | Songs by year, with the river |
| Suites: Suites or Returns, Most shows or Longest, find box | Songs played together |
| Affinity: From and To; leave out pairs that segue | Songs played together |
| Lineup: include songs played only once | People |
| Lineup: keyboard chair breakdowns | Person pages |
| Oddities, Show map, Runs, glossary, Search | Unchanged |

The "About this page" text on each page goes with its content; a merged page gets one new one.

## How this relates to the four ways

Ways 2 and 3 in W-0179 have the same pages and differ only in where charts are listed. **This map is both**: way 3's Charts page, plus way 2's links from each list to its own charts. A chart still has one address, so listing it twice adds two short lists and no pages.

The ontology supports that pair over the others. Way 1 keeps pages that are kinds of chart with a box for picking a thing, so a composition stays spread over them although it is one thing. Way 4 organises by question; the ontology's own questions are answered here by a list or a chart, without chapters that every new question would have to fit into.

## What changes in phase 4

Phase 4 converts 18 older pages to complete HTML, one item each. Several would be converted and then folded away.

| Item | Change |
|---|---|
| W-0160 One show, W-0163 Song walker, W-0164 Song length, W-0165 Lineup | Not converted as pages. Their content is built complete into the show, song and person pages, the People list and Songs played together, and their recorded faults move with it |
| W-0162 Slots with W-0167 Set two; W-0168 Suites with W-0173 Affinity | One item per pair |
| W-0157 Year in review, W-0159 Weekdays | Become the year and weekday pages, as phase 4 already intends |
| W-0169 Across the years, W-0170 Turnover, W-0161 Repertoire | Converted as the charts named above |
| W-0158, W-0166, W-0171, W-0172, W-0174, W-0175 | As written |

Phase 4's Done when would be rewritten. 1 and 6 name 18 pages. 3 would read: every control these pages have today still works wherever its section now is, except those the controls table names as dropped. 4 and 5 name pages and faults that move.

## The next phase

**Outcome** (proposed): every thing the catalogue can speak about has one page at one address; each relation it holds is a link both ways; no page asks a reader to pick a thing that has a page of its own; and the menu fits a phone screen with nothing hidden.

**Done when** (proposed):

1. Each composition, Drums and Space included, each show, person, year, month, season, state and weekday has one page, and each performance has an address on its show's page.
2. No page needs a pick from a box to show what has its own page. Find boxes, Search and a chart's own picker for comparing two stay, and every control not named as dropped still works.
3. Every relation the tables above mark as held is a link from both ends, added by the slice that builds that relation.
4. The menu shows all its entries on a 390 pixel screen without sideways scrolling. This needs the menu to wrap, which it does not today, over two rows, or three with the link home.
5. Every old address leads where the address table says.
6. The pages are built complete, as phase 4 requires.

**Before slice 1, a cheap test.** A static mockup of the whole Playing in the Band page at 390 pixels wide, against the same page with a summary and links to its sections at the top. Find three things on each: what followed the song in a chosen span of years, its longest performance, and one particular performance. It is a step of this plan and has not been made.

**Items**, in order. Each is one slice that can be previewed on a phone and stopped after. None is added to the backlog until the map is agreed.

| # | Slice | Why here |
|---|---|---|
| 1 | Merge The Main Ten and Playing in the Band Reprise into Playing in the Band, and Not Fade Away Reprise into Not Fade Away; old addresses forward; setlists keep the names | The trial page must be the real one |
| 2 | Drums and Space as compositions; the Songs list can be ordered by number of performances | Changes counts and positions, so it comes before any figure moves |
| 3 | Trial one song page holding everything, on a preview: Playing in the Band, the heaviest of them | The longest page is the biggest risk, and it decides the shape of every song page |
| 4 | The menu and Home, with today's pages behind them: Songs, Shows, Years (Year in review), People, Places (States), Charts (a page listing today's chart pages), Setlist search; Shows links Months and Seasons | Cheap, visible, and fixes the menu at once |
| 5 | Every performance has an address | Later slices link to it |
| 6 | Show pages take One show; the date picker and Random show move to Shows | The clearest duplicate |
| 7 | A page per year and a list of years, without the two sections that come from other pages | Takes Year in review's seven sections |
| 8 | Song pages take Song walker's before, after and never, with their controls and links to the shows | Follows the shape slice 3 settled |
| 9 | Song pages take Slots' one song | Same |
| 10 | Song pages take Song length | Same |
| 11 | Year pages take the most typical show and that year's openers | Closes those year sections |
| 12 | Person pages and the People list take Lineup; Home and the people link each other | Small |
| 13 | One chart: Openers, closers and encores, from Slots and Set two; Drums and Space tables on their pages | Merge |
| 14 | One chart: Songs played together, from Suites, Affinity and Song walker's chain | Merge |
| 15 | Songs by year, from Repertoire, Turnover's river and the song charts of Across the years | Splits Across the years |
| 16 | Shows over the years | The rest of Across the years |
| 17 | New and dropped songs | The rest of Turnover |
| 18 | Unusual shows, renamed and complete; each show page gets its unusualness score | Chart and show agree |
| 19 | Similar shows and eras, renamed and complete; each show page gets its nearest shows | Same |
| 20 | Runs of shows, renamed and complete | Same |
| 21 | Weekday pages | Small |
| 22 | The glossary | Keeps its shape |
| 23 | Key figures on the home and songs pages | Keeps its shape |
| 24 | Setlist search says it needs a script and links onward | Keeps its shape |

A slice that builds a chart also links it from the thing pages that appear in it.

## When each page stops loading by script

ADR-0036 asks for content in the page as built, with scripts only for what needs one. After the slice named, nothing on that page waits for a script to appear. `links.js`, which turns names into links, stays only where a setting redraws names. `lead.js`, which writes each page's opening figures, goes from every page.

| Older page | Slice | What script remains, and why |
|---|---|---|
| Year in review | 7 | Reading the calendar by touch, and redrawing it to fit the screen |
| What the numbers mean | 22 | Find box |
| Weekdays | 21 | None |
| One show | 6 | Date picker and Random show, on Shows; on a show page, redrawing its arcs to fit the screen |
| Repertoire | 15 | Orders, find, paging, reading the chart by touch |
| Slots | 13 | Year and closer menus |
| Song walker | 14 | Year menus, the order switch, and the chain's find boxes |
| Song length | 10 | Chart switch and reading by touch |
| Runs | 20 | Choosing a run on the chart |
| Lineup | 12 | The played-once setting, reading by touch |
| Set two | 13 | Decade buttons |
| Suites | 14 | Lists, order, find |
| Across the years | 16 | Released setting, rank and year menus, reading by touch (song charts end at 15) |
| Turnover | 17 | Count, share and period settings, reading by touch (the river ends at 15) |
| Oddities | 18 | Measure, form and fragment settings, reading by touch |
| Show map | 19 | Reading the map by touch, the "?" buttons |
| Affinity | 14 | Year menus, the segue setting, reading by touch |
| Search | 24 | All of it: results depend on what is typed, the exception phase 4 names |

## Left out for now

The map has no link for these, because nothing held can fill them: who wrote a composition; a band formed, renamed, carried on or covered; membership; who played on a single performance; a performance resuming another; that a performance was a jam; performances without a show; recordings; who heard what.

Later, each needing data first: venue pages (W-0068, W-0091) with cities under Places, writers, more bands and their relations, listening.

## Where a phone tests the map

The ontology says what exists, not what is usable. Each of these can send the map back for a change:

- **Song page** (the mockup, then slice 3): can a reader reach the section they want without scrolling through the others? Today Bertha's page is 8.7 phone screens before gaining anything. If not, the page splits into a few addresses under the one song, and "everything on one page" is wrong.
- **Menu and Charts** (slice 4): can a reader find which songs opened shows in two taps from home? If not, the charts belong under Songs and Shows only, which is way 2.
- **Show page** (slice 6): does the setlist stay first on the screen with the added sections?
- **Names** (slices 4 and 13 to 20): does each say what the page holds to someone who has not seen it?

Taps and screens are measured as in W-0179, so before and after compare.

## What the ontology does not yet decide, where the plan needs it

| Question | If yes | If no |
|---|---|---|
| Are Feedback and named jams such as Blues Jam compositions? It turns on how much must be settled beforehand, which is open | Each has a page and is counted (the named jams already do) | Feedback stays a line in setlists, and named jams other than Spanish Jam lose their pages and become lines |
| Is Hey Jude Reprise part of Hey Jude? It is mostly played without it | Its page merges into Hey Jude's | It keeps its own page, as now |
| Is the proposed rule for belonging accepted? | Person pages say who was a member and who played with the band | Pages show stints and no label, which is the plan until then |

No other open point changes a page the catalogue can build with what it holds.

## Limits

- Nothing has been built or tried on a phone. Page lengths under this map are unknown.
- The one-off jam question cannot be answered from the data held.
