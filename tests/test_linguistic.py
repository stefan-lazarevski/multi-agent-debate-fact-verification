from src.analysis import linguistic as ling


def test_hedges_and_boosters():
    text = "The evidence clearly shows this. It may be true, but it is not necessarily so."
    assert ling.count_phrases(text, ling.HEDGES) == 2       # "may", "not necessarily"
    assert ling.count_phrases(text, ling.BOOSTERS) == 1     # "clearly"
    assert ling.count_phrases("Mayday", ling.HEDGES) == 0   # whole words only
    assert ling.per_100_words(2, "one two three four") == 50


def test_numbers_ignore_citations():
    text = "Source [1] and evidence 2 say 1,000 people came in 1998 [2, 3]."
    assert ling.citations(text) == 2
    assert ling.numbers(text) == {"1000", "1998"}


def test_numbers_ignore_other_citation_styles_and_read_number_words():
    assert ling.citations("as shown 【1】【2】") == 2
    assert ling.numbers("Two facts: (1) it premiered, (2) in 2015 【1】") == {"2015"}
    assert ling.numbers("Two facts", with_words=True) == {"2"}


def test_unsupported_numbers():
    source = "Islamabad is home to sixteen universities, founded in 1960."
    assert ling.unsupported_numbers("It has 15 universities [1] since 1960.", source) == ["15"]
    assert ling.unsupported_numbers("It has 16 universities.", source) == []  # sixteen = 16


def test_evidence_overlap():
    source = "Greg Tiernan and Conrad Vernon directed Sausage Party."
    # content words: directors, tiernan, vernon, women -> 2 of 4 are in the source
    assert ling.evidence_overlap("The directors Tiernan and Vernon could be women.", source) == 0.5
    assert ling.evidence_overlap("", source) == 0.0
