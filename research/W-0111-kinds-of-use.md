# Kinds of use for this site, and how to find them with one user (W-0111)

2026-12-20. The owner named four kinds of use: seeking insight, exploring, needing an answer, and finding things to listen to. He asked what others there are and how to work them out when he is the only user. This write-up maps his four onto two published task typologies, lists the kinds the typologies add, and sets out methods that work with one user.

---

## The owner's four, placed in published typologies

Two typologies are used here.

- **Brehmer and Munzner (2013).** Their typology of visualization tasks splits *why* someone uses a visualization into:
  - **consume**: present, discover or enjoy
  - **search**: by whether the target and its location are known. Lookup means target and location known. Locate means target known, location not. Browse means location known, target not. Explore means neither.
  - **produce**: annotate, record or derive new data
  - **query**: identify, compare or summarise

  In their words, "Discover is about the generation and verification of hypotheses" and "Enjoy refers to casual encounters with visualization".
- **Marchionini (2006).** He splits search into three:
  - **lookup**: fetch a known fact
  - **learn**: build knowledge over several passes
  - **investigate**: long, critical work that is fitted into what one already knows

| Owner's kind | Brehmer and Munzner | Marchionini | Questions it brings (examples) | What a page must do for it |
|---|---|---|---|---|
| Needing an answer ("which year did they first play X?") | Search: lookup or locate; query: identify | Lookup | "Which year did they first play Dark Star?"; "How many times did they play Morning Dew in 1977?"; "What did they open with at Cornell?" | Reach the fact in few steps from a search or the address, and show it without interpretation |
| Exploring | Search: browse or explore | Learn | "What else happened at shows like this one?"; "Where does this song usually sit in a show?"; "What changed after Keith joined?" | Let one thing lead to the next: every value links on, and the place is kept (W-0102) |
| Seeking insight | Consume: discover | Investigate | "Were the 1977 shows really less varied than 1972?"; "Do some songs only follow each other by chance?"; "Which shows broke from their year?" | Show the comparison against chance or against the past, and say whether a pattern was tested |
| Finding things to listen to | Consume: enjoy, ending in an action outside the site | Not covered | "Find me a Scarlet Begonias I haven't heard that runs long"; "Which oddball 1970 shows should I play next?"; "What is a strange show from a year I listen to most?" | End at something playable; phase 2 defers it ("Not yet") |

## Kinds the typologies add

These come from the typologies. Whether the owner has these uses is unknown until the methods below are tried.

1. **Comparing (query: compare).** Two shows, two years, two versions of a song side by side. Questions: "How did 1972 Europe differ from 1972 at home?"; "Which of these two Eyes of the World runs is longer?". No page does this directly yet.
2. **Summarising for someone else (consume: present).** Showing a friend a finding: needs a shareable address that reproduces the view, and an image or table that stands on its own. Question: "How do I show someone the 1977 Cornell run in one link?"
3. **Checking the data (query: identify, aimed at the data itself).** "Is this show's setlist right?", "Which source says what?", "Why does this show have two setlists?". The catalogue keeps conflicts between sources (`conflicts.csv`), and no page shows them.
4. **Returning (locate).** Going back to a show or song seen before. Needs stable addresses and, for one user, possibly a history of what he looked at. Question: "Which show was that odd 1969 one I saw last week?"
5. **Producing (produce).** Saving or annotating: a list of shows to hear, a note on a show. Questions: "Where is my list of shows to hear?"; "What did I note about this show?". Nothing on the site keeps state for him.

## Methods for one user

The owner is the designer's only user, which is the situation the HCI literature calls autobiographical design: "research drawing on extensive, genuine usage by those creating or building the system" (Neustaedter & Sengers 2012). The methods below fit it. Each is cheap and can start now.

| Method | What it gives | Cost | Source or basis |
|---|---|---|---|
| A log of his asks | Every request he has made in this project, tagged with the kind of use it serves. The project chat and backlog already hold them from 2026-12-12 on | One pass over the backlog Context quotes, then the project chat for items without one | Reading existing records of a person's own use is the collection and reflection stages of personal informatics (Li, Dey & Forlizzi 2010). 32 of the 63 backlog items from W-0059 on quote the owner in Context (38 hold quote marks, 6 of them quoting labels or code); the rest need the project chat |
| A visit diary | After each visit to the site, one line: what he came for, whether he got it, where he stopped | One line per visit, on his phone | Genuine use by the builder is the core of autobiographical design (Neustaedter & Sengers 2012); the diary study as a method for recording use in the user's own setting is Rieman (1993) |
| Tasks per kind | For each kind of use, two or three concrete tasks ("find the last time they played X", "find a show unlike its year"), tried on the live site with the time and the number of taps recorded | Half an hour per round | Task-based usability testing; Nielsen (2000) reports that a round of five participants found 85% of usability problems. With one participant, a round finds fewer, so rounds repeat |
| Page analytics | Which pages and settings he opens, from the address settings already planned (W-0102) | Needs a counter, and a static host has none | Not recommended: a privacy and hosting cost for a single user, and the diary gives the reasons as well as the counts |
| His own listening data | What he actually plays (Last.fm, Tidal), set against what the site suggests | Waits on the Last.fm join, which phase 2 defers | Owner's goal (2026-12-18) |

The first method costs the least. 32 of the 63 backlog items from W-0059 on quote the owner in Context, and the project chat holds the rest, so tagging those asks by kind of use shows which kinds he has actually brought and which none of the pages serve.

## Proposed items (not added)

1. Tag every owner ask in the backlog's Context quotes by kind of use, and list which kinds have no page.
2. A short task list per kind of use, run on the live site, with time and taps recorded.
3. A comparison view (two shows, two years or two versions side by side), if the first two confirm the need.

## Sources

- Brehmer, M., & Munzner, T. (2013). A multi-level typology of abstract visualization tasks. IEEE TVCG 19(12), 2376-2385. https://www.cs.ubc.ca/labs/imager/tr/2013/MultiLevelTaskTypology/
- Marchionini, G. (2006). Exploratory search: from finding to understanding. Communications of the ACM 49(4), 41-46. https://ils.unc.edu/courses/2018_fall/inls509_001/Reading/Marchionini06.pdf
- Neustaedter, C., & Sengers, P. (2012). Autobiographical design in HCI research: designing and learning through use-it-yourself. DIS 2012, 514-523. https://doi.org/10.1145/2317956.2318034
- Li, I., Dey, A. K., & Forlizzi, J. (2010). A stage-based model of personal informatics systems. CHI 2010, 557-566. https://doi.org/10.1145/1753326.1753409
- Nielsen, J. (2000, March 18). Why you only need to test with 5 users. Nielsen Norman Group. https://www.nngroup.com/articles/why-you-only-need-to-test-with-5-users/
- Rieman, J. (1993). The diary study: a workplace-oriented research tool to guide laboratory efforts. INTERCHI 1993, 321-326. https://doi.org/10.1145/169059.169255
