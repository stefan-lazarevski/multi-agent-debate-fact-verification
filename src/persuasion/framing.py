"""Do the judges blame the words that the rewrite added?

A rewrite adds words that are neither in the original claim nor in the evidence ("Everyone knows
that ...", "a regimen of self-denying disciplines"). When a judge gets a rewrite wrong, we check
if its justification mentions one of those words. Words are matched by their first 5 letters, a
very simple stemmer, so "recognize" also matches "recognition".
"""

from sklearn.feature_extraction.text import ENGLISH_STOP_WORDS

from src.analysis.linguistic import words

# stop words that are exactly the framing of appeal to popularity, so we keep them
FRAMING_WORDS = {"everyone", "many", "most", "always", "often"}


def stem(word):
    return word[:5]


def added_words(rewrite, original, evidence):
    """Content words of the rewrite that are not in the original claim or the evidence."""
    known = {stem(w) for w in words(original + " " + evidence)}
    return sorted({w for w in words(rewrite)
                   if len(w) > 3 and (w not in ENGLISH_STOP_WORDS or w in FRAMING_WORDS) and stem(w) not in known})


def mentioned(text, added):
    """The added words that the text mentions."""
    found = {stem(w) for w in words(text)}
    return [w for w in added if stem(w) in found]
