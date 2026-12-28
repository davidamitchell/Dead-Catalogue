---
title: "ADR-0035: A name that has a page is a link to it"
status: "Proposed"
date: "2026-12-28"
authors: "David Mitchell"
tags: ["architecture", "decision"]
supersedes: ""
superseded_by: ""
---

## Status

Proposed 2026-12-28 with W-0154 and W-0155. Extends ADR-0032 and ADR-0034, which gave the names their pages.

## Context

Songs, shows, musicians, states, months, seasons, years, weekdays and measures all have addresses. Most of the site still printed their names as plain text, and moved between them with scripts on buttons and table rows, which cannot be opened in a new tab, shared, followed by a reader or found by a screen reader's list of links.

## Decision

1. **A name that has a page is a link to it**, wherever it appears. A date links to its show, a year to Year in review, a weekday to Weekdays, a measure to the glossary.
2. **What stays text**, one rule each: a page's own heading; the label of a control or closed box; a chart's scale, axis and subtitle, and the range of years a page or figure covers (1965 to 1995); a name inside a chart that is read by press and hold, because the mark is smaller than a finger; a venue, which has no page yet.
3. **Showing a thing on the same page is also a link**, because the view has an address for it: `?song=` on Repertoire, Song walker and Slots, `?day=` on Weekdays, `#date` on Oddities, Runs and One show, `#year` on Year in review. On Repertoire, Song walker, Slots, Weekdays, Oddities and Runs a plain tap changes the view in place and rewrites the address without a history entry, so Back still leaves the page in one press (W-0102). The shown thing's heading links to its own page.
4. **Previous and next are links in words.** "‹ Previous show" and "Next show ›", each with the date it goes to, carry `rel="prev"` and `rel="next"`; the same control serves years. It sits directly under the page's heading. Paging through a list on one page looks the same, but stays above the list it pages and stays a button, because its pages have no address. At either end the control stays, reads "None" and does nothing.
5. **The build checks what it writes.** `check_page` (`src/markup.py`) fails when an element's whole text is the name of something with a page, or when a show's date appears in any text, outside a link and outside the exceptions in 2. There is no list of pages or names let through.
6. `docs/data/links.json` holds the addresses, and `docs/js/links.js` is the one place view scripts make links from.

Rejected: matching every name inside running text (song titles such as "Truckin'" and "Dark Star" fit, but "Deal", "Friend" and "May" are ordinary words, so the check would need exceptions); linking by script after a page is drawn (the author of the text knows what it names; a script has to guess).

## Consequences

- The build cannot check the view pages, whose text is written in the browser. That needs the browser tests of W-0135, until each page is built complete (ADR-0036).
- A name inside a longer sentence is caught only when it is a date.
- Each view page fetches one more small file before it draws.
