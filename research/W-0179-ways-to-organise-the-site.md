# What people come to find, and four ways to organise the site (W-0179)

Spike, 2026-12-29. Question: what do people, the owner first, come to a catalogue like this to find, and how do other sites divide the same kinds of content into pages, arrange their top level and name things? It ends with four ways to organise this site. The owner picks; nothing is changed by this spike. It uses the section table of [W-0178](W-0178-what-the-site-holds-now.md).

**Three kinds of statement, kept apart.** *He said*: his words, quoted with the date. *Seen*: something read or measured. *Guess*: mine.

---

## What matters most

1. **The owner described this site by thing before any page existed.** *He said* (2026-12-12): "I want to know about the shows and the songs and their evolution through time and things that come in and go out", and "Pick a song. What are the other songs what are all the songs that follow it? ... What about just in this time frame? Click on the next song." That starts from a song and moves to the next song. It was built as a separate page with a search box, and the song pages came nine days later.
2. **Every catalogue studied has a page per thing.** What differs is where the comparisons go: on a shelf of their own (Baseball Savant, Basketball-Reference, the printed DeadBase) or worked into the page for the thing (HockeyViz teams, The Session).
3. **Modern sports sites show the pattern and its price.** Savant's player page and its leaderboards hold the same measures and link both ways, which our song pages and charts do only in part. Savant also shows the risk: 74 links to leaderboards on its home page, and a player page 18 phone screens long.
4. **Walking from song to song needs no page of its own.** On lichess each chess opening has a page listing its popular continuations, and each continuation is a link to its own page. The Session does it for Irish tunes: "This tune gets played in sets together with…". Our song pages already have those links. They lack the span of years, the comparison with chance and the "never" list.
5. **Two things he asked about in the first conversation cannot be asked from a song today.** *He said*: "Does something only happen in one city?" and "Time of year." The state and month pages answer from their side. A song's page has neither.

**My pick: organise by thing, with the comparisons for each kind of thing listed under it** (way 2 below).

---

## What the owner has come for

Every ask of his I found about what the data should tell him, from the first exploration thread (2026-12-12), the backlog and the project chat. Asks about design, process or tooling are left out. Kinds of use are from [W-0111](W-0111-kinds-of-use.md). Taps and screens were measured on the built site at iPhone 13 size (664 pixels visible), starting at the home page: a tap is a press on a link, box or menu, and choosing from a menu counts two; screens are how far the page has to be scrolled in total. Dark Star, New York and spring are my examples.

| What he asked, in his words | Date | Kind of use | Starts from | Where it is now | Taps | Screens |
|---|---|---|---|---|---|---|
| "what are all the songs that follow it? What are all the songs that precede it?" | 12-12 | Exploring | A song | The song's page | 3 | 4.7 |
| "What about just in this time frame?" | 12-12 | Exploring | A song | Song walker | 6 | 3.8 |
| "What are the songs that never follow it?" | 12-12 | Exploring | A song | Song walker | 2 | 6.3 |
| "Length evolution of songs" | 12-12 | Insight | A song | The song's page, Song length | 3 | 7.6 |
| "what a particular song might travel with" | 12-12 | Exploring | A song | The song's page (counts only) | 3 | 5.6 |
| "affinity and anti-affinity" | 12-12 | Insight | All songs | Affinity | 1 | Not measured |
| "things that come in and go out"; "How many songs debuted per year or decade ... played for the last time ... in circulation" | 12-12, 12-20 | Insight | All songs, all years | Turnover | 1 | 3.7 |
| "how that species evolves over time" (songs as species) | 12-12 | Insight | All songs | Repertoire, Turnover | 1 | 2.0 |
| "what are the unique shows, the ones that break the patterns" | 12-12 | Insight, listening | All shows | Oddities | 1 | 1.8 |
| "Rare and unique song are also interesting" | 12-18 or 19 | Exploring | All songs | Repertoire, rarest | 2 | Not measured |
| "Does something only happen in one city? North, south? Just particular states?" | 12-12 | Insight | A song, or a place | From the state only; no city pages | 2 | 10.4 |
| "Time of year" | 12-12 | Insight | A song, or a season | From the month or season only | 2 | 7.2 |
| "a view about venues" | 12-19 | Exploring | A venue | Nowhere: enrichment is a later phase | | |
| "All of our resources (songs, venues, people, what else??) / Should have a landing page , a page for it showing it in context with stats relationships charts etc" | 12-20 | Exploring | Any thing | Songs, shows, people, states, months, seasons have one; years, weekdays and venues do not | | |
| "where do I have blind spots? What have I not heard before?" | 12-12 | Listening | Himself | Nowhere: Last.fm is a later phase | | |
| "find me things to listen to, where it could be looking for oddities or similar sequences or just what have I been missing" | 12-18 | Listening | A show, or himself | Oddities in part; no page lists shows like this one | | |

**What the list shows** (*seen*): five of the sixteen start from one song, and two more could. None names a kind of chart as the thing to go to. Five are about all songs or all shows at once, so comparisons have to stay easy to reach.

**What it cannot show**: these are asks for things to be built, not a record of visits. What he opens the site for on a given evening is not known. W-0111 proposed a one-line diary; no one has kept one.

**Two ordinary lookups I added** (*guess*): one show, 1977-05-08, takes 3 taps and 6.9 screens; one year, 1972, takes 3 taps and 1.1 screens.

**Other people.** Evidence is thin. DeadBase, the printed guide fans used, had these parts in this order: Set Lists, Songs Played, Discography, a yearly table of songs, Statistics, Played/Not Played, Every Time Played, Places Played, a survey of tapes, timings and reviews (from an announcement of the tenth edition kept online). It is by thing, with one part for statistics. GratefulStats offers songs in sequence, shows on a weekday, shows by opener or closer, and shows on this day, which are lookups that we have in part.

---

## How other sites divide the same content

Opened on 2026-12-29 in Chromium emulating an iPhone 13, one to six pages each. Organisation and design are judged separately: the owner rated phish.net "not great design" with something to learn "about data structuring and the using links to all the resources" (2026-12-20). Judgements are mine.

### Sites this repo had already studied

| Site | What is on which page | Top level on a phone | Organisation | Design |
|---|---|---|---|---|
| Our World in Data | One page per topic (introduction, key insights, writing, all charts); one page per chart, with related charts. A country is a filtered search, not a page | A menu button: topics, data, latest, resources | Good: topic and chart are the units, each links to the other | Good |
| Basketball-Reference | One page per player, team, season, game. Each opens with a summary. Leaders is a separate section | A menu button: Players, Teams, Seasons, Leaders, Scores, and more | Good: plain nouns, every row links to another page | Crowded; small type |
| Baseball Savant | A player page of about 14 panels; a leaderboard for most measures; game pages | A menu button with around 35 entries | Good pages, crowded menu | Good charts, very long pages |
| BBC Weather | One page per place, holding everything about it: days, hours, sunrise, warnings | A search box for a place | Good: one kind of thing, one page | Good |
| Phish.in | Years, then shows, then tracks; songs, venues, tags, map | A menu button of plain nouns | Good | Good |
| headyversion | One page per song (its best versions), one per show | Search and lists on the home page | Good, small | Plain, dated |
| The Pudding | One page per story, no shared structure | A wall of stories with filters | Suits stories; nothing to look up | Good |
| USAFacts | One page per topic, article or answered question | A menu button of topics | Suits reading; one fact is spread over several articles | Good |
| phish.net (from W-0108, not visited: its robots.txt blocks our crawlers) | One page per song, show, venue, tour, person; 23 named charts on one index | Not read again | Good: everything links | Poor |

### Modern sports analytics

| Site | What is on which page | What to learn | Where it goes wrong |
|---|---|---|---|
| Baseball Savant | See above | A measure appears on the player's page and as a leaderboard, linked both ways: 199 leaderboard links on one player's page | A home page with 74 leaderboard links; the player page is 12,218 pixels long |
| FanGraphs | Player pages, a leaderboard builder, many tools | Nearly every number on a player page leads to the matching leaderboard (over 500 links) | Dozens of links to projections and leaderboards come first in the menu |
| HockeyViz | A team page and a player page that hold every chart about that team or player; games; a few tools | Charts belong to the thing they describe. Home keeps a "Defunct Models" list, so old work is not lost and not in the way | The team page has more than 40 headings and is 25 phone screens long, with no way to jump |
| FotMob | One page per league, team, match, player, each split into tabs: Overview, Table, Fixtures, Player stats | Tabs keep one thing at one address and still short on a phone. It put a check for robots in front of later pages, so only a league page and part of a team page were read | Not enough read to say |
| databallr, PBP Stats | One page per tool | Good for people who already know the tool | The home page is a directory of tools, as ours is; a player is something to pick inside each tool |
| MoneyPuck | Player, line, goalie and team tables; a page per game | Plain names: Goalies, Lines, Teams | Laid out 980 pixels wide on a phone |
| Tennis Abstract | Player search first, then reports | Home opens with a search box for a player | Player pages refused the visit |

A show, a song and a year do line up with a game, a player and a season, with one difference that matters: a player has a team and plays now, so sports sites lead with today. This catalogue ends in 1995, so there is no "today" to lead with, apart from "on this date".

Not read: Understat (drew nothing), Opta Analyst, Natural Stat Trick, Pro Football Reference (all refused the visit). Natural Stat Trick's robots.txt turned out to bar our user agent; it was requested once before that was checked, and gave nothing.

### Less obvious ones

| Site | Why it was looked at | What it shows |
|---|---|---|
| lichess openings | Moves follow moves as songs follow songs | An opening's page lists its popular continuations with their share of games; each is a link to that position's own page. Walking is following links |
| The Session (Irish tunes) | Tunes are played in sets, as songs are | A tune's page says what it is played with and recorded with. Plain menu: tunes, recordings, sessions, events. One page is 70 phone screens long |
| The Dead Atlas | A Dead catalogue with pages per show, song, year, member, venue, city and state | Its charts sit on one page where "Each visual is a door: tap any year, venue, song, or era to drop into its full history." It charts one listener's coverage of each year, close to what the owner asked for in "blind spots". Its menu reads Today, Atlas, Lab, Trail, Mixes, and four of those five do not say what they hold |
| JerryBase | The most complete source for this data | Events, songs, musicians, venues, releases. A year's page lists its shows with the years either side at the top. Plain names, dated design, well organised |
| setlist.fm | The common habit for looking up a setlist | Setlists on one page, statistics on another. The statistics page is 37,561 pixels long |

### What repeats across them

- *Seen*: plain nouns for things at the top level (players, teams, seasons; songs, events, venues; tunes, recordings).
- *Seen*: the sites with the most measures are also those with the most crowded menus. None solved that by better names; the calmer ones moved measures into the page for the thing.
- *Seen*: most of the larger ones put the menu behind one button on a phone. Whether that helps is not settled by any evidence found here (W-0179 notes).
- *Published view, not a measurement*: Prater (2015, A List Apart) argues for designing the objects first and letting readers "get to content through content". A 2009 post on the Derivadow blog about the BBC's separate sites said that they were "internally coherent but which fail to link up", and that "the links are more important than the nodes because that's where the context lives". Both describe our older pages well.

---

## Four ways to organise this site

![Four ways to organise the site](W-0179-four-ways.png)

In all four, old addresses keep working and nothing is lost: content moves. The names are placeholders in plain words for the owner to correct.

### 1. Keep today's pages and group the menu

- **Which content where**: as today. The menu gets groups, for example Songs, Shows, People, Places, Dates, and Analyses with its 18 pages under it in four or five headings.
- **Easy**: least work; every page and address stays; phase 4 goes ahead as planned.
- **Hard**: the doubles stay: two pages for a show, nine pages with something about Dark Star. The song page still sends the reader away for the rest.

### 2. By thing, with its comparisons underneath (my pick)

Top level: **Songs, Shows, Years, People, Places, Search.** On an iPhone 13 these six fit on one row with today's text size (303 pixels of text in 358 available). At 320 pixels they need two rows.

| Under | A page for each one holds | Comparisons listed under it, each its own page | Comes from today's |
|---|---|---|---|
| Songs | A song: as now, plus the span of years, beyond chance, never led into, place by year, spread of lengths, songs played back to back with it | Songs by year. Openers, closers and encores. Songs played together | Repertoire, Song walker, Slots, Song length, Set two, Suites, Affinity, parts of Across the years and Turnover |
| Shows | A show: as now, plus segues and returns drawn, how unusual it was, shows like it | Unusual shows. Similar shows. Runs. Shows by month, season and weekday | One show, Oddities, Show map, Runs, Weekdays, Months, Seasons |
| Years | A year: Year in review, plus its openers and its most typical show | On the Years page itself: every week, songs per show, new and dropped songs, eras, share released | Year in review, parts of Across the years, Turnover, Show map, Slots, Song walker |
| People | A person: as now, plus songs by keyboard chair, with and without | On the People page itself: stints and lineup changes | Lineup |
| Places | A state: as now. Venues when they come | None yet | States |
| Search | | | Setlist search |

The home page lists the comparisons by name under each thing, so they can still be browsed. What the numbers mean stays a page, linked from the numbers.

- **Easy**: start from anything and find all of it in one place; follow a song to the next song; one address per thing; the menu fits on the phone. By this table the shared pages a reader chooses among fall from 25 to 15 (home, six at the top level, seven comparisons, what the numbers mean), not counting pages for single things. It carries on what phase 3 and ADR-0036 started: "A thing with an address gets a page."
- **Hard**: the most work. Song pages get longer: Bertha's is 8.7 phone screens now, and HockeyViz's 25 show where that ends, so the order of sections, and perhaps tabs, has to be settled first. Some content has no obvious home: "new and dropped songs" is about songs and about years, and eras are about shows and about years.
- **What would show it is wrong**: the owner mostly opens the site to browse charts for their own sake, and looks things up rarely.

### 3. By thing, with all comparisons on one shelf

- **Which content where**: the same pages per thing as way 2. The seven comparisons, and those on the Years and People pages, sit together under a seventh entry, Statistics.
- **Easy**: it is what Basketball-Reference, Savant and DeadBase do, so it is the most familiar. Browsing charts has one place. Content that is about two things needs no decision.
- **Hard**: the shelf is where today's trouble is: seven pages that nothing but the menus and the glossary leads to. It keeps working only if every page for a thing links to the comparisons it appears in. Seven entries do not fit on one row (375 pixels of text in 358).

### 4. By question

- **Which content where**: four chapters. How did the songs change (Repertoire, Turnover, Across the years, Song length, Lineup)? How was a show put together (Slots, Set two, Song walker, Suites, Affinity)? Which shows stand out (Oddities, Show map, Runs)? Who, where and when (people, states, months, seasons, weekdays)? Songs, shows and search stay as an index.
- **Easy**: reading through to learn something, as on Our World in Data's topic pages. It fits "gain insights and learn novel things" (the owner, 2026-12-18).
- **Hard**: finding one thing. The questions are ours, and the next analysis may fit none of them. Chapters want text to join the charts, and the owner has said he prefers data to a narrative (2026-12-21).

### Why way 2

- It fits how he asked: most of what he asked starts from a thing, mostly a song.
- It removes the cause of the doubles where way 1 tidies around it.
- 20 of the 54 sections on the older pages move to a page for one thing in ways 2 and 3 alike. The two differ only in where the comparisons live. Way 2 puts them next to what they compare, because a separate shelf is what we have and seven pages on it are cut off. Way 3 is the more usual choice, and if the owner likes to browse charts it is the better one. Moving between the two later is a menu change, not a rebuild.

**What it would mean for phase 4** (the 18 older pages rebuilt complete): Year in review, One show and Weekdays are already due to become pages for each year, show and weekday there. Under ways 2 or 3, Song walker, Song length and One show would not be rebuilt as pages: their content would be built into the pages for songs, shows and years. Under way 1 or 4 phase 4 stands as written.

## Questions only the owner can answer

1. **Which of the four?** This is the one that decides what comes next.
2. When you open the site, is it more often to look something up or to look around? It is the thing most likely to change the pick, and way 2 or 3 turns on it.
3. Which names? The list in W-0178 is a start, and can follow the choice.

## Limits

- Other sites were seen once, on an emulated phone, by one reader. A page behind a login or a robot check was not read.
- No one but the owner has asked anything of this site, so "people" here means him and what other sites offer.
- The four ways have not been tried. Taps and screens under them are not estimated, because nothing has been built to measure.
- The ways share the same content, so none of them is judged on what it would add.

## Sources

- This site, built from d85d1d3; `docs/page-register.md`; ADR-0034 to ADR-0036; W-0106, W-0108, W-0109, W-0111 in this folder.
- Prater, S. V. (2015). Object-Oriented UX. A List Apart. https://alistapart.com/article/object-oriented-ux/
- Derivadow blog (2009-01-30; the page does not name its author). Building coherence at bbc.co.uk. https://derivadow.com/2009/01/30/building-coherence-at-bbccouk/
- DeadBase X announcement, archived. https://discmaster.textfiles.com/view/11774/gdead.berkeley.edu.tar/gdead.berkeley.edu/pub/gdead/miscellaneous/DeadBase_X
- Sites opened 2026-12-29: ourworldindata.org, basketball-reference.com, baseballsavant.mlb.com, bbc.com/weather, phish.in, headyversion.com, pudding.cool, usafacts.org, fangraphs.com, hockeyviz.com, fotmob.com, databallr.com, pbpstats.com, moneypuck.com, tennisabstract.com, lichess.org/opening, thesession.org, dead-atlas.vercel.app, jerrybase.com, setlist.fm, gratefulstats.com.
