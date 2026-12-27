# How USAFacts states insights in words, and what producing such text here would take (W-0110)

2026-12-20. USAFacts publishes US government data with charts and short explanations. This write-up covers how it phrases its insights and how this site could produce text of that kind, with the cost and risk of each way. Nothing is built.

One constraint comes first. On W-0108 the owner said he does not like song pages that open with generated sentences ("don't like the sentences aspect"). So whether any page carries insight text at all is his decision. What follows sets out the options.

**How it was read.** On 2026-12-20 I read two USAFacts articles, "US-Canada trade history in six charts" and "Which countries own the most US debt?", on an emulated iPhone, plus its editorial guidelines page.

---

## How USAFacts phrases an insight

I observed six patterns across the two articles. Pattern 1 holds in the debt article only; the trade article's title and headings are statements:

1. **A heading asks a question, and the first sentence answers it with a number (debt article).** The title "Which countries own the most US debt?" is followed by "As of July 2026, foreign countries own approximately $8.9 trillion in Treasury securities, or 23.3% of total US debt."
2. **A chart's heading states its finding, and the line under it names the measure.** "Canada has historically been the US' top or second trading partner." Under it: "Share of total trade value (imports + exports) by country".
3. **Absolute and relative values come together.** "$8.9 trillion ... or 23.3%".
4. **Every figure is dated.** "As of July 2026", "In 2025". A chart's subtitle gives its date range ("April 1993 to July 2026").
5. **Extremes are named with their date.** "the lowest share since this data collection began in April 1993".
6. **Causes are attributed to events or sources, not to the data.** "Foreign ownership of US debt fell early in the COVID-19 pandemic as countries such as ... sold".

The editorial guidelines say USAFacts goes "straight to the original government datasets" and that "When data has gaps, delays, or uncertainties, we call that out". They say nothing on how sentences are written or checked. Whether USAFacts writes its text by hand or generates it is not stated on the pages read.

---

## Ways this site could produce such text

| Way | How | Cost | How it stays true to the data | Risk |
|---|---|---|---|---|
| A. No text | Charts and numbers only, with the measure, unit and period in each chart's subtitle | None | Nothing to keep true | A finding the reader would have to work out stays unsaid |
| B. Templates at build time | A sentence pattern per finding type, filled from the computed numbers at site build ("{song} was played at {share}% of shows in {year}, {change} on {prior year}") | Small: one template per kind of finding, plus a test per template | Every number comes from the same computation as the chart, so a test can compare them | Repetitive wording; a template can state a pattern that is not there, for example call a change "a rise" when it is within noise. Each template needs a rule for when it may fire |
| C. A language model at build time | The build passes each view's computed numbers to a model, which writes the sentence; the output is stored with the build | A model call per page per build, an API key in the build, and a check step | Only if a check compares every number and named item in the text with the computed data, and fails the build on a mismatch | Models writing chart summaries are known to add facts that are not in the input (Kantharaj et al. 2022; Obaid ul Islam et al. 2023). The check catches wrong numbers but not wrong claims of cause or trend. Output can change between builds |
| D. A language model at reading time | The reader asks; a model answers from the data (the W-0114 MCP idea) | A model call per question, outside a static site | The answer cites the rows it used | Answers cannot be reviewed before the reader sees them |
| E. Written by hand | The owner or a session writes the finding when a view is built | Time per finding | Becomes wrong silently when the data changes, unless a test pins the numbers it quotes | Goes stale |

The phase 1 rule bans language models in extraction only ("No LLM in extraction"). Phase 2 has no rule on generated text. Way C or D would need one: an ADR saying where a model may write and how its output is checked.

---

## What could be reused without sentences

These USAFacts patterns work without any generated prose, so they do not conflict with the owner's answer on W-0108:

- **Chart subtitles that name the measure, unit and period** ("Share of shows that played the song, 1965 to 1995"). This is pattern 2's second line. It is fixed text per chart, not a sentence about the data.
- **Absolute and relative together.** Every count shown with its share, by default, with both kept. A quiet setting could choose which one leads.
- **Dated figures and named extremes as labels.** A label such as "lowest since 1971" on the chart, filled from the data. This is template way B at its smallest: a label, not a sentence.

## Proposed items (not added)

1. Every chart subtitle names its measure, unit and period. This is fixed text, no generation.
2. An ADR on generated text in phase 2: whether it is allowed, and if so ways B and C with their checks. This is the owner's decision first.

## Sources

- USAFacts. US-Canada trade history in six charts. https://usafacts.org/articles/us-canada-trade-history-in-six-charts/
- USAFacts. Which countries own the most US debt? https://usafacts.org/articles/which-countries-own-the-most-us-debt/
- USAFacts. Editorial guidelines. https://usafacts.org/editorial-guidelines
- Kantharaj, S., et al. (2022). Chart-to-Text: a large-scale benchmark for chart summarization. ACL 2022. https://aclanthology.org/2022.acl-long.277/
- Obaid ul Islam, S., Škrjanec, I., Dušek, O., & Demberg, V. (2023). Tackling hallucinations in neural chart summarization. INLG 2023. https://arxiv.org/abs/2308.00399
