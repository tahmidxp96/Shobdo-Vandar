# English reference data

`english_reference.tsv.gz` supplies the pronunciation, word types, irregular forms, English senses, examples, similar words and opposites on the English-to-Bangla lookup page.

One line per word, tab separated: word, pronunciation (IPA), how often WordNet's tagged texts use it, word types, irregular forms, and a JSON list of up to three `[word type, sense, example, similar words, opposites]`.

It is generated, so change `tools/build_english_reference.py` instead of editing it.

## Sources and licences

* **WordNet 3.0**, Copyright 2006 by Princeton University. Free to use, copy, modify and distribute with its notice, which is printed on the first page of the compiled dictionaries. <https://wordnet.princeton.edu/license-and-commercial-use>
* **CMU Pronouncing Dictionary 0.7a**, Copyright 1993-2008 Carnegie Mellon University, BSD style licence. <http://www.speech.cs.cmu.edu/cgi-bin/cmudict>

The full notices are in `LICENSE-WordNet.txt` and `LICENSE-CMUdict.txt`. Both were taken from the [NLTK data repository](https://github.com/nltk/nltk_data).
