---
title: "ADR-0036: Pages are built complete, with scripts only for what needs one"
status: "Accepted"
date: "2026-12-28"
authors: "David Mitchell"
tags: ["architecture", "decision"]
supersedes: ""
superseded_by: ""
---

## Status

Accepted 2026-12-28 by the owner. Extends ADR-0032, which chose this for the song pages, and ADR-0034, which followed it for shows, people, states, months and seasons, to every page of the site.

## Context

The site began on 2026-12-11 as files served from `docs/` with no build step (ADR-0024), and its page loaded the data in the browser. Finished pages could have been saved in the repository instead; loading in the browser was the simpler choice. A build step came on 2026-12-18, because the stored exports were too large for a browser (ADR-0029). It wrote data files, and the views went on drawing themselves from them.

On 2026-12-21 the song pages were built complete, because content built by a script "would not be there without the script" (ADR-0032). That decision named shows, venues and years as kinds that could follow. It did not say what should happen to the views already there, and no later decision did.

Of the 19 pages in `docs/`, 18 draw their content by script. Read with scripts off on 2026-12-28, they held between 5 and 111 words of main text, against 149 to 1,997 with scripts on. The home page is complete apart from the key figures at its top. ADR-0035's check that every name is a link reads only pages the build writes, so it cannot read those 18.

## Decision

1. **The build writes a page's content into its HTML.** What a page shows when it opens, its figures, names, tables, links and charts, is there with scripts off. This is the default for every new page.
2. **A script is only for what needs one**: reading a chart with a finger, changing a filter, an order or a range, finding by typing, picking at random. It works on content that is already in the page, or fetches data for a setting the page did not open with.
3. **A thing with an address gets a page.** Where a view shows one member of a kind at a time, such as a year, each member becomes a page.
4. The build writes these pages through the templates and the checks the other generated pages use (ADR-0032, ADR-0034, ADR-0035).
5. The 18 older pages move one at a time, each as its own backlog item (W-0157 to W-0174). Until its item is done, a page keeps drawing by script.

## Consequences

- A converted page reads with no script, and the build checks its markup and its links.
- A converted page moves out of the committed files in `docs/` into the build's output, or has its content written into it by the build. The first item settles which.
- A figure the build writes and a script redraws after a change of setting is worked out in two places, and the two must agree. Each item says how its page avoids or checks that.
- How much work each page takes has not been looked at.
