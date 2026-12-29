# What the site holds now, page by page (W-0178)

Spike, 2026-12-29. Question: what is on which page today, how does a reader reach it, where does the site repeat itself, and which names are not plain? Nothing on the site is changed by this spike. The owner's words that opened it (2026-12-29): "the menuing is look like it's got no thought put behind it", "we've named some things with cutesy words", "I bet you there's a lot of duplication and reorganization that could probably be done", then "Not just mending but also what's on what page" (we read "mending" as "menuing").

**How it was done.** The site was built from `main` at d85d1d3 and served locally. Every page in the menu and on the home page, and one member of each kind (Bertha, 1977-05-08, Keith Godchaux, New York, May, spring), was opened in Chromium emulating an iPhone 13 (390 by 664 visible). Headings, controls, page heights and link targets were read from the page after its scripts ran. Links from generated pages were counted in the built files. "Evidence" and "Guess" in the tables mark which readings rest on something seen and which are mine.

---

## What matters most

1. **There are two sites here, one on top of the other.** The first was built one analysis at a time: Oddities, Slots, Turnover. The second, added from 21 December, is built one thing at a time: a page per song, show, person, state, month and season. The second was added beside the first, and nothing was taken away.
2. **20 of the 54 sections on the 18 older pages are about one song, show, year, person or weekday.** They ask the reader to pick one from a box, on a page about a kind of chart. Ten of the 20 are about a song, a show or a person, which already have pages of their own, and eight of those ten repeat at least part of what that page says.
3. **A show has two pages with the same heading.** `show.html#1977-05-08-1` and `shows/1977-05-08.html` both open with "1977-05-08 · Barton Hall, Cornell University". Which one a date leads to depends on where it was tapped: eleven of the older pages lead to the first (search results included), the generated pages to the second.
4. **The page about a thing does not hold what the site knows about it.** A show's page does not say how unusual the show was (Oddities) or which shows were like it (Show map). A song's page does not say what the song never led into, what it keeps company with beyond chance, or in which states or months it was played more. A year has no page of its own: it is a setting on Year in review, which links to two (Oddities, Song walker) of at least seven other pages that say something about that year (also Across the years, Turnover, Repertoire, Slots, Shows).
5. **Seven pages are cut off.** No page about a song, show, year, person or place links to Across the years, Runs, Set two, Turnover, Suites, Affinity or Show map. They are reached only from the menu, the home page and the glossary.
6. **The menu shows 3 of its 22 links on a phone.** It is one row, 2,037 pixels wide on a 390 pixel screen, so everything after Shows has to be found by swiping sideways. The home page is a second menu of 24 pages in another order, 6.5 screens long, with Songs 18th.

So the owner's guess about duplication holds, and it has one cause: two ways of dividing the same content. Tidying the menu alone would leave both in place.

---

## Every section, and what it is about

One row per section, with small ones of the same subject joined. "About" says what one row, mark or setting of the section describes. "Reads as belonging" is a finding for the map, not a decision. The count depends on where one section ends and the next begins, which is my reading; a different split would move the numbers a little and not the pattern.

| Page | Section | Question it answers | About | Also answered at | Reads as belonging | Basis |
|---|---|---|---|---|---|---|
| Home | Key figures | What does the catalogue hold? | reference | landing pages of songs, shows | here | Guess |
| Home | Explorations: a list of 24 pages | What can I open? | reference | the menu, in another order | here, shorter | Guess |
| Year in review | Key figures | How big was this year against the last? | one year | Turnover, each year (different songs) | a page for the year | Evidence |
| Year in review | The year's shows (calendar and list) | When did they play this year? | one year | Shows, list for the year; Across the years, week grid | a page for the year | Evidence |
| Year in review | Shows by month | Which months were busy this year? | one year | - | a page for the year | Evidence |
| Year in review | Top songs | What did they play most this year? | one year | Across the years, top 10 by rank | a page for the year | Evidence |
| Year in review | Most visited | Where did they play most this year? | one year | - | a page for the year | Evidence |
| Year in review | Debuts, Last played | What arrived and what left this year? | one year | Turnover, in and out | a page for the year | Evidence |
| Year in review | Two shows to hear | Which shows stand out this year? | one year | Oddities; Song walker, most typical show | a page for the year | Evidence |
| Across the years | Every week | When did they play, over 31 years? | all years | Year in review, calendar | all years together | Guess |
| Across the years | The biggest songs, year by year | How did the most played songs come and go? | all songs | Repertoire, chart | all songs together | Evidence |
| Across the years | Top 10 by rank | What were each year's top 10? | all songs | Year in review, top songs | all songs together | Guess |
| Across the years | Rise and fall | Which songs were played more or less between two years? | all songs | - | all songs together | Guess |
| Across the years | Songs per show | Did shows get longer? | all years | Year in review, key figures | all years together | Guess |
| Across the years | Officially released | How much of each year is released? | all years | - | all years together | Guess |
| One show | Songs in order, with segues and returns | How was this show put together? | one show | Shows, the show's page (setlist) | the show's page | Evidence |
| One show | Facts, average debut year | What was this show? | one show | Shows, the show's page | the show's page | Evidence |
| One show | On this date | What else happened on this date? | one show | Shows, the show's page | the show's page | Evidence |
| Runs | By decade | Did they avoid repeats at one venue, and when did that start? | all shows | - | all shows together | Guess |
| Runs | Every run | Which runs repeated least or most? | all shows | the show's page (The same run) | all shows together | Guess |
| Runs | Longest runs | What were the longest runs? | all shows | - | all shows together | Guess |
| Set two | Opened the set, Closed the set | What opened and closed second sets? | all songs | Slots, set opener and set closer | with Slots, all songs together | Evidence |
| Set two | Led into, Came out of Drums or Space | What sat either side of Drums and Space? | all songs | Song walker | with Slots, all songs together | Guess |
| Oddities | Timeline, Ranked list | Which shows broke the pattern? | all shows | Year in review, two shows to hear | all shows together; the score should be on each show's page too | Guess |
| Repertoire | Songs by year | Which songs were in rotation when? | all songs | Across the years, biggest songs; each song's page, by year | all songs together | Evidence |
| Repertoire | Top 25 in this order | Which songs were most played, rarest, longest away? | all songs | Songs landing, by shows and bustouts | the list of songs | Evidence |
| Turnover | Each year: three charts | How big was the repertoire, and how much did it change? | all years | Year in review, key figures | all years together | Guess |
| Turnover | In and out | How many songs arrived and left each year? | all years | Year in review, debuts and last played | all years together | Guess |
| Turnover | The river | Which songs filled each year? | all songs | Across the years; Repertoire | all songs together | Evidence |
| Turnover | How long a song stayed | How long did a new song last? | all songs | - | all songs together | Guess |
| Turnover | Gaps between plays | How long between plays of a song? | all songs | Songs, gap; song page, gaps | all songs together | Guess |
| Song walker | Comes before, Goes to | What came before and after this song? | one song | the song's page (same lists, no years, no chance) | the song's page | Evidence |
| Song walker | Never goes to | What did it never lead into? | one song | - | the song's page | Evidence |
| Song walker | From one song to another | How do you get from this song to that one? | song pairs | - | with songs played together | Guess |
| Song walker | The most typical show of each year | Which show was most like its year? | one year | - | a page for the year | Evidence |
| Suites and returns | Suites | Which songs ran back to back in many shows? | song pairs | Song walker | songs played together | Guess |
| Suites and returns | Returns | Which songs came back in the same show? | song pairs | the show's segues and returns | songs played together | Guess |
| Affinity | The grid of pairs | Which common songs share shows? | song pairs | - | songs played together | Guess |
| Affinity | Most together, Most apart | Which songs keep company, which avoid each other? | song pairs | the song's page, shares shows with (no chance) | songs played together | Evidence |
| Slots | Commonest in each slot | What opened, closed and came back as encore? | all songs | Set two | all songs together | Evidence |
| Slots | Show openers in one year | What opened shows that year? | one year | - | a page for the year | Evidence |
| Slots | After the set break | What followed the last song of set one? | song pairs | - | with Slots, all songs together | Guess |
| Slots | One song, Where in the show | Where did this song sit, year by year? | one song | the song's page (no years) | the song's page | Evidence |
| Show map and eras | The map | Which shows were alike? | all shows | - | all shows together; the nearest shows should be on each show's page too | Guess |
| Show map and eras | Eras | When did the mix of songs shift? | all years | Lineup, changes | all years together | Guess |
| Lineup | Stints | Who was in the band when? | all people | People landing; each person's page | the list of people | Evidence |
| Lineup | Changes | When did the lineup change? | all people | each person's page, stints | the list of people | Evidence |
| Lineup | Keyboard chair | Which songs arrived and left with each keyboard player? | one person | the person's page, songs first and last played | the person's page | Evidence |
| Lineup | Bruce Hornsby: with and without | Did his shows differ? | one person | - | the person's page | Evidence |
| Song length | Length by year | Did this song stretch or shrink? | one song | the song's page (table, no spread) | the song's page | Evidence |
| Song length | Longest and shortest | Which performances were longest? | one song | the song's page, every performance | the song's page | Evidence |
| Song length | How much is timed | How complete are the times? | reference | - | with what the numbers mean | Guess |
| Setlist search | Filters and results | Which performances match this? | search | the song's page, every performance | its own page | Evidence |
| Weekdays | Shows per weekday | Which days did they play? | all shows | - | with months and seasons | Evidence |
| Weekdays | One weekday: songs, every show | What was different about Saturdays? | one group | months, seasons, states (same questions) | a page for the weekday | Evidence |
| Measures | Every measure | What does this number mean? | reference | About this page, on each view | its own page | Evidence |
| Songs | The list, in three orders | Which songs are there, and where does each stand? | all songs | Repertoire, top 25 | here | Evidence |
| Songs | Bustouts | Which shows brought a song back? | all songs | Repertoire (bust-out marks) | here or all shows together | Guess |
| A song | Facts | Where does this song stand? | one song | Repertoire | here | Evidence |
| A song | Comes after, Goes to | What came before and after it? | one song | Song walker | here | Evidence |
| A song | Shares shows with | What travelled with it? | one song | Affinity | here | Evidence |
| A song | By year | When was it played? | one song | Repertoire; Across the years | here | Evidence |
| A song | Where in the show | Where did it sit? | one song | Slots | here | Evidence |
| A song | Length | Did it stretch or shrink? | one song | Song length | here | Evidence |
| A song | Every performance | When, where and next to what? | one song | Setlist search | here | Evidence |
| Shows | List by year | Which shows are there? | all shows | Year in review, every show | here | Evidence |
| A show | Facts | What was this show? | one show | One show | here | Evidence |
| A show | Setlist | What did they play? | one show | One show | here | Evidence |
| A show | Songs by debut year | How new was the material? | one show | - | here | Evidence |
| A show | Musicians | Who played? | one show | Lineup | here | Evidence |
| A show | The same run (when there is one) | What were the other nights? | one show | Runs | here | Evidence |
| A show | In context, On this date | What does it belong with? | one show | One show | here | Evidence |
| People | The list | Who played, for how long? | all people | Lineup, stints | here | Evidence |
| A person | Facts, By year, Instruments, Stints | When did they play, and what? | one person | Lineup | here | Evidence |
| A person | Played alongside | With whom? | one person | - | here | Evidence |
| A person | Songs first and last played | What arrived and left in their time? | one person | Lineup, keyboard chair | here | Evidence |
| A person | Every show | Which shows? | one person | - | here | Evidence |
| States, Months, Seasons | The three lists | Which had the most shows? | all shows | - | here, or together as ways to divide the shows | Guess |
| A state, month or season | Facts and shows by year | How much did they play here or then? | one group | - | here | Evidence |
| A state, month or season | Most played, More and Less than expected | What was different here or then? | one group | Weekdays (most played only) | here | Evidence |
| A state, month or season | The other divisions (a state's seasons, a month's seasons and states, a season's months and states) | How do its shows divide? | one group | - | here | Evidence |
| A state, month or season | Venues (states only) | Where did they play here? | one group | Year in review, most visited (by year) | here until venues have pages | Evidence |
| A state, month or season | Every show | Which shows? | one group | - | here | Evidence |

**Where a page mixes kinds.** Slots holds four kinds of section: all songs, one song, one year and pairs of songs. Song walker holds three: one song, pairs, and one year (its last section, the most typical show of each year, takes up about two thirds of the page and has nothing to do with the song picked). Across the years, Turnover, Show map, Lineup, Song length and Weekdays hold two each.

**One song can be looked up in eight places, and appears in more.** Its own page, and a box or menu on Repertoire, Song walker, Slots, Song length, Suites, Setlist search and Across the years (only songs that made a yearly top 10). The song's page links to four of the seven. Affinity has no box for a song, so a song that keeps company beyond chance is found there only by reading the lists.

**The same question, two answers a reader could trip on.** Set two and Slots both list what opened and closed second sets or sets, by decade in one and over all years in the other. The Songs list and Repertoire both order songs, with different orders on each.

---

## How a reader gets to each page

| Page | In the menu | Place on the home page | Pages that link to it from their content |
|---|---|---|---|
| Songs | 2nd | 18th | Song pages |
| Shows | 3rd | 19th | Show pages, One show, Measures |
| People, States, Months, Seasons | 4th to 7th | 20th to 23rd | Their own members; Measures (not People) |
| Year in review | 8th | 1st | Most pages, wherever a year is named |
| Across the years | 9th | 2nd | Measures only |
| One show | 10th | 3rd | 11 older pages, show pages, Measures |
| Runs | 11th | 6th | Measures only |
| Set two | 12th | 7th | Measures only |
| Oddities | 13th | 8th | Year in review, Measures |
| Repertoire | 14th | 9th | Song pages, Measures |
| Turnover | 15th | 10th | Measures only |
| Song walker | 16th | 11th | Song pages, Year in review, Measures |
| Suites | 17th | 12th | Measures only |
| Affinity | 18th | 13th | Measures only |
| Slots | 19th | 14th | Song pages, Measures |
| Show map | 20th | 15th | Measures only |
| Lineup | 21st | 16th | Person pages, Show map, Turnover, Measures |
| Song length | 22nd | 17th | Song pages, Measures |
| Setlist search | Not in it | 4th | Shows |
| Weekdays | Not in it | 5th | Shows, show pages, One show |
| Measures | Not in it | 24th | Every page that uses a measure |
| One song | Not in it | Through Songs | Songs, show, person, state, month and season pages, 13 older pages |
| One show | Not in it | Through Shows | Song, person, state, month and season pages, Shows, One show; the older pages send dates to One show instead |
| One person | Not in it | Through People (Bruce Hornsby directly) | Show and person pages, Lineup, Show map, Turnover |
| One state, month or season | Not in it | Through its list (the four seasons directly) | Show pages and each other; states also from Oddities, Song walker and One show |

"Dead Catalogue" is first in the menu and leads home. On a phone the first screen shows Dead Catalogue, Songs, Shows and part of People.

---

## Names that do not say what the thing is

The test used, which the owner has not confirmed: a stranger who knows the band can say what is on the page from its name alone, and a word Dead listeners use every day (segue, encore, bust-out, set two) counts as plain. The owner named the first three. The rest are my readings. The words offered are starting points for the map, not decisions.

| Name now | Where | Why it is not plain | Words that would say it |
|---|---|---|---|
| Song walker | Page | Names the act of tapping, not what is there | What came before and after a song |
| Oddities | Page | A mood; does not say odd what | Unusual shows |
| One show | Page | Every show page is one show | None needed if it joins the show's page |
| Slots | Page | Inside word for place in the show | Openers, closers and encores |
| Turnover | Page | A staffing or sales word | New and dropped songs |
| Repertoire | Page | Plain word, but does not tell it from Songs | Songs by year |
| Suites | Page | Classical music word; the page is "Suites and returns", the menu "Suites" | Songs played back to back |
| Affinity | Page | Statistics word | Songs played at the same shows |
| Show map | Page | Reads as a map of places; the page is "Show map and eras" | Similar shows |
| Lineup | Page | Plain, but overlaps People | Band members over time |
| Across the years | Page | Does not say what goes across them | All years |
| Year in review | Page | A borrowed format; the heading is only the year | The year itself, 1977 |
| Measures | Page | Its address is `glossary.html` | What the numbers mean |
| Explorations | Home heading | Says what the maker did | None needed in a short list |
| The river | Turnover | Names the chart's shape | Most played songs, year by year |
| Rise and fall | Across the years | Drama for a comparison of two years | Played more, played less |
| Keyboard chair | Lineup | A figure of speech | Songs by keyboard player |
| Two shows to hear | Year in review | Does not say why these two | The most unusual and the most typical show |
| Bits above expected | Oddities control | A unit from information theory | Raw score |
| Effective number of songs | Turnover | Needs the glossary to read | How evenly songs were shared out |
| Goes to, Comes after | Song pages | Song walker says "Comes before Bertha" for the same list | Played next, Played just before |
| Longest gap, longest absence | Songs, Repertoire, song pages | Two names for one measure | One of them, everywhere |

Plain already: Songs, Shows, People, Months, Seasons, States, Weekdays, Song length, Setlist search, Runs, Set two.

## What a rename or a merge does to addresses

- Each older page is a file, so its name is its address (`walker.html`). GitHub Pages has no setting for sending an old address to a new one: the old file has to stay, holding a link and a forward to the new page.
- Many of these pages keep what was picked after a `#` or a `?` (`years.html#1972`, `show.html#1977-05-08-1`, `walker.html?song=Dark+Star`). The part after `#` never reaches a server, so sending an old year or show address to that year's or show's own page needs a small script on the old page.
- Links are not scattered: view scripts make theirs through `docs/js/links.js` and the build makes the rest, so a new address is changed in few places. By number, links to Year in review are the most of any older page (about 25,000, mostly from show and song pages).
- The page's name also appears in the glossary's links, `docs/page-register.md`, the README and the backlog.

## Limits

- One build, one emulated phone; not checked on an iPhone.
- One member of each kind was read, so a section that appears only for some members could be missed. "The same run" on show pages is such a section and was found in the code.
- Whether two sections "answer the same question" is my judgement from their headings, settings and figures. The numbers were not compared.
