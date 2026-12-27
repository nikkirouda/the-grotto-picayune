"""Make the Type Case puzzles (site/play/typecase.json): one seven-letter tray per day for 400 days.

    python3 build/make_typecase.py /path/to/enable1.txt     (needs: pip install wordfreq)

Reworked 2026-12-10 (Captain's word: too many real words refused as "uncommon", and too many answers to win):
- "words" is the day's list a reader is scored against: common words (wordfreq zipf >= 3.0) plus the plain
  inflections of common words (-s, -es, -ed, -ing, -er, -ers, -ly) that turn up in print at all
  (zipf >= 1.5) -- "tinting" counts because "tint" does.
- "more" is every other real word in the public-domain ENABLE list. The page accepts and scores these too;
  they lift the score but aren't needed for the win.
- Trays are chosen from letter sets that make only 14 to 28 list words, so a day is a sitting, not a siege.
Deterministic: the same inputs give the same file. Run by hand when a fresh year is wanted.
"""
import json, os, random, sys
from wordfreq import zipf_frequency as z

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
# Rude words. Blocked as whole words and their plain inflections only -- the old rule blocked any word that merely
# CONTAINED one, which threw out grape and drape (rape), canal (anal), parse (arse), scrap (crap), spice (spic)...
# (Captain, 2026-12-27). The few in HARD are blocked wherever they appear.
RUDE = {"anal","anus","arse","bitch","boob","cock","coon","crap","cunt","damn","dick","dildo","dyke","fag","fuck","homo","jism","kike","nazi","negro","nigga","piss","porn","pube","rape","scat","sexed","shit","slut","smut","spic","tits","turd","twat","wank","whore","titty","titties","raping","rapist","raper","rapers","rapists"}
HARD = ("fuck","shit","cunt","nigg","whore","bitch","wank","twat","dildo","jism","fagg","fagot","crapp","boobi","anall","anali")
SUF = ("", "s", "es", "ed", "d", "ing", "y", "ier", "iest", "er", "ers", "ish", "o", "os")
def rude(w): return any(h in w for h in HARD) or any(w == r + s for r in RUDE for s in SUF)
# Mostly people's names, though ENABLE lists them: accepted as "more", never needed for the win.
NAMES = set("abigail anna barb beth billie bobby bree brit britt burke carlin cate colly cory delly devon donna dory eddy gill glen jenny kerry laura leone linn lulu madonna maria maud mina moira nancy nellie nelly otto parker perry rhea tammy terry tiffany toby tommy tony tori tory tyne vita wynn".split())
words = [w.strip().lower() for w in open(sys.argv[1]) if w.strip().isalpha()]
lex = set(words)
words = [w for w in words if len(w) >= 4 and len(set(w)) <= 7]   # rude words stay in: accepted as "more", never on the list
freq = {w: z(w, "en") for w in words}
zz = lambda w: freq[w] if w in freq else z(w, "en")

def bases(w):
    """Possible stems of an inflected word: tinting -> tint, ridding -> rid, baked -> bake, cities -> city."""
    out = []
    for suf in ("ings", "ing", "ers", "er", "ed", "es", "s", "ly"):
        if w.endswith(suf) and len(w) - len(suf) >= 3:
            b = w[: -len(suf)]
            out += [b, b + "e"]
            if len(b) >= 2 and b[-1] == b[-2]: out.append(b[:-1])          # ridd-ing -> rid
            if b.endswith("i"): out.append(b[:-1] + "y")                   # citi-es -> city
    return [b for b in out if b in lex]

def common(w):
    return zz(w) >= 3.0 or (zz(w) >= 1.5 and any(zz(b) >= 3.5 for b in bases(w)))

ok = {w for w in words if common(w) and w not in NAMES and not rude(w)}
seeds = sorted({"".join(sorted(set(w))) for w in ok if len(set(w)) == 7 and "s" not in w and zz(w) >= 3.0})
rng = random.Random(20261210); rng.shuffle(seeds)
out, used_sets = [], set()
for letters in seeds:
    if len(out) >= 400: break
    ls = set(letters)
    fits = [w for w in words if set(w) <= ls]
    keys = list(letters); rng.shuffle(keys)
    for key in keys:
        ans = sorted(w for w in fits if key in w and w in ok)
        full = [w for w in ans if set(w) == ls]
        if 14 <= len(ans) <= 28 and full and letters not in used_sets:
            used_sets.add(letters)
            more = sorted(w for w in fits if key in w and w not in ok)
            out.append({"key": key, "letters": "".join(c for c in letters if c != key), "words": ans, "more": more})
            break
json.dump({"start": "2026-12-10", "puzzles": out}, open(os.path.join(ROOT, "site", "play", "typecase.json"), "w"), separators=(",", ":"))
n = [len(p["words"]) for p in out]
print(len(out), "puzzles; list words per puzzle", min(n), "to", max(n), "median", sorted(n)[len(n) // 2])
