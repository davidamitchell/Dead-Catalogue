# What Roon and the Music Genome Project treat as a piece (W-0186)

Research, 2027-01-01. Two music services, looked at for one question: what is the thing a performance is of? It feeds contradiction 3 in [the ontology](../docs/ontology.md): a song played once fails the rule for a piece. It changes no rule.

**How to read it.** A statement with a link was read at that link on 2027-01-01. *Staff* means a Roon employee wrote it on Roon's forum. *User* means a customer did, and Roon may not agree. *Mine* means I concluded it and no source says it. "Not found" means I looked and saw nothing.

---

## The answer

| | Roon | Music Genome Project (Pandora) |
|---|---|---|
| What a performance is of | A **composition** | Nothing. It has no such idea that I found. Each recording is described by itself |
| A song played once | A composition with one performance | One recording, one description |
| Structure | Written down about a composition: its form and its parts | Scored for each recording, as one trait among hundreds |
| Is improvising composing? | Its documents don't say. Staff say a composer credit is enough. How the music was made doesn't come into it (*mine*) | Not found |

**For contradiction 3 (*mine*):**

1. **Roon doesn't have the problem.** A composition exists by itself, however few times it was played. So a song played once, with a composer credited, is still a composition.
2. **Roon's test can't be borrowed whole.** A composer credit is enough to make a composition there. Credit a one-off jam to its players and it is a composition too, which puts it back among the things played only once.
3. **Neither one tests the idea that a piece is a structure the players know before they start.** Roon records who is credited. The Music Genome Project records what can be heard. Neither records what the players knew.

---

## Roon

### What it says

Roon's [metadata model](https://help.roonlabs.com/portal/en/kb/articles/metadata-model) is its own technical reference. The page says it was last updated five years ago and may not be complete.

- "Performances are simply a link between a composition and one or more tracks on the same album." So a performance there is always of a composition.
- A composition has one identity everywhere: "There is only one Ludwig Van Beethoven. And only one Symphony No. 9 in his catalog." A performance's identity comes from the files in one library.
- A composition can have composers, start and end dates, a form, instrumentation, and parts. Parts are how the work breaks down "on earth, but not necessarily how it breaks down into parts on any particular album".
- When Roon can't identify an album, a program looks for patterns and makes up composition and performance entries to fit.

Roon staff add, on the forum:

- "[All tracks with composers are compositions](https://community.roonlabs.com/t/what-constitutes-a-composition/23756)" (*staff*, 2017). One with a single performance still exists. Roon just may not show a link to it. Users report credited tracks that Roon still doesn't treat as compositions. Whether a credit is needed isn't clear either: [one user says it is](https://community.roonlabs.com/t/same-songs-what-identifies-it/262903).
- Two takes of Flamenco Sketches on one CD should not be treated as one performance: "[Multiple takes are extremely common in Jazz and are different performances](https://community.roonlabs.com/t/not-consecutively-appearing-multi-part-works-and-performance-count/47511)" (*staff*, 2018).

Flamenco Sketches is [five scales, each played "as long as the soloist wishes"](https://en.wikipedia.org/wiki/Kind_of_Blue), and the players improvise on them. Roon staff still call it one composition, and each take a performance of it. So a composition there can leave most of the playing open, if something is shared between the takes (*mine*). What was shared was made first: the pianist, Bill Evans, said Miles Davis thought of the settings only hours before recording.

### How it treats the hard cases

The three Roon help pages I read (the model, file tags and compositions) don't mention jams, improvising, medleys, Drums, Space or ragas. The right-hand column says where each answer comes from.

| Case | What Roon does | Basis |
|---|---|---|
| One-off jam | With a composer credit, a composition with one performance. Without one, not clear | *Mine*, from the model and the staff answer |
| Improvised concert | Keith Jarrett's Köln Concert, [mostly improvised](https://en.wikipedia.org/wiki/The_K%C3%B6ln_Concert), [played as one work in four parts](https://community.roonlabs.com/t/deadhead-needed-to-solve-my-problem/130555). Whether Roon or the streaming service grouped it isn't known | *User*, 2020 |
| Medley | [One composition of its own](https://community.roonlabs.com/t/medleys-composition-translations/44949), not linked to the songs in it | *User*, 2018 and 2019. No staff answer |
| Songs run together, such as China Cat Sunflower into I Know You Rider | Other users suggest [tagging them as one work in parts](https://community.roonlabs.com/t/deadhead-needed-to-solve-my-problem/130555) by hand, so they play in order. Another user warns that this [loses the link to each song's composition](https://community.roonlabs.com/t/is-it-possible-to-create-works-compositions-like-in-classical-music/265008) | *User*, 2020 and 2024 |
| Drums, Space | Not found. By the model they go the way of the jam: a credit is enough. The credit for Drums [changes with the line-up](../docs/ontology.md) (contradiction 15) | *Mine* |
| Raga | Not found | |
| Jimmy Stewart | Not found. By the model, the same as the jam | *Mine* |

**Structure as its own thing**: partly. Form is [something you can filter compositions by](https://help.roonlabs.com/portal/en/kb/articles/compositions), and many compositions can share one. It is a kind of structure. It isn't the particular structure a band carries from one night to the next (*mine*).

**Improvising as composing**: not stated. By the staff answer, improvised music with a composer credit is a composition (*mine*).

---

## The Music Genome Project

### What it says

It is a system for finding songs that sound alike, so it was built for a different question.

- Its [patent](https://patents.google.com/patent/US7003515) calls it "a large database of records, each describing a single piece of music". A song is a list of scores, called genes, from 0 to 5. Jazz songs have about 400.
- Founder Tim Westergren's [sworn testimony](https://www.crb.gov/rate/14-CRB-0001-WR/statements/Pandora/7_Written_Direct_Testimony_of_Timothy_Westergren_PUBLIC_pdf.pdf) says the scores come from "analyzing each recording", and that a trait "must be aurally detected". So "song" there means a recording (*mine*). It also says "the work" in passing. It never says what a work is, or that two recordings can share one.
- The traits cover "instrumentation, tempo, form, melody, harmonic structure and lyrical content".
- A [paper written with Pandora staff](https://zenodo.org/records/1417523) says some traits describe production, "e.g., studio, live". So a live version and a studio version would score differently (*mine*).

### How it treats the hard cases

- **A one-off jam, Drums, Space, a Jimmy Stewart**: nothing found that treats any of them specially. By its method each would be one more recording with scores (*mine*).
- **Medleys**: not found.
- **Ragas**: no mention found. That paper lists Indian as a kind of world music, and says the traits it used are meant to work across genres "in western music".
- **Several versions of one song**: nothing found that ties them together. Two versions would be near each other only if they sound alike (*mine*).
- **Structure as its own thing**: no. Form and harmonic structure are scored for each recording. They are not things two recordings share.
- **Improvising as composing**: not found. There may be a trait for improvising. I found no published list of traits, so I can't say.

---

## Jimmy Stewarts, from the band

I found neither service covering them, so this is from Umphrey's McGee.

- The [band's site](https://umphreys.com/faq): "a structured, completely improvisational musical segment", often with "predetermined chord progressions, rhythmic frameworks, or melodic motifs".
- Guitarist Brendan Bayliss, [in 2008](https://glidemagazine.com/140981/umphreys-mcgee-the-jimmy-stewart-story): "Nobody knows what they are going to play, just the key and the tempo. If something is written down, it will just be chords, or an idea like 'funk' or 'hip hop'."
- In the same article, guitarist Jake Cinninger says the band tries not to go back to an idea. The writer says one, which fans call Mrs. Robinson's Strut, had still come back about twelve times.
- Some became songs. Morning Song came from two of them, with a verse added and some reworking. Bayliss called using them this way "song writing on the fly".

So the players describe improvising as a way of writing. The song comes when they listen back, keep something and work on it (*mine*).

---

## What this means for contradiction 3

All of this section is *mine*.

**What holds up**

- Giving a composition its own existence, as Roon does, fixes a song played once. It doesn't need a second playing.
- A piece can leave most of the playing open. Flamenco Sketches does.
- Composing can start with improvising. Morning Song did. It took keeping something and working on it, as well as playing it.

**Four rules for a piece, and what each leaves to settle**

1. **Handed on, or written first.** The smallest change. A song written and played once is in, and a free jam is out. It has to say what counts as written: an album can credit a jam to its players.
2. **Kept.** An improvisation becomes a piece when someone keeps part of it and uses it again. This is close to what "handed on" says already. It fits Morning Song. It doesn't help a written song played once, so it would go with rule 1. It has to say how much must be kept, and whether the first jam then counts as a performance of the piece. If it does, a one-off jam can stop being one later.
3. **A structure the players know before they start.** A written song played once is in, and a free jam is out. It changes the settled idea, which is about handing on: a structure used once is not handed on. A one-off Jimmy Stewart becomes a piece if a key and a tempo are enough, and joins the things played only once. So the rule must say how much is enough. Space is hard at the other end, because little but the custom may be known beforehand.
4. **Anything composed, with improvising counted as composing.** Every one-off jam is then a piece. That reverses what is settled: a one-off jam is a performance of no piece.

**A limit on rule 3**

Structure you can hear is not the same as structure known beforehand. A free jam can have a clear shape that nobody planned. So a recording alone can't always settle which it was.

---

## What I couldn't check

- **Pandora's own community pages** on the project now lead to a general help page. An old copy of the list of traits was blocked from here. Pandora's [about page](https://www.pandora.com/about/mgp) has no detail on any of this.
- **The real entries.** I didn't open Roon or Pandora and look up Drums, Space, a raga or a Jimmy Stewart. The cases marked *mine* come from the rules each one states, not from seeing the result.
- **Roon's outside sources.** Users say its entries come [partly from other databases](https://community.roonlabs.com/t/what-metadata-sources/53288), so a case can turn on what they say. [Earlier research](W-0181-prior-art-for-the-ontology.md) covers how one of them, MusicBrainz, treats Space.

## The check

An independent reviewer checked quotes, sources and reasoning twice against the saved pages. The first read found the composer credit overstated, Flamenco Sketches used for more than it shows, and two rules missing. The second found no serious fault, and seven small ones. All are fixed. The last seven fixes were not read again.
