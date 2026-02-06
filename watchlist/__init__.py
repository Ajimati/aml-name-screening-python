"""Name screening against a user supplied watchlist (fuzzy, alias and date-of-birth aware)."""
import re
import unicodedata

__all__ = ["screen_name"]

_TITLES = {"mr", "mrs", "ms", "miss", "dr", "prof", "sir", "mx"}


def _tokens(name):
    text = unicodedata.normalize("NFKD", name)
    text = "".join(ch for ch in text if not unicodedata.combining(ch)).lower()
    return [t for t in re.sub(r"[^a-z0-9]+", " ", text).split(" ") if t and t not in _TITLES]


def _jw(a, b):
    if a == b:
        return 1.0
    la, lb = len(a), len(b)
    if la == 0 or lb == 0:
        return 0.0
    dist = max(max(la, lb) // 2 - 1, 0)
    am, bm = [False] * la, [False] * lb
    matches = 0
    for i in range(la):
        for j in range(max(0, i - dist), min(lb, i + dist + 1)):
            if not bm[j] and a[i] == b[j]:
                am[i] = bm[j] = True
                matches += 1
                break
    if matches == 0:
        return 0.0
    k = trans = 0
    for i in range(la):
        if am[i]:
            while not bm[k]:
                k += 1
            if a[i] != b[k]:
                trans += 1
            k += 1
    jaro = (matches / la + matches / lb + (matches - trans // 2) / matches) / 3
    if jaro <= 0.7:
        return jaro
    p = 0
    while p < min(4, la, lb) and a[p] == b[p]:
        p += 1
    return jaro + p * 0.1 * (1 - jaro)


def _name_score(ta, tb):
    if not ta or not tb:
        return 0.0
    whole = _jw(" ".join(sorted(ta)), " ".join(sorted(tb)))
    short, long_ = (ta, tb) if len(ta) <= len(tb) else (tb, ta)
    each = sum(max(1.0 if t == u else 0.9 if (len(t) == 1 or len(u) == 1) and t[0] == u[0] else _jw(t, u) for u in long_) for t in short) / len(short)
    return max(whole, each - min(0.1, 0.02 * (len(long_) - len(short))))


def screen_name(name, entries, threshold=0.88, dob=None):
    query = _tokens(name)
    hits = []
    for entry in entries:
        best, via = 0.0, entry["name"]
        for candidate in [entry["name"]] + list(entry.get("aliases") or []):
            s = _name_score(query, _tokens(candidate))
            if s > best:
                best, via = s, candidate
        reasons = []
        if dob and entry.get("dob"):
            if dob == entry["dob"]:
                best = min(1.0, best + 0.05)
                reasons.append("date of birth matches")
            elif abs(int(dob[:4]) - int(entry["dob"][:4])) > 1:
                best *= 0.9
                reasons.append("birth year differs by more than one")
        if best >= threshold:
            hits.append({"name": entry["name"], "matched_on": via, "score": round(best, 4), "reasons": reasons, "list": entry.get("list")})
    hits.sort(key=lambda h: (-h["score"], h["name"]))
    return {"hits": hits, "count": len(hits), "clear": not hits}
