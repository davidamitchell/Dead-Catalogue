# Design guidance digest from the W-0106 write-ups (W-0107)

2026-12-20. The standards, principles and guidance stated in the write-ups that W-0106 dropped as examples, plus the standards it cited. For each entry: what the source says, its basis, which of the owner's three principles it serves (Lead: don't bury the lead; Place: don't let the user lose their place; Native: don't break native behaviour) or the further principle it names, a check two reviewers would score the same, and whether the Skills `interface-design` or `data-visualization` skill (as pinned in this repository, Skills PR #47) already covers it. Nothing in either skill changes here; where these entries could go is the open question on Skills backlog W-0050.

**Basis labels.** *Measured*: a study or usage data with numbers. *Standard*: a W3C standard or rule. *Practitioner (Apple)*: practitioner guidance from Apple's Human Interface Guidelines, kept apart because it is the guidance for the device the site is read on. *Practitioner*: a published account by a team that built such pages, without numbers. *Researcher canon*: a principle from a research paper that describes or proposes, without measuring an effect.

---

## What the write-ups add

1. **23 entries in all**: 9 for Lead, 6 for Place, 6 for Native, and 2 further (accessible chart descriptions, consistency). 3 are fully covered by the two design skills, 12 partly, and 8 not at all.
2. **Only one entry measures an effect on users, and it supports Lead.** Nielsen Norman Group's 2018 eyetracking of 120 people found 57 per cent of viewing time above the fold and 74 per cent in the first two screenfuls (Fessenden 2018). It was measured on a 1920 by 1080 desktop screen, not a phone.
3. **Two W3C standards bear on Native, and neither skill has them.** WCAG 2.5.7 Dragging Movements applies when content "actively suppresses the user agent's own scrolling functionality" and reads the drag itself: that function then needs a single-tap alternative. The W3C rule "Meta viewport allows for zoom" fails any page that sets `user-scalable=no` or a `maximum-scale` under 2.
4. **Place has no standard and no controlled study.** Its support is Baymard's usability testing, which saw users abandon sites when back lost their place (13 per cent of benchmarked sites did that), and Nielsen Norman Group's guidance on saving scroll position.
5. **The skills conflict with the guidance in three places.** These are in the last section.

---

## Lead: don't bury the lead

| # | Guidance | Source | Basis | Check | In the skills |
|---|---|---|---|---|---|
| L1 | Put high-priority content in the first screens: 57% of viewing time was above the fold, 74% in the first two screenfuls, 81% in the first three. Avoid "false floors" that look like the end of the page. | Fessenden 2018 | Measured (eyetracking, 120 participants, desktop 1920 by 1080) | The page's summary line (its first heading or first sentence) states a finding about the data and sits on the first screen at 390 by 844. | Not covered. W-0050 names this article as the nearest evidence. |
| L2 | Inverted pyramid: put the key point first, then the details. Make the first sentence of each paragraph the most important, and use headings that describe. | Schade 2018 | Practitioner | Under each heading, the first sentence contains the claim the heading names. | Not covered by the design skills; `plain-language` covers it for prose ("Lead with the most important sentence"). |
| L3 | "Summarize the main message of your chart." A title and subtitle should give the key information without the reader having to read the chart (Weather's next-hour rain). | Apple, Charts | Practitioner (Apple) | Each chart has a title or subtitle that states its main message in words. | Partly. `data-visualization` asks for a finding as the title only in explain mode; in explore mode it asks for the question (see Conflicts). |
| L4 | "Write descriptions that help people understand what a chart does before they view it." | Apple, Charts | Practitioner (Apple) | A title or subtitle above each chart names its measure, unit and period. | Covered by `data-visualization` (explore mode: title with the question the chart answers). |
| L5 | "Don't require interaction to reveal critical information." Datawrapper: don't hide important information in a layer the reader must first reveal. Archie Tse (NYT): "If you make a tooltip or rollover, assume no one will ever see it." | Apple, Charts; Datawrapper 2020 | Practitioner (Apple; Datawrapper) | Every value named in the page's summary line is visible without a tap. | Partly. `interface-design` Rule 4 bans hover-only content; nothing bans tap-only content. |
| L6 | Make one clear point per chart. | Datawrapper 2020 | Practitioner | One sentence on or beside the chart states its point. | Partly. `data-visualization` explain mode only. |
| L7 | Use interactivity only when the most important information cannot be shown clearly in a static chart, because it makes the reader choose before seeing anything. Small multiples are the alternative. | ONS service manual; Broad 2021 | Practitioner | For each interactive control, the page names the information it reveals that no static view shows. | Partly. `data-visualization` 5 limits interaction to explore mode or readers with different questions and asks each interaction to name its question; nothing requires showing first that a static view cannot do the job. |
| L8 | Martini glass: open with a short author-driven narrative, then hand over to free exploration. It was "the most common" structure among the interactive examples in a study of 58 narrative visualizations. | Segel & Heer 2010 | Researcher canon (descriptive, no measured effect) | The page states a finding before its exploration controls. | Partly. `data-visualization` allows it ("an explorer can hold explain views") but does not ask for it. |
| L9 | Overview first, zoom and filter, then details on demand. | Shneiderman 1996 | Researcher canon (`data-visualization` calls it "a design heuristic, not a measured result") | A view's first state shows every record, aggregated, before any filter is applied. | Covered (`data-visualization` 5.1). |

## Place: don't let the user lose their place

| # | Guidance | Source | Basis | Check | In the skills |
|---|---|---|---|---|---|
| P1 | Return users to the same position in a list after they go back from a detail page. With load-more lists, update the address on each load (pushState) so back restores the position. 13% of benchmarked sites failed, and testing saw users give up; it was worse on mobile. | Crowley 2020 | Practitioner (usability testing; share of benchmarked sites) | Open a detail, press back: the list shows the same item at the same place. | Not covered. |
| P2 | Save the scroll position within a session (about 30 to 60 minutes). If the content has changed, reset it with a visible cue instead. | Chan 2025 | Practitioner | Same as P1, and after a reload within the session. | Not covered. |
| P3 | Make every state reachable by its address, so a reader can share exactly what they see. | `data-visualization` Section 5.4, which this row restates; seen in practice on [Our World in Data](https://ourworldindata.org/grapher/life-expectancy) (W-0106) | Practitioner | Select something, reload: the same selection shows. | Covered (`data-visualization` 5.4). Not yet built on several pages (W-0102). |
| P4 | Keep continuity among charts of the same data: when a small chart opens into a larger one, keep the same type, colours, marks and annotations. | Apple, Charting data | Practitioner (Apple) | A measure drawn on two pages uses the same type and colours on both. | Partly. `data-visualization` 5.2 links views on one screen, but nothing covers continuity across pages. |
| P5 | "Help people notice important changes in a chart." Animation alone is not enough: show the change in another way too, for people who turn animation off or use VoiceOver. | Apple, Charts | Practitioner (Apple) | When a selection changes a chart's axes or marks, text or a marker also shows the change. | Not covered. |
| P6 | Show that there is more below the screen, for example with text cut off at the bottom edge, so the reader doesn't stop at a false floor. | Fessenden 2018 | Practitioner (drawn from a measured study) | At 390 by 844, an element is cut by the bottom edge of the first screen. | Not covered. |

## Native: don't break native behaviour

| # | Guidance | Source | Basis | Check | In the skills |
|---|---|---|---|---|---|
| N1 | Don't change the speed or direction of scrolling. Avoid scroll hijacking on mobile unless the benefit clearly outweighs the cost, and keep text out of it. Testers were disoriented, and it was worse on phones. | Paul 2023 | Practitioner (qualitative usability test) | A swipe that starts on a chart scrolls the page in the swipe's direction, by within 10 per cent of the same swipe started outside the chart. | Not covered; W-0050 is open on it. |
| N2 | WCAG 2.5.7 Dragging Movements (AA): everything done by dragging can also be done with a single pointer without dragging. It does not apply to the browser's own scrolling. It does apply when content suppresses the browser's scrolling and reads the gesture itself. | W3C, Understanding 2.5.7 | Standard | Every custom drag also works by single taps. | Not covered, and `interface-design` Rule 3 conflicts with it (see Conflicts; W-0050 note 1). |
| N3 | Don't block zoom. The W3C rule fails `user-scalable=no` and a `maximum-scale` under 2, as a failure of 1.4.4 Resize text. iOS Safari ignores both settings (Jackson 2017). | W3C ACT rule b4f0c3; Jackson 2017 | Standard; Practitioner (browser maker) | The viewport tag passes the rule. | Partly. `interface-design` Rule 6 tests 200% text size but not the viewport tag or `touch-action`. |
| N4 | Keep native scroll for story steps. Avoid tap or swipe steppers, because they override the browser. Size steps from the real window height, not `vh`, which changes as phone toolbars show and hide. Remove hover on phones. | Samora 2017 | Practitioner | No step advances on a tap; the page scrolls through every step. | Partly. `interface-design` Rule 4 covers hover; nothing covers steppers. |
| N5 | Never make an animation the only way to get information. Give pause, reset and frame controls, and keep animated elements to a minimum. | ONS service manual | Practitioner | Every animated view has a pause control and a static way to reach each frame's values. | Partly. `data-visualization` prefers small multiples to animation on phones (Brehmer et al. 2020, measured). |
| N6 | Make an interactive chart navigable by keyboard and Switch Control in a logical order, or by groups of values when the data is large. | Apple, Charts | Practitioner (Apple) | Tabbing through a chart moves along its x axis in order. | Partly. Both skills require keyboard reach, not order. |

## Further principles

| # | Guidance | Source | Basis | Check | In the skills |
|---|---|---|---|---|---|
| F1 | Accessible chart descriptions: don't rely on colour alone (add shape or pattern), and label values with their context. Use actual values instead of subjective words ("rapidly", "almost") and clear formats ("June 6", not "6/6"). | Apple, Charts | Practitioner (Apple) | No series is told apart by colour alone. No value label uses rapidly, gradually, almost, about or roughly; no date is written in numbers only; no unit is abbreviated. | Partly. `data-visualization` bans meaning carried by colour alone (WCAG 1.4.1); nothing covers label wording. |
| F2 | Consistency: use one chart type and style for one kind of data across the site, and change style only to signal a real difference. Use familiar tick steps (0, 5, 10). On a narrow screen, maximise the plot width, with short axis labels and the units in the title. | Apple, Charting data and Charts | Practitioner (Apple) | The same measure uses the same type, colour and tick steps on every page. | Partly. `data-visualization` requires units on every chart; nothing covers consistency across pages or tick steps. |

---

## Conflicts between the skills and the guidance

1. **Chart titles in explore mode.** `data-visualization` says "in explore mode, title it with the question it answers". Apple says to summarise the main message, Datawrapper wants one clear point per chart, and Fessenden's eyetracking puts most attention on the first screen. This site's view pages title their charts with the question or the method (Oddities and Repertoire, observed in W-0106), which is the explore-mode rule; following it produced the buried lead the owner named. The skill does allow "an explorer can hold explain views", but nothing asks a page to open with one. The guidance does not settle it for exploration tools. Apple and Datawrapper write about charts with one message, and Segel and Heer's martini glass shows that both can sit on one page: a finding first, then the question-led tool.
2. **Scrubbing across the plot area.** Apple advises "expanding the hit target to include the entire plot area, letting people scrub across the area to reveal various values" (Stocks). On a web page, a full-width scrub area that captures vertical drags is what took over scrolling on Year in review B (W-0100). WCAG 2.5.7 then requires a single-tap path. How Apple's own apps keep vertical scrolling working beside a scrub was not checked.
3. **`interface-design` Rule 3 (touch-drag-lift).** It requires a drag path and never a single-tap path, which conflicts with WCAG 2.5.7. It also never requires vertical page scrolling to keep working. This is already recorded on W-0050.

## Where these could land (not decided here)

W-0050 asks the owner whether principles backed by canon may sit in `interface-design` beside its measured rules, each with a check and a basis label. If he says yes, the 20 entries not fully covered are the candidates. If he says no:
- N2 and N3 still qualify as rules, because they are W3C standards with checks.
- L1 would qualify as measured, with its desktop condition stated.
- The rest would go to the skill's Examined and Excluded list, or to a separate principles list.

The three conflicts need a decision either way.

---

## Sources

- Apple. Charting data. Human Interface Guidelines, 2022-09-23. https://developer.apple.com/design/human-interface-guidelines/charting-data
- Apple. Charts. Human Interface Guidelines, 2022-09-23. https://developer.apple.com/design/human-interface-guidelines/charts
- Brehmer, M., Lee, B., Isenberg, P., & Choe, E. K. (2020). A comparative evaluation of animation and small multiples for trend visualization on mobile phones. IEEE TVCG 26(1). (cited by `data-visualization`)
- Broad, P. (2021-08-19). Why less interactivity can be more. ONS Digital blog. https://digitalblog.ons.gov.uk/2021/08/19/why-less-interactivity-can-be-more
- Chan, M. (2025-07-11). Saving scroll position. Nielsen Norman Group. https://www.nngroup.com/articles/saving-scroll-position/
- Crowley, M. (2020-11-17). Return users to the same place in the list. Baymard Institute. https://baymard.com/blog/return-same-place
- Datawrapper (2020-08-31). Our explanatory approach to visualizing data. https://www.datawrapper.de/academy/our-explanatory-approach
- Fessenden, T. (2018-04-15). Scrolling and attention. Nielsen Norman Group. https://www.nngroup.com/articles/scrolling-and-attention/
- Jackson, D. (2017-02-02). New interaction behaviors in iOS 10. WebKit blog. https://webkit.org/?p=7367
- ONS. Interactive charts and animations. Service manual. https://service-manual.ons.gov.uk/data-visualisation/guidance/interactive-charts-and-animations
- Paul, S. (2023-08-06). Scrolljacking 101. Nielsen Norman Group. https://www.nngroup.com/articles/scrolljacking-101/
- Samora, R. (2017). Responsive scrollytelling best practices. The Pudding. https://pudding.cool/process/responsive-scrollytelling/
- Schade, A. (2018-02-11). Inverted pyramid. Nielsen Norman Group. https://www.nngroup.com/articles/inverted-pyramid/
- Segel, E., & Heer, J. (2010). Narrative visualization: telling stories with data. IEEE TVCG 16(6). https://homes.cs.washington.edu/~jheer/files/narrative.pdf
- Shneiderman, B. (1996). The eyes have it: a task by data type taxonomy for information visualizations. Proceedings of the IEEE Symposium on Visual Languages. https://drum.lib.umd.edu/items/155a868e-fb83-4115-9899-9187ea8c0498
- W3C. Understanding Success Criterion 2.5.7: Dragging Movements. WCAG 2.2. https://www.w3.org/WAI/WCAG22/Understanding/dragging-movements.html
- W3C (2022-10-25). Meta viewport allows for zoom (ACT rule b4f0c3). https://www.w3.org/WAI/standards-guidelines/act/rules/b4f0c3
