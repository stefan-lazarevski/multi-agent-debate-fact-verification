from src.data.clean import clean_text, clean_title


def test_brackets():
    raw = "Nikolaj Coster-Waldau -LRB- born 27 July 1970 -RRB- is a Danish actor ."
    assert clean_text(raw) == "Nikolaj Coster-Waldau (born 27 July 1970) is a Danish actor."
    assert clean_text("The film -LSB- citation -RSB- won .") == "The film [citation] won."
    assert clean_text("Time -COLON- 10 am") == "Time: 10 am"


def test_punctuation():
    assert clean_text("It was released in 2012 , and grossed $ 83 million .") == \
        "It was released in 2012, and grossed $83 million."
    assert clean_text("Growth was 5 % ; costs fell !") == "Growth was 5%; costs fell!"
    assert clean_text("Too   many    spaces .") == "Too many spaces."


def test_quotes_and_apostrophes():
    assert clean_text("He said `` hello there '' to them .") == 'He said "hello there" to them.'
    assert clean_text("It is John 's car and he does n't drive it .") == "It is John's car and he doesn't drive it."
    assert clean_text("in the First Barons ' War .") == "in the First Barons' War."
    assert clean_text("production team ` The Matrix ' , best known") == "production team 'The Matrix', best known"


def test_dashes():
    assert clean_text("the interwar period -LRB- 1918 -- 1939 -RRB- .") == "the interwar period (1918–1939)."


def test_title():
    assert clean_title("Savages_-LRB-2012_film-RRB-") == "Savages (2012 film)"
