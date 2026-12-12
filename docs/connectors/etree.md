# Connector: etree

**Status:** blocked (W-0008), and out of scope (owner, 2026-12-11). **Describes:** recordings. **Trust:** lower, uploader-typed.

## Access

- The home page returns a Cloudflare Turnstile verification page, so scripts cannot read it. A challenge page is a stop, not something to get past.
- robots.txt allows `*` with `Content-Signal: search=yes,ai-train=no,use=reference` and disallows named AI crawlers.
- Rate-limit headers: none seen.

Nothing else is known until a permitted route exists.
