# Data preparation

How we made the claim sample in `data/processed/`. The code is in `src/data/` and
`scripts/prepare_data.py`.

## Raw data

We downloaded two files from https://fever.ai/dataset/fever.html (with `scripts/download_fever.py`):

- `shared_task_dev.jsonl` - the labeled FEVER dev set, 19,998 claims (6,666 SUPPORTS, 6,666 REFUTES,
  6,666 NOT ENOUGH INFO), about 4 MB
- `wiki-pages.zip` - the Wikipedia dump that FEVER uses, about 5.4 million pages in 109 jsonl files, 1.7 GB

They are in `data/raw/`, which is not in git because of the size.

FEVER doesn't give the evidence as text. For every claim there is a list of evidence sets, and each
set is a list of (wikipedia page, sentence number). Any one set is enough to verify the claim. To get
the actual sentences we have to look them up in the wikipedia dump.

## Choosing the claims

1. We keep only SUPPORTS and REFUTES claims (13,332). NOT ENOUGH INFO is left out because in a
   debate one side has to be right.
2. The claims of each label are shuffled with seed 42 and then we alternate them
   (SUPPORTS, REFUTES, SUPPORTS, ...). This way the first 10, 100 or 200 claims are always balanced
   and the smaller samples are part of the bigger ones. So the pilot (10) is inside the main run (100),
   and when we go from 100 to 200 claims we can reuse the cached API answers.
3. If one of the evidence sentences of a claim can't be found in the dump, we skip the claim and
   take the next one with the same label.

## Getting the evidence

The dump is too big to unzip and load, so we read the zip file line by line and keep only the pages
we need. To make it faster we only read the page id at the start of each line and parse the full
json only for our pages. It takes about one minute.

Each page has a `lines` field with one sentence per line: `number<TAB>sentence<TAB>links...`.

For every claim we use all different evidence sentences from all of its evidence sets. Most claims
have 1 or 2 sentences. We also save the original evidence sets (`evidence_sets`) in case we want to
change this later.

## Cleaning the text

The text in the dump is tokenized, for example:

```
Nikolaj Coster-Waldau -LRB- born 27 July 1970 -RRB- is a Danish actor .
```

We turn it back into normal text with a few replacements and regex rules (`src/data/clean.py`):

| What | Before | After |
|---|---|---|
| brackets and colon | `-LRB-` `-RRB-` `-LSB-` `-RSB-` `-LCB-` `-RCB-` `-COLON-` | `(` `)` `[` `]` `{` `}` `:` |
| double quotes | ``` `` text '' ``` | `"text"` |
| single quotes | `` ` The Matrix ' `` | `'The Matrix'` |
| plural possessive | `Barons ' War` | `Barons' War` |
| dash | `1918 -- 1939` | `1918–1939` |
| spaces in brackets | `( born 1970 )` | `(born 1970)` |
| space before punctuation | `actor .` `2012 ,` `5 %` | `actor.` `2012,` `5%` |
| split words | `John 's`, `does n't` | `John's`, `doesn't` |
| currency | `$ 83 million` | `$83 million` |

The page ids are cleaned the same way and `_` is replaced with a space
(`Savages_-LRB-2012_film-RRB-` -> `Savages (2012 film)`). We keep the page title with every sentence
because the sentences often say "he" or "it" instead of the name.

We first made only the basic rules, then looked at the cleaned sentences of our sample and added the
rules for single quotes, possessives and dashes because we found them there. After that, none of the
341 sentences has leftover tokens, `--`, backticks or spaces before punctuation. The only case we
didn't fix is `van ' t Hoff` (a Dutch name), because it happens once and a rule for it could break
other things.

We save both the clean text (`text`) and the original (`raw_text`).

## Output

`data/processed/fever_dev_sample.jsonl`, one claim per line. The first one:

```json
{
  "id": 217210,
  "claim": "A monk practices asceticism.",
  "label": "SUPPORTS",
  "evidence": [
    {
      "page_id": "Monk",
      "title": "Monk",
      "sentence_id": 0,
      "text": "A monk ([mʌŋk], from μοναχός, monachos, \"single, solitary\" and Latin monachus) is a person who practices religious asceticism by monastic living, either alone or with any number of other monks.",
      "raw_text": "A monk -LRB- -LSB- mʌŋk -RSB- , from μοναχός , monachos , `` single , solitary '' and Latin monachus -RRB- is a person who practices religious asceticism by monastic living , either alone or with any number of other monks ."
    }
  ],
  "evidence_sets": [[{"page_id": "Monk", "sentence_id": 0}]],
  "sample_rank": 0
}
```

Some numbers about the sample (also in `fever_dev_sample_stats.json`):

- 200 claims, 100 SUPPORTS and 100 REFUTES
- we looked at 300 candidates, they needed 319 pages and 316 were in the dump
- 2 claims were skipped because of missing evidence (ids 25505 and 138974)
- evidence sentences per claim: min 1, max 13, average 1.71
