# Wiktionary Bilingual Dataset Staging 📚🇧🇩

This folder holds the staged structured bilingual glossary file extracted from **Wiktionary** (the open-source collaborative dictionary).

---

## ⚖️ License & Attribution

* **Original Project:** [Wiktionary](https://www.wiktionary.org/) (Wikimedia Foundation).
* **Reference Links:**
  * [Wikimedia Downloads](https://dumps.wikimedia.org/)
  * Curated parsing formats supported by [Kaikki.org](https://kaikki.org/).
* **License:** Creative Commons Attribution-ShareAlike 3.0 Unported (**CC-BY-SA 3.0**) / GNU Free Documentation License (GFDL).
* **Credits:** Special thanks to thousands of collaborative Wiktionary editors for maintaining detailed multilingual entries.

---

## 🛠️ Pipeline Integration

The compilation script `kindle_dictionary_builder.py` automatically parses `wiktionary_dictionary.json` during the ingestion phase:
1. Parses each JSON object.
2. Extracts word headwords (`word`), parts of speech (`pos`), meanings list, synonym lists, and detailed contextual examples in English/Bangla.
3. Consolidates these details to enrich entries with premium example sentences and parts of speech in the master SQLite database.

---

## Bengali section of English Wiktionary

`bengali_wiktionary.jsonl` holds 9,936 Bangla words with English meanings, one entry per line.

* **Source:** the Bengali section of [English Wiktionary](https://en.wiktionary.org/), by its contributors, as extracted by [kaikki.org](https://kaikki.org/dictionary/Bengali/) on 2026-10-25 from the 2026-10-01 dump.
* **License:** [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). This file is an adaptation and stays under the same license, not the repository's MIT license.
* **Changes made:** letters, prefixes, suffixes and quotations are left out, headword spelling is made uniform, and entries such as "alternative form of" also give the meaning of the word they point to.

To refresh it, download the [Bengali extract](https://kaikki.org/dictionary/Bengali/kaikki.org-dictionary-Bengali.jsonl) and run:

```bash
python3 tools/build_wiktionary.py kaikki.org-dictionary-Bengali.jsonl
```

In the Bangla-to-English dictionary these meanings replace those of the other sources for the same word.
