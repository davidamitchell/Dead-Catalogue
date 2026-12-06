"""Canonical song mapping. Reference vocabulary = DL (gdshowsdb SongRef names, normalized).
Every decision class is logged by map_title() returning (canonical_id, method)."""

import re, difflib, functools
from norm import norm

NONSONG_EXACT = {
    "drums",
    "space",
    "jam",
    "feedback",
    "tuning",
    "crowd",
    "intro",
    "introduction",
    "banter",
    "stage banter",
    "noodling",
    "encore break",
    "dead air",
    "tune up",
    "soundcheck",
    "fade out",
    "fade in",
    "outro",
    "audience",
    "applause",
    "instrumental",
    "encore",
    "set 1",
    "set 2",
    "talking",
    "stage talk",
    "stage chatter",
    "technical difficulties",
    "fireworks",
    "happy new year",
    "nye countdown",
    "new years countdown",
    "midnight countdown",
    "rhythm devils",
    "beam",
    "drumz",
    "drum",
    "dru ms",
    "sp ace",
    "spacejam",
    "gset",
    "more drums",
    "more space",
    "drums and bass",
    "electronic percussion",
    "percussion space",
    "beam space",
    "seastones",
    "phil and ned",
    "phil and ned lagin seastones",
    "fm broadcast",
    "part 1",
    "and",
    "fade",
    "fade in track",
    "fade out track",
    "jam without jerry",
    "phil",
    "jerry",
    "bob star",
    "help",
    "rider",
    "china",
    "iko",
    "samson",
    "halfstep",
    "eyes",
    "roses",
    "playin",
    "set break",
    "nonimprovisation",
    "happiness is drumming",
    "unknown",
    "untitled",
    "blues jam",
    "beautiful jam",
    "mountain jam",
    "slow blues",
    "spacey jam",
    "space jam",
    "jam space",
    "drumsspace",
    "tuning jam",
    "drums continued",
    "instrumental jam",
    "take step back",
    "step back",
    "break",
    "call",
    "we want phil",
    "crown",
    "drums space",
    "tuneup",
    "tunig",
    "instrument change",
}
NONSONG_RE = re.compile(
    r"(^|\s)(tuning|tunning|tunng|crowd|banter|announcement|announcements|intro|introduction|rap|raps|chant|"
    r"countdown|soundcheck|rehearsal|tease|noodl\w*|chatter|filler|silence|tape flip|dead air|applause|"
    r"unidentified\w*|unknown|\d+ songs|interview|speech|remarks|joke|story|power)(\s|$)"
)
# named jams retained as songs (decision log D3)
NAMED_JAMS = {"spanish jam", "mind left body jam"}

# manual alias table: normalized variant -> normalized DL reference title (decision log D1)
ALIAS = {
    "playin in band": "playing in band",
    "playing in band reprise": "playing in band",
    "playin reprise": "playing in band",
    "playin in band reprise": "playing in band",
    "playing reprise": "playing in band",
    "new minglewood blues": "minglewood blues",
    "minglewood": "minglewood blues",
    "new new minglewood blues": "minglewood blues",
    "all new minglewood blues": "minglewood blues",
    "turn on your love light": "turn on your lovelight",
    "lovelight": "turn on your lovelight",
    "women are smarter": "man smart",
    "man smartwoman smarter": "man smart",
    "man smart woman smarter": "man smart",
    "man smart women smarter": "man smart",
    "woman are smarter": "man smart",
    "women r smarter": "man smart",
    "men smart": "man smart",
    "woman smarter": "man smart",
    "st stephen": "saint stephen",
    "jack roe": "jackaroe",
    "touch of gray": "touch of grey",
    "masterpiece": "when i paint my masterpiece",
    "baby blue": "its all over now baby blue",
    "memphis blues": "stuck inside of mobile with memphis blues again",
    "memphis blues again": "stuck inside of mobile with memphis blues again",
    "stuck inside of mobile": "stuck inside of mobile with memphis blues again",
    "corinna": "corrina",
    "corina": "corrina",
    "terrapin": "terrapin station",
    "aiko aiko": "iko iko",
    "ikoiko": "iko iko",
    "aikoaiko": "iko iko",
    "aiko": "iko iko",
    "long way to go home": "way to go home",
    "way to go": "way to go home",
    "tom thumbs blues": "just like tom thumbs blues",
    "tom thumb blues": "just like tom thumbs blues",
    "just like tom thumb blues": "just like tom thumbs blues",
    "mighty quinn": "quinn eskimo",
    "might quinn": "quinn eskimo",
    "wrs prelude": "weather report suite",
    "wrs part 1": "weather report suite",
    "weather report suite prelude": "weather report suite",
    "weather report suite part 1": "weather report suite",
    "weather report suite part one": "weather report suite",
    "weather report suite part i": "weather report suite",
    "weather report prelude": "weather report suite",
    "keep your day job": "day job",
    "keep you day job": "day job",
    "queen jane": "queen jane approximately",
    "queen jane approx": "queen jane approximately",
    "we can run but we cant hide": "we can run",
    "goin down road": "goin down road feelin bad",
    "going down road": "goin down road feelin bad",
    "gdtrfb": "goin down road feelin bad",
    "all over now": "its all over now",
    "in midnight hour": "midnight hour",
    "peggy o": "peggyo",
    "fennario": "peggyo",
    "we bid you goodnight": "and we bid you good night",
    "and we bid you goodnight": "and we bid you good night",
    "we bid you good night": "and we bid you good night",
    "watchtower": "all along watchtower",
    "rosalie mcfall": "rosa lee mcfall",
    "king bee": "im king bee",
    "greatest story": "greatest story ever told",
    "biodtl": "beat it on down line",
    "this could be last time": "last time",
    "its sin": "i know its sin",
    "aint no lie": "oh babe it aint no lie",
    "babe it aint no lie": "oh babe it aint no lie",
    "little light": "just little light",
    "saturday night": "one more saturday night",
    "china cat": "china cat sunflower",
    "been all around this world": "ive been all around this world",
    "all around this world": "ive been all around this world",
    "bobby mcgee": "me and bobby mcgee",
    "mathilda": "matilda",
    "stranger": "feel like stranger",
    "silver threads": "silver threads and golden needles",
    "hand jive": "willie and hand jive",
    "aint superstitious": "i aint superstitious",
    "estimated": "estimated prophet",
    "mexicali": "mexicali blues",
    "miracle": "i need miracle",
    "fire": "fire on mountain",
    "scarlet": "scarlet begonias",
    "fotd": "friend of devil",
    "take you home": "i will take you home",
    "tleo": "they love each other",
    "nfa": "not fade away",
    "nfa reprise": "not fade away",
    "not fade away reprise": "not fade away",
    "ikyr": "i know you rider",
    "omsn": "one more saturday night",
    "ujb": "uncle johns band",
    "sotm": "standing on moon",
    "bt wind": "black throated wind",
    "ll rain": "looks like rain",
    "l l rain": "looks like rain",
    "red rooster": "little red rooster",
    "rooster": "little red rooster",
    "lil red rooster": "little red rooster",
    "schoolgirl": "good morning little schoolgirl",
    "lucy in sky": "lucy in sky with diamonds",
    "heavens door": "knockin on heavens door",
    "dont ease": "dont ease me in",
    "push comes to shove": "when push comes to shove",
    "second that emotion": "i second that emotion",
    "cryptical": "cryptical envelopment",
    "cryptical reprise": "cryptical envelopment",
    "promised": "promised land",
    "shakedown": "shakedown street",
    "shakedown st": "shakedown street",
    "franklins": "franklins tower",
    "cumberland": "cumberland blues",
    "west la": "west la fadeaway",
    "top of world": "sitting on top of world",
    "it takes train to cry": "it takes lot to laugh it takes train to cry",
    "maybe you know how i feel": "maybe you know",
    "hey jude finale": "hey jude",
    "hey jude reprise": "hey jude",
    "hey jude refrain": "hey jude",
    "sunshine daydream": "sugar magnolia",
    "sugar mag": "sugar magnolia",
    "dark star reprise": "dark star",
    "uncle johns band reprise": "uncle johns band",
    "ramblin rose": "ramble on rose",
    "ramble on": "ramble on rose",
    "mississippi 12 step": "mississippi half step",
    "heart of mine": "from heart of me",
    "deep elem": "deep elem blues",
    "rainy day woman": "rainy day women 12 and 35",
    "workingmans blues": "workin man blues",
    "it hurts me too": "hurts me too",
    "walk me out in morning dew": "morning dew",
    "help is on way": "help on way",
    "slipnot": "slipknot",
    "darkstar": "dark star",
    "samson and deliah": "samson and delilah",
    "pride of cucamonga": "pride of cucamonga",
    "olin arageed": "ollin arageed",
    "ollin arrageed": "ollin arageed",
    "other one": "other one",
    "thats it for other one": "other one",
    "candy man": "candyman",
    "its mans mans mans world": "its mans world",
    "not fade away chant": "not fade away",
    # C3 audit additions
    "row jimmy row": "row jimmy",
    "mister charlie": "mr charlie",
    "deep elementary blues": "deep elem blues",
    "big rr blues": "big railroad blues",
    "big rxr blues": "big railroad blues",
    "love each other": "they love each other",
    "honky tonk woman": "honky tonk women",
    "honkytonk woman": "honky tonk women",
    "seasons": "seasons of my heart",
    "slow train coming": "slow train",
    "slow train comin": "slow train",
    "highway 61": "highway 61 revisited",
    "times they are changin": "times they are achangin",
    "frankie lee and judas priest": "ballad of frankie lee and judas priest",
    "dead man": "dead man dead man",
    "finiculi finicula": "funiculi funicula",
}
# DL titles that are themselves variants/non-songs (decision log D2)
DL_FIX = {
    "15 songs": None,
    "16 songs": None,
    "17 songs": None,
    "18 songs": None,
    "19 songs": None,
    "14 songs": None,
    "heaven help jam": None,
    "nobodys jam": None,
    "sunshine daydream": "sugar magnolia",
}


class Canon:
    def __init__(self, dl_vocab):
        self.vocab = sorted(set(dl_vocab))
        self.log = {}

    @functools.lru_cache(maxsize=None)
    def map(self, raw):
        n = norm(re.sub(r"^\s*(e|encore)\s*[:\-]\s*", "", raw or "", flags=re.I))
        n = re.sub(
            r"^(encore|e)\s+(?=\S)", lambda m: "" if m.group(1) == "encore" else m.group(0), n
        )
        res = self._map(n)
        self.log[raw] = (n,) + res
        return res

    def _map(self, n):
        if not n:
            return (None, "empty")
        if n in DL_FIX:
            return (DL_FIX[n], "dl_fix")
        if n in NAMED_JAMS:
            return (n, "named_jam")
        if n in NONSONG_EXACT:
            return (None, "nonsong")
        if n in ALIAS:
            return (ALIAS[n], "alias")
        if n in self.vocab:
            return (n, "exact")
        if NONSONG_RE.search(n):
            return (None, "nonsong")
        # reprise -> same song
        m = re.match(r"(.*?)\s+(reprise|refrain|finale)$", n)
        if m:
            r = self._map(m.group(1))
            if r[0]:
                return (r[0], "reprise")
        # "<song> jam" -> unnamed jam, non-song (D3)
        if n.endswith(" jam"):
            return (None, "song_jam_nonsong")
        if n.startswith("mississippi"):
            return ("mississippi half step", "prefix_rule")
        if len(n) >= 6:
            c = difflib.get_close_matches(n, self.vocab, 1, 0.88)
            if c:
                return (c[0], "fuzzy")
        # leading 'e' glued encore marker (CMU 'E:Song' -> 'esong')
        if n.startswith("e") and n[1:] in self.vocab:
            return (n[1:], "encore_glued")
        return (n, "unmapped")


ALT_SPLIT = {  # sensitivity: alternative merge/split decisions (7.5)
    "sunshine daydream": "sunshine daydream",
}
SPLIT_RE = re.compile(r"\s*(?:-+>|>|/)\s*|\s+-\s+")


def split_raw(t):
    """Split combined track titles (mostly archive.org) into items; returns list of strings.
    Parenthetical content is protected from splitting."""
    t = t or ""
    prot = re.sub(r"\([^)]*\)", lambda m: m.group(0).replace("/", "\x00").replace(">", "\x01"), t)
    parts = [p.replace("\x00", "/").replace("\x01", ">") for p in SPLIT_RE.split(prot)]
    trailing_seg = bool(re.search(r"(-+>|>)\s*$", t))
    parts = [p for p in parts if p.strip()]
    return parts, trailing_seg
