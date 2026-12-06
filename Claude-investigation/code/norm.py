import re, unicodedata


def norm(t):
    t = unicodedata.normalize("NFKD", t or "").encode("ascii", "ignore").decode()
    t = t.lower()
    t = re.sub(r"\[[^\]]*\]", " ", t)  # timings / bracket notes
    t = re.sub(r"\([^)]*\)", " ", t)  # parenthetical notes
    t = re.sub(r"(->|>|-\s*$|\*+|#|%|\+|@|\^|~|\$)", " ", t)
    t = t.replace("&", " and ")
    t = re.sub(r"[^a-z0-9 ]", "", t)  # drop punctuation incl apostrophes
    t = re.sub(r"\b(the|a|an)\b", " ", t)
    t = re.sub(r"\s+", " ", t).strip()
    return t
