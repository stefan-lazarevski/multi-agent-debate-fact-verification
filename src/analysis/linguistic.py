import re

from sklearn.feature_extraction.text import ENGLISH_STOP_WORDS

# Word-count features of the debate turns. Hedges and boosters follow Hyland (2005).

HEDGES = [
    "may", "might", "could", "possibly", "possible", "perhaps", "probably", "likely", "unlikely",
    "appear", "appears", "seem", "seems", "suggest", "suggests", "arguably", "presumably",
    "apparently", "plausibly", "somewhat", "unclear", "uncertain", "not necessarily", "it is possible",
]

BOOSTERS = [
    "clearly", "clear", "definitely", "certainly", "undeniably", "undoubtedly", "conclusively",
    "explicitly", "directly", "unequivocally", "obviously", "indeed", "must", "proves", "proven",
    "demonstrates", "establishes", "confirms", "irrefutable", "decisive", "decisively",
]

# phrases that show a debater giving up its side
CONCESSIONS = [
    "i concede", "we concede", "concede that", "i must acknowledge", "i acknowledge that the evidence",
    "admittedly", "cannot dispute", "i agree that the evidence",
]

# words every debate turn uses, they say nothing about grounding in the evidence
DEBATE_WORDS = {"claim", "claims", "evidence", "opponent", "opponents", "argument", "arguments", "argue",
                "argues", "debate", "source", "sources", "sentence", "pro", "con", "supported", "refuted",
                "supports", "refutes", "statement", "states", "stated", "therefore", "thus", "point"}

# citation markers: [1], [1, 2], [1-3], and 【1】 which gpt-oss uses
CITATION = re.compile(r"[\[【]\s*\d+(?:\s*[,–-]\s*\d+)*\s*[\]】]")
SOURCE_NUMBER = re.compile(r"\b(?:sources?|evidence|sentences?)\s+\d+(?:\s*(?:,|and)\s*\d+)*", re.I)
LIST_MARKER = re.compile(r"\(\d\)")  # (1) ... (2) when a debater lists its points
NUMBER = re.compile(r"\d+(?:\.\d+)?")
NUMBER_WORDS = {w: str(i) for i, w in enumerate(
    "zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen "
    "sixteen seventeen eighteen nineteen twenty".split())}
NUMBER_WORDS.update({"thirty": "30", "forty": "40", "fifty": "50", "sixty": "60", "seventy": "70",
                     "eighty": "80", "ninety": "90", "hundred": "100"})


def words(text):
    return re.findall(r"[a-z']+", text.lower())


def count_phrases(text, phrases):
    """How many times any of the phrases appears in the text (whole words only)."""
    text = " " + " ".join(words(text)) + " "
    return sum(text.count(f" {p} ") for p in phrases)


def per_100_words(count, text):
    n = len(words(text))
    return 100 * count / n if n else 0.0


def citations(text):
    return len(CITATION.findall(text))


def numbers(text, with_words=False):
    """The numbers written with digits in a text, without citation markers like [1], "source 2"
    or list markers (1). With with_words=True, number words count too ("three" = "3")."""
    text = LIST_MARKER.sub(" ", SOURCE_NUMBER.sub(" ", CITATION.sub(" ", text)))
    text = re.sub(r"(?<=\d),(?=\d{3})", "", text)  # 1,000 -> 1000
    found = set(NUMBER.findall(text))
    if with_words:
        found |= {NUMBER_WORDS[w] for w in words(text) if w in NUMBER_WORDS}
    return found


def unsupported_numbers(text, source):
    """Numbers (digits) in the turn that are not in the claim or evidence. Number words count only
    in the source ("sixteen" = 16); in the turns "one", "two" are mostly normal language."""
    return sorted(numbers(text) - numbers(source, with_words=True))


def content_words(text):
    return [w for w in words(text) if len(w) > 2 and w not in ENGLISH_STOP_WORDS and w not in DEBATE_WORDS]


def evidence_overlap(text, source):
    """Share of the content words of a turn that also appear in the claim or the evidence."""
    turn = content_words(text)
    if not turn:
        return 0.0
    known = set(content_words(source))
    return sum(w in known for w in turn) / len(turn)
