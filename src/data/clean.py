import re

# The text in the FEVER wikipedia dump is tokenized, for example:
#   "Nikolaj Coster-Waldau -LRB- born 27 July 1970 -RRB- is a Danish actor ."
# The functions here turn it back into normal text:
#   "Nikolaj Coster-Waldau (born 27 July 1970) is a Danish actor."

TOKENS = {
    "-LRB-": "(",
    "-RRB-": ")",
    "-LSB-": "[",
    "-RSB-": "]",
    "-LCB-": "{",
    "-RCB-": "}",
    "-COLON-": ":",
}

# (regex, replacement), the order matters
RULES = [
    (r"``\s*", '"'),                                  # `` text ''  ->  "text"
    (r"\s*''", '"'),
    (r"`\s*([^`']*?)\s*'", r"'\1'"),                  # ` text '  ->  'text'
    (r"`\s*", "'"),
    (r"(?<=s)\s+'(?=\s)", "'"),                       # Barons ' War  ->  Barons' War
    (r"(?<=\w)\s*--\s*(?=\w)", "–"),             # 1918 -- 1939  ->  1918–1939 (en dash)
    (r"([(\[{])\s+", r"\1"),                          # ( born  ->  (born
    (r"\s+([)\]}])", r"\1"),                          # 1970 )  ->  1970)
    (r"\s+([.,;:!?%])", r"\1"),                       # actor .  ->  actor.
    (r"\s+('s|'S|'re|'ve|'ll|'d|'m|n't)\b", r"\1"),   # John 's  ->  John's,  does n't  ->  doesn't
    (r"([$£€])\s+(?=\d)", r"\1"),                     # $ 83  ->  $83
    (r"\s+", " "),
]


def clean_text(text):
    for token, char in TOKENS.items():
        text = text.replace(token, char)
    for pattern, replacement in RULES:
        text = re.sub(pattern, replacement, text)
    # remove the spaces inside double quotes: " hello "  ->  "hello"
    text = re.sub(r'"\s*(.*?)\s*"', r'"\1"', text)
    return text.strip()


def clean_title(page_id):
    # Savages_-LRB-2012_film-RRB-  ->  Savages (2012 film)
    return clean_text(page_id.replace("_", " "))
