# Design of data exploration sites: examples to learn from and to avoid (W-0106)

Spike, 2026-12-20. Question: which published data exploration sites and apps work well or badly on a phone, what each does, and what this site can reuse or must avoid. No site page is changed by this spike.

**How the evidence was gathered.** Each site was opened once on 2026-12-20 in Chromium emulating an iPhone 13 (390 by 844 CSS pixels), its first screen captured, and these measured: page width against screen width, the viewport tag (whether pinch zoom is allowed), the smallest text size, elements with `touch-action: none`, elements with a hover-only `title` tooltip, and whether a selection changes the page address. Every example is a live page I opened. Guidance and write-ups (Apple, Nielsen Norman Group, Baymard, Datawrapper, ONS, The Pudding's process notes) are not counted as examples; they appear only as backing for a lesson, and are listed at the end. Each lesson carries its basis:

- **Measured**: a controlled study or instrumented usage data with numbers.
- **Standard**: a published standard or platform guideline.
- **Practitioner**: a published account by a team that built and watched such pages, without numbers.
- **Observed**: my measurement or reading of the site on 2026-12-20; one browser, one visit, not a user test.

---

## Executive summary

The sites that work on a phone do three things this site mostly does not yet: they state the answer before the controls, they keep the reader's selection in the page address, and they leave the browser's scrolling and zoom alone. Our pages open with a row of 15 links and a paragraph on method (Oddities, Repertoire), not with what the page found; Year in review B is the exception, opening with four headline numbers and their change on the year before, which is the pattern Basketball-Reference, Baseball Savant and BBC Weather use. The poor examples fail on the owner's third principle in measurable ways: Every Noise at Once is 1,620 pixels wide on a 390-pixel screen and asks the browser to block pinch zoom, and Gapminder asks the same and sets `touch-action: none` on 25 elements (the W-0100 review found that this setting stops pinch on our own charts). The strongest evidence behind the three principles is usage data from news teams (10 to 15 per cent of readers interact with a graphic) and e-commerce testing (users abandon when back loses their place); none of it is a controlled study on a phone, so under the `interface-design` skill's admission test each would enter as a principle with a check.

---

## Key findings

1. **Lead with the finding, in text, on the first screen.** Confidence: Medium. Readers interact with about 10 to 15 per cent of the New York Times' graphics, a figure from talks by Archie Tse and Gregor Aisch relayed by Dominikus Baur (Practitioner, usage figure reported third hand: Miller 2017). Tse's advice: "If you make a tooltip or rollover, assume no one will ever see it" (quoted in Datawrapper 2020). ONS reports that interactive features "often are not interacted with" and uses interactivity only when the key information cannot be shown statically (Practitioner: Broad 2021; ONS service manual). Apple's guidance puts a descriptive headline or summary above a chart, such as Weather's "Chance of light rain in the next hour" (Standard, platform guideline: Apple HIG). Nielsen Norman Group recommends the inverted pyramid, key point first, because web readers skim and stop early (Practitioner: Schade 2018). No source here measured this on phones with chart pages.
2. **Keep the reader's place: the address holds the selection, back returns to the same spot, and the selected item is marked.** Confidence: Medium. Baymard's usability testing observed users abandoning sites when back returned them to the top of a list, worse on mobile; 13 per cent of benchmarked sites did this (Measured share of sites; observed behaviour: Crowley 2020). Nielsen Norman Group recommends restoring scroll position within a session (Practitioner: Chan 2025). Our World in Data writes the chosen view into the address (`?tab=table`, `?tab=map`) (Observed).
3. **Never take over scrolling or zoom.** Confidence: Medium. In Nielsen Norman Group's usability testing most participants were disoriented by scroll hijacking, and it was worse on mobile; the author advises avoiding it on mobile unless the benefit clearly outweighs the cost (Practitioner, qualitative test, participant count not given: Paul 2023). The Pudding advises against swipe and tap stepping because it overrides default scrolling, and removes hover because it fires while scrolling (Practitioner: Samora 2017). Every Noise at Once and Gapminder both disable pinch zoom (Observed).
4. **Story first, then tool, is a named and studied structure.** Lead. Confidence: High that the structure exists and was the most common one among the interactive examples studied; Low that it helps on this site, which no source tested. Segel and Heer analysed 58 narrative visualizations and name the "martini glass": a single-path author-driven stem, then a reader-driven stage; they report it as "the most common across the interactive visualizations we examined", without a count (Segel & Heer 2010). Our pages are all reader-driven tools with a method paragraph on top.
5. **Domain and stats sites lead with the answer and end each row with somewhere to go.** Lead. Confidence: Medium (Observed). Basketball-Reference and Baseball Savant open a player page with a summary block before the tables; USAFacts heads each chart with its finding. headyversion's song page is a ranked list of the best versions, each with date, venue, votes, a one-line reason and a "Listen" link. phish.net's song page holds deep history but opens with a donation appeal and a long menu before the song.

---

## Strong examples

| # | Site | What it does well | Weak spots | What we can reuse | Principle | Basis |
|---|---|---|---|---|---|---|
| 1 | [Our World in Data, Life expectancy chart](https://ourworldindata.org/grapher/life-expectancy) | Title and one-sentence definition above the chart. Chart, table and map are tabs on the same data, so every value is reachable without hover. The tab is written into the address (`?tab=table`), so a reload or a shared link shows the same view. Redesign notes: Boukarim, Swinehart & Mersmann 2023. | First screen gives a definition, not a finding. Text down to 10.5 px. A cookie banner covers about a third of the first screen. Uses replaceState: back leaves the page in one press. | A table view of each chart's values for tap-free reading; selection in the address (W-0102 is open on this). | Place | Observed; Practitioner |
| 2 | [headyversion, Easy Wind](https://headyversion.com/song/84/grateful-dead/easy-wind) | The page is its answer: the best versions of one song, ranked by votes, each with date, venue, a one-line reason and a Listen link. Fits 390 px with no sideways scroll; native page throughout. | Text down to 10.5 px. Listen links go to archive.org, which the owner does not use for listening. | Rows that end in a place to go (show page now; somewhere playable when listening is in scope, which the phase 2 policy defers). A ranked answer as the first thing on a page. | Lead | Observed |
| 3 | [Basketball-Reference, LeBron James](https://www.basketball-reference.com/players/j/jamesle01.html) | A resource page that leads with its answer: under the name, one summary block of games, points, rebounds and assists for this season and the career, then the full tables. Pinch zoom allowed (`maximum-scale=2.0`, which passes the W3C zoom rule). | A hiring banner above the name; an advert in the first screen; the tables use small type (5,314 text elements under 12 px); the page is 394 px wide on a 390 px screen. | A summary block at the top of each song, show and venue page (W-0099 resource pages): plays, first and last date, and the rate, before any table. | Lead | Observed |
| 4 | [Baseball Savant, Shohei Ohtani](https://baseballsavant.mlb.com/savant-player/shohei-ohtani-660271) | Leads with a four-number summary by season, then "Percentile Rankings": one bar per measure, placed on a scale from poor to great against the whole league, so the reader sees what is unusual about this player without knowing the raw scales. The chosen stats view is in the address (`?stats=statcast-r-hitting-mlb`). | Asks the browser to block pinch zoom (`user-scalable=no`, `maximum-scale=1.0`; iOS Safari ignores this, other browsers may not; Jackson 2017). 2,923 text elements under 12 px, down to 7.8 px. 378 hover tooltips. | Percentile bars against all songs or all shows, to say what is unusual about a song or show at a glance (Oddities measures this already as a score). | Lead | Observed; browser maker (Jackson 2017) |
| 5 | [BBC Weather, London](https://www.bbc.com/weather/2643743) | A data page that answers first: today's high and low beside the next days as a row of tabs, then a one-line summary ("Light rain and a gentle breeze"), then the hourly strip. The hourly strip scrolls sideways inside its own frame while the page scrolls normally. Pinch zoom allowed (`user-scalable=1`). | A blank advert slot of about 80 px above the forecast. Text down to 10 px; 154 hover tooltips. | A one-line summary in words under the headline numbers; wide time series in their own sideways frame, never a page wider than the screen. | Lead, Native | Observed |
| 6 | [The Pudding, Dear Santa](https://pudding.cool/2026/12/santa/) | A data story on 52,109 letters that keeps plain page scroll (a 600 px scroll moved the page 600 px; no scroll snap). Each step is a sentence that states one finding with its number ("The median age was 5", "132 ways to misspell Christmas"). A Pause button on the animation. | The first screen is title art; the sentence that says what was studied is one screen down. 56 text elements under 12 px. | One finding per sentence, each with its number; a pause control on anything that moves. | Lead, Native | Observed |
| 7 | [USAFacts, US-Canada trade history in six charts](https://usafacts.org/articles/us-canada-trade-history-in-six-charts/) | Each chart's heading is its finding ("Canada has historically been the US' top or second trading partner"), with the measure named under it. Six static charts stacked down the page; nothing needs a tap to read. | A cookie banner and a large illustration take the first screen. | Chart headings that state what the chart shows, with the method in a smaller line under it. | Lead | Observed |
| 8 | [Phish.in](https://phish.in/) | A live-music archive browsed by era and year: each year is a large tile with its venue and show counts, with list and grid views and a sort control. Each year has its own address (`/2024`), and back returns to the year list. 16 px minimum text, no sideways scroll. | Tiles carry decorative images that take most of the screen, so only four years fit at once. | Year and show pages with their own addresses, so back and sharing work (W-0102); a year list with counts as the way into the shows. | Place | Observed |

## Poor examples

| # | Site | What goes wrong | What to avoid here | Principle | Basis |
|---|---|---|---|---|---|
| 1 | [Every Noise at Once](https://everynoise.com/) | On a 390 px screen the page is 1,620 px wide, so the reader pans sideways across a map of genre names. The viewport tag sets `user-scalable=no`, which blocks pinch zoom where the browser obeys it (iOS Safari does not). 6,291 elements carry a `title` tooltip, which a touch screen never shows. The first screen is a notice and a wall of genre names with no statement of what the map means. | A page wider than the screen; disabling pinch zoom; meaning held in tooltips. | Native, Lead | Observed |
| 2 | [Gapminder Tools](https://www.gapminder.org/tools/) | Strength: the chart state is in the address (`#$chart-type=bubbles`) and a play button animates the years. Fault: `user-scalable=no` and `maximum-scale=1.0` ask the browser to block pinch zoom, 25 elements set `touch-action: none`, axis text goes down to 10 px, and 200 elements carry hover tooltips. | Taking over touch gestures across a chart; turning off zoom to protect a custom gesture. | Native | Observed |
| 3 | [Tableau Public, viz of the day 2026-12-20](https://public.tableau.com/app/profile/ethan.feiza/viz/TheBattleatBigs2026MakeoverMonday/Dashboard1) | The dashboard is drawn 1,000 px wide inside a 390 px screen, so most of it is off to the right and the reader pans inside the frame to find the title and the charts. A competition banner sits above it. | A fixed-width chart designed for a desktop screen. | Native, Lead | Observed |
| 4 | [phish.net, You Enjoy Myself](https://phish.net/song/you-enjoy-myself) | The richest domain page here (performances, gaps, jam charts), but the first screen is a donation appeal and the song title starts near its foot; the page is 15,441 px tall with 256 hover tooltips. | Putting anything above the page's answer; very long pages with no way back to a place in them. | Lead, Place | Observed |
| 5 | [setlist.fm, tour statistics](https://www.setlist.fm/stats/radiohead-bd6bd12.html) | The song table is introduced by a plain sentence ("This table lists how often a song was performed"), which is good. But the first screen is the site menu, an advert and a list of links; the table starts below it, and 689 elements carry hover tooltips. | Adverts or link lists above the answer; values held in tooltips. | Lead | Observed |
| 6 | [The Pudding, The Real Kevin Bacon](https://pudding.cool/2026/10/kevin-bacon/) | The story is one screen tall and moves on by "Tap to continue"; a 600 px scroll did not move the page. The reader cannot scroll back to an earlier step or skim ahead. The Pudding's own 2017 advice was against tap steppers because they override the browser (Samora 2017). | Replacing scroll with taps. | Native, Place | Observed; Practitioner |
| 7 | Our own Oddities and Repertoire pages (live, 2026-12-20) | First screen: a row of 15 page links cut off at the right edge, then a paragraph on how the score works, then controls, then the table or chart. No sentence says what the page found. Oddities is 14,759 px tall. | Method before finding. | Lead | Observed |
| 8 | [kworb, Spotify charts](https://kworb.net/spotify/) | No viewport tag, so the phone lays the page out 980 px wide and shrinks it: the table text is a few pixels tall until the reader zooms. | Any page without a viewport tag. | Native | Observed |
| 9 | [Wikimedia Pageviews, Grateful Dead](https://pageviews.wmcloud.org/?pages=Grateful_Dead&project=en.wikipedia.org&range=latest-90) | Strength: every setting is in the address, so the link reproduces the chart. Fault: the first screen is the options form (dates, project, platform, agent); the chart starts at 843 px, just below it. | Putting the controls above the answer. | Lead | Observed |

## The owner's starting references

The owner sent two of his own pages as a starting point (2026-12-20, "Just the start don't over index on them"). They are kept out of the counts above and no listening data is copied here.

- **Tidal Rewind 2026** (personal link, not reproduced). Observed: a sentence that sums up the year, then one headline number, then sections of one idea each, with the change on the last year; every section has its own Share button; plain page scroll (a 600 px scroll moved the page 600 px, no scroll snap) with a sticky stage holding the graphic while text passes. Weak spots: the first screen is an album-art collage with no information, so the summary sentence is one screen down; numbers start at 0 and count up only when scrolled into view, so a fast scroll or a screenshot shows zeros; text down to 9 px. Reuse: one sentence on what the page found, then headline numbers with the change on the year before (Year in review B already does the numbers). Lead.
- **Last.fm yearly listening report.** Not read: the page blocks automated browsers. By Last.fm's own description (Last.fm Pro page): week, month and year reports with arrows to step to past periods, a progress meter against the previous period, and a daily heat-map grid on the yearly report. Reuse: step-through arrows and a comparison with the previous period on each headline number. Lead, Place. Basis: vendor description only.

---

## Styles and methods named in the sources

- **Explanatory and exploratory.** Explanatory charts make one point for the reader; exploratory ones let the reader choose what to look at (Datawrapper 2020). This site is exploratory by its phase outcome, which is why its pages open with method.
- **Author-driven and reader-driven, and the martini glass.** Segel and Heer (2010) place narrative visualizations between the two; the martini glass opens with a short author-driven stem that states the point, then widens into free exploration. That is a way to keep the exploration and still lead with a finding.
- **Overview first, zoom and filter, then details on demand.** Shneiderman's (1996) mantra, a researcher's guideline drawn from his group's systems, not a measured result. Our index and Year in review B follow it; most view pages start at full detail.
- **Scrollytelling and stacked charts.** A sticky graphic that changes as text scrolls past (Tidal Rewind, The Pudding), against a plain stack of static charts; The Pudding suggests stacking when steps stand alone or animation would cost performance.
- **Stories.** Full-screen cards advanced by tap (Spotify Wrapped since 2020, per Engadget). Not tested here; it replaces page scroll with tap, so on the open web it raises the same native-behaviour question as scroll hijacking.
- **Tool with views.** Chart, map and table tabs on one dataset with the state in the address (Our World in Data, Gapminder).

---

## Candidate principles for the Skills `interface-design` skill (not applied)

These are offered to Skills backlog W-0050, which holds the owner's open question on whether canon-backed principles may sit beside the evidence rules. Each has a check two reviewers could score the same.

| Principle | Check | Basis |
|---|---|---|
| Lead: the first screen states what the page found | At the narrowest width, the first screen (844 px tall at 390 wide) holds at least one sentence or headline number about the data itself, above any control and any method text. | Practitioner (NYT usage figure via Miller 2017, Tse quote via Datawrapper 2020; ONS; Schade 2018); Standard (Apple HIG) |
| Place: the selection survives reload, share and back | Select something, reload: the same selection shows. Open a detail and press back: the list returns to the same item. The selected item is marked in every chart on the page. | Practitioner (Crowley 2020; Chan 2025); Observed (Our World in Data) |
| Native: never disable zoom or take over a vertical swipe | The viewport tag has no `user-scalable=no` and no `maximum-scale` under 2. No element wider than a third of the screen has `touch-action: none`. A vertical swipe that starts on any chart scrolls the page. | Practitioner (Paul 2023; Samora 2017); Observed (Every Noise at Once, Gapminder). Standard for the zoom part: the W3C ACT rule "Meta viewport allows for zoom" (b4f0c3) fails `user-scalable=no` and `maximum-scale` under 2 as a 1.4.4 Resize text failure. |
| Consistency: one chart style for one kind of data | Charts that show the same measure use the same type, colours and marks on every page, small or large. | Standard (Apple HIG) |

## Candidate backlog items (not added)

Each needs the owner's go before it is added.

1. Each view page opens with one sentence on what it found and its headline numbers with the change on the year before, with the method moved under it. Lead. Overlaps W-0050 on the skill side; no site item covers it yet.
2. Every chart has a table or list view of its values, reached by tap. Lead and Native. Partly covered: interface-design Rule 4 already bans hover-only values.
3. The 15-link top row, which is cut off at 390 px, becomes a single menu or a short list. Place. Observed only; no item covers it.
4. Not new: selection in the address (W-0102) and native scroll and zoom (W-0100) are already open and waiting on the owner's choices; this spike adds examples to both.

---

## Assumptions

- One visit in an emulated iPhone 13 shows what an iPhone in Safari shows. Safari can differ: Safari on iOS 10 and later ignores `user-scalable` and the scale limits and allows pinch zoom on every page (Jackson 2017), so the viewport fault on Every Noise at Once, Gapminder and Baseball Savant does not stop zoom on the owner's iPhone. `touch-action: none` is a different matter: it stops pinch on the element it is set on (as the W-0100 review found on our own charts). I have not checked either on a device.
- The `title` count stands for hover-only content. Some titles duplicate visible text, so the count is an upper bound.
- The owner's personal pages stand for their products' design, not for what any other user sees.

## Risks, gaps and uncertainties

- No source here is a controlled study on phones of any of the three principles. The NYT figure (10 to 15 per cent interact) reaches this spike third hand: Tse and Aisch's talks, relayed by Baur, reported by Fast Company; the original slides were not found.
- The Last.fm report was not read. Relisten (relisten.net) blocked the visit, so the obvious live-music listening app is missing from the examples.
- Examples were chosen by me from sources I knew and search; there is no claim of coverage.

## Open questions

- Does a lead sentence on each page help the owner, who reads these pages to explore rather than to be told? A side-by-side version, like years-b and slots-b, would answer it by his own comparison.
- Should canon-backed principles sit in the `interface-design` skill beside the measured rules? This is W-0050's open question for the owner; the spike does not answer it.

---

## Sources

- Apple. Charting data. Human Interface Guidelines, page added 2022-09-23. https://developer.apple.com/design/human-interface-guidelines/charting-data
- Boukarim, M., Swinehart, C., & Mersmann, S. (2023-10-18). Redesigning our interactive data visualizations. Our World in Data. https://ourworldindata.org/redesigning-our-interactive-data-visualizations
- Broad, P. (2021-08-19). Why less interactivity can be more. ONS Digital blog. https://digitalblog.ons.gov.uk/2021/08/19/why-less-interactivity-can-be-more
- Chan, M. (2025-07-11). Saving scroll position. Nielsen Norman Group. https://www.nngroup.com/articles/saving-scroll-position/
- Crowley, M. (2020-11-17). Return users to the same place in the list. Baymard Institute. https://baymard.com/blog/return-same-place
- Datawrapper (2020-08-31). Our explanatory approach to visualizing data. https://www.datawrapper.de/academy/our-explanatory-approach
- Engadget (2020). Spotify Wrapped chronicles your 2020 listening habits in a stories-style format. https://www.engadget.com/spotify-wrapped-2020-050142508.html
- Jackson, D. (2017-02-02). New interaction behaviors in iOS 10. WebKit blog. https://webkit.org/?p=7367
- Kokkelink, D. (2016-11-03). Datawrapper becomes a mobile-first charting tool. https://www.datawrapper.de/blog/datawrapper-becomes-mobile-first-charting-tool
- Last.fm. Pro benefits. https://www.last.fm/pro/benefits
- Miller, M. (2017-03-17). The problem with interactive graphics. Fast Company. https://www.fastcompany.com/3069008/the-problem-with-interactive-graphics
- ONS. Interactive charts and animations. Service manual. https://service-manual.ons.gov.uk/data-visualisation/guidance/interactive-charts-and-animations
- Paul, S. (2023-08-06). Scrolljacking 101. Nielsen Norman Group. https://www.nngroup.com/articles/scrolljacking-101/
- Samora, R. (2017). Responsive scrollytelling best practices. The Pudding. https://pudding.cool/process/responsive-scrollytelling/
- Schade, A. (2018-02-11). Inverted pyramid: writing for comprehension. Nielsen Norman Group. https://www.nngroup.com/articles/inverted-pyramid/
- Segel, E., & Heer, J. (2010). Narrative visualization: telling stories with data. IEEE Transactions on Visualization and Computer Graphics, 16(6). https://homes.cs.washington.edu/~jheer/files/narrative.pdf
- Shneiderman, B. (1996). The eyes have it: a task by data type taxonomy for information visualizations. Proceedings of the IEEE Symposium on Visual Languages. https://drum.lib.umd.edu/items/155a868e-fb83-4115-9899-9187ea8c0498
- W3C (2022-10-25). Meta viewport allows for zoom (ACT rule b4f0c3). https://www.w3.org/WAI/standards-guidelines/act/rules/b4f0c3
- Sites observed on 2026-12-20: every page linked in the two example tables, plus this site's index, Oddities, Repertoire and Year in review B pages, https://www.gratefulstats.com/, https://phish.net/song/tweezer/history, https://pudding.cool/2017/05/song-repetition/ and the owner's Tidal Rewind. Some pages could not be read: Relisten, FBref and Google Finance blocked the visit, Google Trends refused with a rate limit, and the Met Office page was covered by its cookie notice.
