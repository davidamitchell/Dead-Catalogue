# What exists in the Dead's live music, and how it relates

The concepts and relations behind live music as the Dead and the bands around them played it, as of 2026-12-30 (W-0184). Each has a rule and the cases that test it. Nothing in the catalogue was changed to follow it. This is an ontology. It is not a data model, though it may inform one.

**How to read it**

- **Settled**: the idea is decided. Its exact wording can still improve.
- **Proposed**: a working rule, not decided.
- **Open**: a question with no decided answer.
- Facts have a link. *From memory* means nobody checked it.

The sentence it all hangs on: **a person performed in a performance of a piece, at a show.** It describes most performances. One can also be of no piece, or happen without a show.

**Questions it has to answer.** Where two rules are both consistent, these decide between them.

1. What did a band play only once? One-off jams are left out.
2. How many one-off jams were played in the summers?

---

## The concepts

### The thing a performance is of

*Settled. The word for it is open.*

> Something handed on from one playing to the next, which makes them playings of the same thing.

It holds even if nobody ever named the thing.

- **Why**: "a performance of" has to be finished by something that rules some playing in and some out.
- **In**: Casey Jones, Dark Star, Spanish Jam, Drums.
- **In, less surely**: Space. What is handed on may be [mostly the custom of playing it](../research/W-0181-prior-art-for-the-ontology.md), more than any music. Drums is surer than Space, with roots in drum breaks inside songs.
- **Out**: a one-off jam, played once with nothing carried on from it. It is a performance of no piece.
- **Hard**: tuning. An earlier proposal left it out. The band did it again and again, so if a custom is enough for Space, it may be enough for tuning.
- **Hard**: the Main Ten, a ten-beat riff of Mickey Hart's, was played for a couple of years and then [became part of Playing in the Band](https://deadessays.blogspot.com/2010/01/deads-early-thematic-jams.html). Something was handed on. The rule does not say whether that makes them one thing or two.

This page says **piece** where it needs a word. That is a stand-in, because the word is not chosen.

### Performance

*Settled that it can be of no piece. The wording is proposed.*

> One playing, by people, on one occasion. It is of one piece, or of none.

- **Of no piece**: a one-off jam. Counting it as a piece is just as consistent, and [the library standard does](../research/W-0181-prior-art-for-the-ontology.md). It would then be on the list for question 1, which is the wrong answer.
- **Being a jam** (*proposed*) is said of the performance itself. It is not worked out from having no piece, because tuning may have no piece either. A one-off jam is then a performance that is a jam and is of no piece. Spanish Jam is a jam too, but of a piece.

It does not need a show: a soundcheck or a studio session can have performances in it.

- **Test**: a piece that is left and comes back later is two performances. See "resumes" below.

### Show

*Settled.*

> An occasion when a band performs for an audience, in one place, as one event.

- **Two shows**: the early and late shows at Fillmore East on [14 February 1970](https://archive.org/details/gd1970-02-14.sbd.miller.97644.flac16).
- **Not a show**: a soundcheck, a studio session.
- **Not one show**: a run of nights, which is a pattern of several. A festival is a bigger occasion around the band's show.

### Band

*Proposed. How bands relate to each other is under the relations below.*

> A group that people belong to, and that stays the same group as they join and leave.

- **Test**: the Grateful Dead stayed one band while its [keyboard players changed](https://en.wikipedia.org/wiki/Grateful_Dead).
- **Hard**: [Fare Thee Well](https://en.wikipedia.org/wiki/Fare_Thee_Well:_Celebrating_50_Years_of_the_Grateful_Dead) in 2015 was four former members and three others, for five concerts. Whether that was a band is not settled.

### Person

*Settled.*

> One human being, whatever name they are written under, in every role.

- **Test**: Donna Jean Godchaux and Donna Godchaux are one person. So are Jerry Garcia the guitarist and Jerry Garcia the writer. *From memory.*

### Venue

*Settled.*

> A place where shows happen, in a city. It is the same venue when it is renamed.

- **A building pulled down, or a new one somewhere else with the same name**: a new building is a new venue, even with the old name or on the old site. A rebuild on the same site is linked to the old one as its successor.
- **One venue**: the Carousel Ballroom and [Fillmore West](https://en.wikipedia.org/wiki/Fillmore_West), the same hall renamed.
- **Several venues**: [Madison Square Garden](https://en.wikipedia.org/wiki/Madison_Square_Garden). The present one is the fourth to have the name.

### Set

*Settled, as part of order within a show.*

> A show is made of sets. A set is performances, one after another.

One performance can run into the next.

- **Test**: the late show on [14 February 1970](https://archive.org/details/gd1970-02-14.sbd.miller.97644.flac16) had three sets. In the third, China Cat Sunflower ran into I Know You Rider.

### Recording

*Settled.*

> A recording captures performances. One performance can have many recordings.

- **Test**: two people taping the same night from different seats made two recordings of the same performances.

---

## The relations

### A person performed in a performance

*Settled that people perform in performances. The rule for their part is proposed.*

> A person's part in a performance is that they sang, played, or both.

- **Test**: Donna Jean Godchaux sang, and sometimes played an instrument. The part belongs to one performance, so she could sing in one and play in the next.

### A person belongs to a band

*Open. This rule is proposed.*

> A person belongs to a band when the two have taken each other on with no end in view. It lasts until the person leaves, is let go or dies, or the band ends.

- **Who decides**: the person and the band, together, at the time. This is the hard part, more than where the line falls.
- **Why not "both say they joined"**: it fails where nothing was ever said.
- **In**: Tom Constanten, Donna Jean Godchaux, Vince Welnick, John Mayer in Dead & Company, and Robert Hunter, who never performed with the band.
- **Out**: Bruce Hornsby, and Mickey Hart from 1971 to 1974.
- **Not settled**: Warren Haynes in The Dead.

Evidence and weak points are in [W-0183](../research/W-0183-who-belongs-to-a-band.md). Belonging and performing are separate: either can be true without the other.

### One band is another, renamed

*Proposed.*

> The same band under a new name is one band.

- **Test**: the Warlocks [became the Grateful Dead](https://en.wikipedia.org/wiki/Grateful_Dead).
- **Test**: The Other Ones [changed their name to The Dead](https://en.wikipedia.org/wiki/The_Other_Ones) in 2003.

### One band carries on another

*Settled.*

> Someone who belonged to the first band is there when the second one forms, and the second sets out to follow the first and play what it played.

"Belonged" ties this to the rule above, which is open.

- **How many members**: membership matters, and no number of members settles it.
- **Why intention counts**: Phil Lesh and Friends is in because it set out to follow the Dead and play their songs. Whose songs they are does not decide it. Which band the new one set out to follow does.
- **Why they must be there at the start**: what the band was formed for decides it, and someone who joins later had no part in that. If a past member of the Dead joined Dark Star Orchestra now, it would still cover the Dead, and not carry them on.
- **Timing** counts only against a band. It can rule a band out and never in, because starting later proves nothing. Exactly what timing rules a band out is not settled (contradiction 9).
- **Any two bands**: take an invented band, made of members of Dead & Company who were never in the Dead, playing only Dead music. It set out to follow Dead & Company. So it carries on Dead & Company, and has no relation of its own to the Grateful Dead.
- **It does not pass down a chain**: that invented band carries on Dead & Company, not the Grateful Dead. Each step is its own relation.
- **Hard**: what a band set out to do is a judgement when nobody said. The rule also does not say if a band can set out to follow two at once.
- **In**: Dead & Company, The Other Ones, The Dead, Furthur, Phil Lesh and Friends.
- **Out**: RatDog, the Jerry Garcia Band, Legion of Mary, Dark Star Orchestra.

### One band covers another

*Settled.*

> The one band sets out to follow the other and play what it played, and nobody who belonged to the other is there when it forms.

Covering is a relation between two bands. It is not a kind of band.

- **Why intention counts**: playing one of a band's songs makes no relation between the bands. When the Dead played Dancing in the Street, that was a performance of a piece other people wrote.
- **What separates it from "carries on"**: whether someone who belonged to the first band was there at the start.
- **Holds**: Dark Star Orchestra covers the Grateful Dead.

### A person formed a band

*Settled as a relation. The rule's wording is proposed.*

> A person formed a band when they started it, alone or with others.

This is a relation between a person and a band. It replaces "a member's own band", which was a kind of band.

- **Alone or as leader**: Jerry Garcia formed the [Jerry Garcia Band](https://en.wikipedia.org/wiki/Jerry_Garcia_Band).
- **With others**: Jerry Garcia and Merl Saunders formed [Legion of Mary](https://en.wikipedia.org/wiki/Legion_of_Mary_(band)).
- **How it links two bands**: Garcia formed the Jerry Garcia Band and belonged to the Grateful Dead. The link between those two bands runs through him.
- **It says nothing about "carries on"**: Phil Lesh formed Phil Lesh and Friends, and that band carries on the Dead. Both are true.

### A performance resumes another

*Settled.*

> When a piece is left unfinished and the band comes back later to finish it, that is two performances. The second resumes the first.

The other choice was one performance in two parts. "Unfinished" is proposed wording. Without it, every later playing of a song would resume the one before.

- **Test**: on 25 April 1977 the band left Playing in the Band for Drums and Wharf Rat, then [came back to it](https://en.wikipedia.org/wiki/30_Trips_Around_the_Sun).

### A person wrote a piece

*Settled.*

> A person wrote the words, the music or both. A piece can have several writers, or none known.

- **Several**: Playing in the Band, [words by Robert Hunter, music by Bob Weir with help from Mickey Hart](https://en.wikipedia.org/wiki/Playing_in_the_Band).
- **None known**: [I Know You Rider](https://en.wikipedia.org/wiki/30_Trips_Around_the_Sun), a traditional song.

### A person heard a performance

*Settled.*

> A person heard a performance at the show, or through a recording.

- **Test**: someone who was there and later played the tape heard the same performance both ways.

---

## Where the parts contradict each other

Found while writing this down. Each keeps its number once settled. Settled so far: 1, 2, 8, 11 and 12.

### Parts that cannot both stand, or that miss a case

1. **The invented band both covered the Dead and did not.** It was formed to play Dead music, and nobody who belonged to the Dead was there. By the earlier rule, it covered the Dead. *Settled*: what counts is which band it set out to follow, not whose songs it plays. It set out to follow Dead & Company, so it carries them on and does not cover the Dead.
2. **A one-off jam had no place in a set.** A set is made of performances, and a performance had to be of something handed on. *Settled*: a one-off jam is a performance of no piece. So it is in the set, and it is not among the things played only once.
3. **A piece can exist before anything is handed on.** A person writes it first. The rule only finds it from the second playing on. A song played once fails the rule, and nobody has said that is meant. It matters for question 1: as the rule stands, a song nobody else ever played is not a piece if the band played it once. It would be missing from the list. A song taken from another band would be on it.
4. **"Resumes" may cross from one show to another.** It was settled as part of order within a show. A reader on the band's site says the band once [finished Playing in the Band the following evening](https://dead.net/node/360852).
5. **There is a third way to hear a performance.** Fare Thee Well was [shown live in cinemas](https://en.wikipedia.org/wiki/Fare_Thee_Well:_Celebrating_50_Years_of_the_Grateful_Dead). People there were not at the show and were not playing a recording. Someone in the room for a soundcheck is missed too, because a soundcheck is not a show.

### Parts that need each other in a circle, or lean on something open

6. **Band and belonging define each other.** A band is a group people belong to. Belonging is to a band. Starting from the founders helps, and does not say what makes a group a band.
7. **"Carries on" rests on "belonged", which is open.** Members of the Dead including Bob Weir and Phil Lesh have [appeared on stage with Dark Star Orchestra](https://en.wikipedia.org/wiki/Dark_Star_Orchestra). That no longer matters, because they were not there when it formed (see 8). It still matters for whoever starts a band. If Bruce Hornsby formed a band to play the Dead's music, with nobody else from the Dead, whether it carried on the Dead would depend on whether he had belonged.
8. **Someone could join late.** Suppose a past member of the Grateful Dead joined Dark Star Orchestra tomorrow. *Settled*: it still covers the Dead. The "carries on" rule now says the person must be there when the band forms.
9. **Timing can rule a band out, and nothing says when.** The one example is Dark Star Orchestra, ruled out for overlap in time. It [began in 1997](https://en.wikipedia.org/wiki/Dark_Star_Orchestra), after the Dead ended, so what it overlapped with is not clear. Phil Lesh and Friends did overlap: the name was [first used for one gig in 1994](https://en.wikipedia.org/wiki/Phil_Lesh_and_Friends). That band still counts as carrying on. The clash goes away if the band Lesh formed under the name in 1998 is a different one.

### Parts that overlap or do not line up

10. **The Other Ones and The Dead are listed as two bands that carry on.** They changed name, so by the renaming rule they are one.
11. **Phil Lesh and Friends was a member's own band and also carried on.** *Settled*: a person forming a band and that band carrying on another are two different relations, so both can hold. RatDog also [played some Dead songs](https://en.wikipedia.org/wiki/RatDog). It does not carry on the Dead, because it did not set out to follow them.
12. **The cover rule was too wide.** It let in any band that played one song linked to another band, so the Dead covered every band whose songs they played. *Settled*: one band covers another only when it set out to follow that band and play what it played. Like "carries on", it looks at who was there at the start, so it now matches 8.
13. **A show needs a band and an audience. A performance needs neither.** This is not a contradiction. It does mean "at a show", in the sentence at the top, describes most performances and not all. A person playing alone to an audience has no show at all under the rule.

### Words in the rules that are too narrow

14. **"In a city."** A festival in a field is a place where a show happens.
15. **"A person wrote."** The credits for Dark Star differ even within [one article](https://en.wikipedia.org/wiki/Dark_Star_(song)): the summary credits the music to the Grateful Dead, the text to Jerry Garcia. If a band can write, the rule needs to say so. Drums is a harder case. It was first treated as having no known writer, but [one box set](https://en.wikipedia.org/wiki/30_Trips_Around_the_Sun) credits it to the drummers who played it, so the credit changes with the line-up. That sits badly with Drums being one piece handed on.
16. **"One after another."** The Main Ten turned up [inside two versions of Dark Star in 1969](https://deadessays.blogspot.com/2010/01/deads-early-thematic-jams.html). Either one performance sat within another, or the riff was part of Dark Star. The order rule has no room for the first.
17. **"A recording captures performances."** The release Grayfolded was [layered from many performances of Dark Star](https://en.wikipedia.org/wiki/Dark_Star_(song)). Hearing it is not hearing any one of them.

---

## Still open

1. **Who belongs to a band.** One rule is proposed above.
2. **The word for the thing performed.** "Piece" or "song". [W-0182](../research/W-0182-what-others-say-is-performed.md) compares what others use. Its own definition of "piece", music with a name, is replaced by the concept settled here.
3. **Where a jam that grew out of a song belongs.** Proposed: to the performance it grew out of. Then it is not a performance of its own, and question 2 does not count it. A jam that stands alone is settled: it is a performance of no piece.
4. **When something happened.** Question 2 asks about summers. No concept here says when a performance or a show took place.
