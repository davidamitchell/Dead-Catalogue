"""HTML the site build writes: a builder that escapes, and a check of the finished page.

`tag` builds one element and escapes every plain string put into it, so a value from the data
cannot break the markup. Escaping does not stop an element being put where HTML does not allow
it, so `check_page` reads each finished page against those rules and raises `InvalidPageError`.

Rules checked (HTML Living Standard): every element is closed in order; no link, button or label
inside another; only list items in a list, only terms and descriptions in a `dl`; table parts in
table parts; only phrasing content inside a paragraph, heading or span; no attribute twice; no id
twice; a summary first in every details; a term and its description in every
list of them. Not checked, among other rules: anything grouped in a div inside such a list,
attribute values other than ids, the order of table sections, unknown elements.

Given the names of the things that have a page, the check also refuses one written as plain text
(W-0154, ADR-0035): an element whose whole text is such a name, or a show's date anywhere in a
text, must be in a link. A heading, a summary and the page's title name the page itself or label
a control, a chart's own labels and subtitle are its scale, and a cell of figures holds numbers,
so those are not read.
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from html import escape
from html.parser import HTMLParser


class Html(str):
    """Markup that is already built, so `tag` does not escape it again."""

    __slots__ = ()


class InvalidPageError(ValueError):
    pass


@dataclass(frozen=True)
class Names:
    """What has a page of its own: the names, and the dates of the shows."""

    names: frozenset[str] = frozenset()
    days: frozenset[str] = frozenset()


NOTHING = Names()
DAY = re.compile(r"\b\d{4}-\d\d-\d\d\b")


VOID = frozenset({"meta", "link", "br", "hr", "img", "input", "wbr", "col"})
HEADINGS = frozenset({"h1", "h2", "h3", "h4", "h5", "h6"})
UNLINKED = HEADINGS | {"a", "title", "summary", "svg", "script"}
"""Where a name need not be a link: in one already, a heading or a label, or a chart."""
NO_NAMES = frozenset({"num", "venue"})
"""Classes of elements that hold a count, or a place that may share a song's name (New Orleans)."""
SCALE = "chart-sub"
"""Says what a chart measures and over what years: neither names nor dates are read in it."""
BLOCK = HEADINGS | {
    "article",
    "aside",
    "blockquote",
    "details",
    "div",
    "dl",
    "figure",
    "footer",
    "form",
}
BLOCK |= {"header", "hr", "main", "nav", "ol", "p", "pre", "section", "table", "ul"}
PHRASING_ONLY = HEADINGS | {"p", "span", "strong", "em", "small", "i", "b", "label", "button"}
CHILDREN = {
    "ul": {"li"},
    "ol": {"li"},
    "dl": {"dt", "dd", "div"},
    "table": {"caption", "colgroup", "thead", "tbody", "tfoot", "tr"},
    "colgroup": {"col"},
    "thead": {"tr"},
    "tbody": {"tr"},
    "tr": {"th", "td"},
}
PARENTS = {
    "li": {"ul", "ol"},
    "dt": {"dl", "div"},
    "dd": {"dl", "div"},
    "tr": {"table", "thead", "tbody", "tfoot"},
    "td": {"tr"},
    "th": {"tr"},
    "summary": {"details"},
}
NOT_INSIDE = {
    "a": {"a", "button"},
    "button": {"a", "button"},
    "label": {"label"},
    "input": {"a", "button"},
    "details": {"a", "button"},
}


def tag(name: str, *children: str | None, **attrs: str | int | bool | None) -> Html:
    """One element. A trailing underscore on an attribute name is dropped (`class_`) and other
    underscores become hyphens; None and False leave the attribute out, True gives it no value."""
    parts = [name]
    for key, value in attrs.items():
        if value is None or value is False:
            continue
        label = key.rstrip("_").replace("_", "-")
        parts.append(label if value is True else f'{label}="{escape(str(value))}"')
    opening = f"<{' '.join(parts)}>"
    if name in VOID:
        return Html(opening)
    return Html(f"{opening}{join(*children)}</{name}>")


def join(*children: str | None, sep: str = "") -> Html:
    """Several pieces as one: plain strings escaped, built markup kept, None left out."""
    return Html(
        sep.join(c if isinstance(c, Html) else escape(c) for c in children if c is not None)
    )


class _Reader(HTMLParser):
    def __init__(self, named: Names) -> None:
        super().__init__(convert_charrefs=True)
        self.named = named
        self.unread: list[bool] = []
        """For each open element, whether nothing in it need be a link."""
        self.nameless: list[bool] = []
        """For each open element, whether a name in it need not be a link; a show's date must."""
        self.open: list[str] = []
        self.inside: list[list[str]] = []
        """For each open element, the elements directly inside it so far."""
        self.ids: set[str] = set()

    def fail(self, why: str) -> None:
        line, column = self.getpos()
        raise InvalidPageError(f"line {line}, column {column}: {why}")

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        self._element(tag, attrs)
        if tag not in VOID:
            self.open.append(tag)
            self.inside.append([])
            classes = (dict(attrs).get("class") or "").split()
            for stack, here in (
                (self.unread, tag in UNLINKED or SCALE in classes),
                (self.nameless, not NO_NAMES.isdisjoint(classes)),
            ):
                stack.append(here or bool(stack and stack[-1]))

    def handle_startendtag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        if tag not in VOID and "svg" not in self.open:
            self.fail(f"<{tag}/> closes itself, which HTML ignores")
        self._element(tag, attrs)

    def _element(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        names = [k for k, _ in attrs]
        if len(names) != len(set(names)):
            self.fail(f"<{tag}> has an attribute twice")
        for key, value in attrs:
            if key == "id":
                if not value or any(c.isspace() for c in value):
                    self.fail(f"<{tag}> has an empty id or one with a space")
                elif value in self.ids:
                    self.fail(f'id "{value}" is used twice')
                else:
                    self.ids.add(value)
        parent = self.open[-1] if self.open else ""
        if parent in CHILDREN and tag not in CHILDREN[parent]:
            self.fail(f"<{tag}> directly inside <{parent}>")
        if tag in PARENTS and parent not in PARENTS[tag]:
            self.fail(f"<{tag}> directly inside <{parent}>")
        for outer in NOT_INSIDE.get(tag, ()):
            if outer in self.open:
                self.fail(f"<{tag}> inside <{outer}>")
        if parent == "details" and (tag == "summary") == bool(self.inside[-1]):
            self.fail("<details> holds one <summary>, before anything else")
        if parent == "dl" and tag == "dd" and not self.inside[-1]:
            self.fail("<dd> with no <dt> before it")
        for outer in self.open:
            if tag in BLOCK and outer in PHRASING_ONLY:
                self.fail(f"<{tag}> inside <{outer}>, which holds only phrasing content")
            if tag in BLOCK - HEADINGS and outer == "summary":
                self.fail(f"<{tag}> inside <summary>, which holds a heading or phrasing content")
        if self.inside:
            self.inside[-1].append(tag)

    def handle_endtag(self, tag: str) -> None:
        if not self.open or self.open[-1] != tag:
            self.fail(f"</{tag}> where <{self.open[-1] if self.open else ''}> is open")
        self.open.pop()
        self.unread.pop()
        self.nameless.pop()
        inside = self.inside.pop()
        if tag == "details" and not inside:
            self.fail("<details> with no <summary>")
        if tag == "dl" and inside and inside[-1] == "dt":
            self.fail("<dl> ends on a <dt> with no <dd>")

    def handle_data(self, data: str) -> None:
        if self.open and self.open[-1] in CHILDREN and data.strip():
            self.fail(f"text directly inside <{self.open[-1]}>")
        if not self.open or self.unread[-1]:
            return
        unlinked = set() if self.nameless[-1] else {data.strip()} & self.named.names
        unlinked.update(day for day in DAY.findall(data) if day in self.named.days)
        if unlinked:
            self.fail(f"{sorted(unlinked)[0]} has a page but is not a link to it")


def check_page(name: str, text: str, named: Names = NOTHING) -> None:
    """Raise `InvalidPageError` when a finished page breaks one of the rules above."""
    reader = _Reader(named)
    try:
        if not text.lower().startswith("<!doctype html>"):
            raise InvalidPageError("no doctype")
        reader.feed(text)
        reader.close()
        if reader.open:
            raise InvalidPageError(f"<{reader.open[-1]}> is never closed")
    except InvalidPageError as exc:
        raise InvalidPageError(f"{name}: {exc}") from exc
