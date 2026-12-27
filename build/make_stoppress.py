"""Make the Stop Press word lists (site/play/stoppress.json): daily five-letter answers and every allowed guess.

    python3 build/make_stoppress.py /path/to/enable1.txt     (needs: pip install wordfreq)

Answers are common words (no plain plurals or -ed forms, never a rude word); guesses are every five-letter word in
ENABLE, rude ones included (Captain, 2026-12-27: a guess is just a word).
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
five = sorted({w.strip().lower() for w in open(sys.argv[1]) if len(w.strip()) == 5 and w.strip().isalpha()})
allset = set(five)
ok = lambda w: not rude(w)
answers = [w for w in five if ok(w) and z(w, "en") >= 3.7]
four = {w.strip().lower() for w in open(sys.argv[1]) if len(w.strip()) in (3, 4)}
answers = [w for w in answers if not (w.endswith("s") and not w.endswith("ss") and w[:-1] in four) and not (w.endswith("ed") and (w[:-2] in four or w[:-1] in four))]
random.Random(1128).shuffle(answers)
json.dump({"start": "2026-11-28", "answers": answers, "guesses": "".join(five)},
          open(os.path.join(ROOT, "site", "play", "stoppress.json"), "w"), separators=(",", ":"))
print(len(answers), "answers;", len(five), "guesses; first five:", answers[:5])
