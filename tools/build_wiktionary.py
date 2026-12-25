#!/usr/bin/env python3
# Copyright (c) 2026 Tahmid
# This software is released under the MIT License.
# See the LICENSE file in the project root for full license details.
"""
Rebuilds Wiktionary/bengali_wiktionary.jsonl from the Bengali section of English Wiktionary.

Download https://kaikki.org/dictionary/Bengali/kaikki.org-dictionary-Bengali.jsonl first.

Usage: python3 tools/build_wiktionary.py kaikki.org-dictionary-Bengali.jsonl
"""

import json
import os
import re
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
sys.path.insert(0, ROOT)

from kindle_dictionary_builder import BanglaNormalizer

OUTPUT = os.path.join(ROOT, 'Wiktionary', 'bengali_wiktionary.jsonl')
MAX_EXAMPLE = 90  # characters of Bangla, so that an example fits the lookup window

# Word types a reader can tap. Letters, punctuation, prefixes and suffixes are left out.
POS = {
    'noun': 'noun', 'name': 'proper noun', 'adj': 'adjective', 'verb': 'verb', 'adv': 'adverb',
    'pron': 'pronoun', 'num': 'numeral', 'postp': 'postposition', 'prep': 'preposition',
    'intj': 'interjection', 'conj': 'conjunction', 'det': 'determiner', 'particle': 'particle',
    'classifier': 'classifier', 'phrase': 'phrase', 'proverb': 'proverb',
}
# Usage labels that change how a reader should take the meaning
LABELS = ['archaic', 'obsolete', 'dated', 'historical', 'rare', 'literary', 'poetic', 'figuratively',
          'colloquial', 'informal', 'slang', 'vulgar', 'derogatory', 'dialectal', 'euphemistic']


def tidy(text):
    return BanglaNormalizer.compose_nuqta(re.sub(r'\s+', ' ', text)).strip()


def headword(text):
    return BanglaNormalizer.repair_headword(tidy(text))


def gloss_of(sense):
    """Joins a sense with the heading it belongs to and drops the closing full stop."""
    glosses = [tidy(g).rstrip('.') for g in sense.get('glosses', []) if tidy(g)]
    return ': '.join(dict.fromkeys(glosses))


def example_of(sense):
    """The first short example sentence that has a translation. Quotations from books are not used."""
    for example in sense.get('examples', []):
        text, english = tidy(example.get('text', '')), tidy(example.get('english', ''))
        if example.get('type') == 'example' and text and english and len(text) <= MAX_EXAMPLE:
            return f'{text} – {english}'
    return ''


def convert(records):
    records = [r for r in records if r['pos'] in POS and re.fullmatch(r'[\u0980-\u09ff\u200c\u200d ,?!\-]+', r['word'])]

    first_meaning = {}
    for record in records:
        for sense in record['senses']:
            if gloss_of(sense) and 'form_of' not in sense and 'alt_of' not in sense:
                first_meaning.setdefault(headword(record['word']), gloss_of(sense))
                break

    for record in records:
        senses = []
        for sense in record['senses']:
            gloss = gloss_of(sense)
            if not gloss:
                continue
            target = (sense.get('form_of') or sense.get('alt_of') or [{}])[0].get('word')
            # "alternative form of গোয়াল" sends the reader to a second lookup, so add what গোয়াল means
            if target and '“' not in gloss and headword(target) in first_meaning:
                gloss += f': {first_meaning[headword(target)]}'
            labels = [l for l in LABELS if l in sense.get('tags', []) and l not in gloss]
            if labels:
                gloss = f'({", ".join(labels)}) {gloss}'
            item = {'gloss': gloss}
            if example_of(sense):
                item['example'] = example_of(sense)
            if item not in senses:
                senses.append(item)
        # Drop a heading such as "an auxiliary verb" when its own senses follow it
        senses = [s for s in senses if not any(o['gloss'].startswith(s['gloss'] + ': ') for o in senses)]
        if senses:
            latin = next((f['form'] for f in record.get('forms', []) if 'romanization' in f.get('tags', [])), '')
            yield {'word': headword(record['word']), 'pos': POS[record['pos']], 'latin': tidy(latin), 'senses': senses}


def main():
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    with open(sys.argv[1], encoding='utf-8') as f:
        records = [json.loads(line) for line in f if line.strip()]
    entries = sorted(convert(records), key=lambda e: e['word'])  # stable, so Wiktionary's own order is kept
    with open(OUTPUT, 'w', encoding='utf-8') as f:
        for entry in entries:
            f.write(json.dumps(entry, ensure_ascii=False) + '\n')
    print(f"Wrote {len(entries):,} entries for {len({e['word'] for e in entries}):,} words to {OUTPUT}")


if __name__ == '__main__':
    main()
