#!/usr/bin/env python3
"""
Regenerates EnglishReference/english_reference.tsv.gz from WordNet 3.0 and CMUdict.

    python3 tools/build_english_reference.py WORDNET_DIR CMUDICT_FILE

Both inputs come from the NLTK data repository (packages/corpora/wordnet.zip and cmudict.zip).
The dictionary build itself only reads the generated file, so it never needs a download.
"""
import collections
import gzip
import json
import os
import re
import sys

POS_FILES = [('noun', 'n', '1'), ('verb', 'v', '2'), ('adj', 'a', '3'), ('adv', 'r', '4')]
OUTPUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'EnglishReference', 'english_reference.tsv.gz')

MAX_SENSES = 3        # per headword, over all parts of speech
MAX_GLOSS = 130       # characters
MAX_EXAMPLE = 90
MAX_SYNONYMS = 4

IPA = {
    'AA': 'ɑ', 'AE': 'æ', 'AH': 'ʌ', 'AO': 'ɔ', 'AW': 'aʊ', 'AY': 'aɪ', 'EH': 'ɛ', 'ER': 'ɜr', 'EY': 'eɪ',
    'IH': 'ɪ', 'IY': 'i', 'OW': 'oʊ', 'OY': 'ɔɪ', 'UH': 'ʊ', 'UW': 'u', 'CH': 'tʃ', 'DH': 'ð', 'HH': 'h',
    'JH': 'dʒ', 'NG': 'ŋ', 'SH': 'ʃ', 'TH': 'θ', 'Y': 'j', 'ZH': 'ʒ'
}
# Consonant groups that may start an English syllable; the stress mark goes before the group
ONSETS = {'P L', 'P R', 'P Y', 'B L', 'B R', 'B Y', 'T R', 'T W', 'D R', 'D W', 'K L', 'K R', 'K W', 'K Y', 'G L', 'G R',
          'G W', 'F L', 'F R', 'F Y', 'TH R', 'SH R', 'S P', 'S T', 'S K', 'S M', 'S N', 'S L', 'S W', 'M Y', 'HH Y', 'V Y',
          'S P L', 'S P R', 'S T R', 'S K R', 'S K W', 'S K Y', 'S P Y'}


def to_ipa(phones):
    vowels = [i for i, p in enumerate(phones) if p[-1].isdigit()]
    marks = {}
    for n, v in enumerate(vowels):
        if len(vowels) == 1 or phones[v][-1] == '0':
            continue
        first = vowels[n - 1] + 1 if n else 0
        start = v
        while start > first:
            group = phones[start - 1:v]
            if group == ['NG'] or (len(group) > 1 and ' '.join(group) not in ONSETS and n):
                break
            start -= 1
        marks[start] = 'ˈ' if phones[v][-1] == '1' else 'ˌ'
    out = ''
    for i, p in enumerate(phones):
        base = p.rstrip('012')
        out += marks.get(i, '') + {'AH0': 'ə', 'ER0': 'ər'}.get(p, IPA.get(base, base.lower()))
    return out


def shorten(text, limit):
    """Cuts at a phrase boundary so that an entry never ends in half a word."""
    if len(text) <= limit:
        return text
    cut = text[:limit]
    for mark in ('; ', ', ', ' '):
        at = cut.rfind(mark)
        if at > limit * 0.4:
            return cut[:at] + ('' if mark == '; ' else '…')
    return cut + '…'


def main(wordnet, cmudict):
    synsets, antonyms = {}, collections.defaultdict(list)
    names, people = set(), set()      # synsets for one particular thing, such as Paris or Alice Walker
    for name, code, _ in POS_FILES:
        with open(os.path.join(wordnet, 'data.' + name), encoding='utf-8') as f:
            for line in f:
                if line.startswith('  '):
                    continue
                data, gloss = line.split(' | ', 1)
                t = data.split()
                count = int(t[3], 16)
                words = [re.sub(r'\((?:a|p|ip)\)$', '', t[4 + 2 * i]).replace('_', ' ') for i in range(count)]
                at = 4 + 2 * count
                for i in range(int(t[at])):
                    symbol, offset, _, ends = t[at + 1 + 4 * i:at + 5 + 4 * i]
                    if symbol == '@i':
                        names.add((code, t[0]))
                        if t[1] == '18':     # WordNet's file of people
                            people.add((code, t[0]))
                    if symbol == '!':
                        antonyms[code, t[0], words[int(ends[:2], 16) - 1].lower()].append((offset, int(ends[2:], 16) - 1))
                quoted = re.findall(r'"([^"]+)"', gloss)
                synsets[code, t[0]] = (words, gloss.split('; "')[0].strip().strip(';').strip(), quoted)

    counts = collections.Counter()
    with open(os.path.join(wordnet, 'index.sense'), encoding='utf-8') as f:
        for line in f:
            key, offset, _, tagged = line.split()
            lemma, rest = key.split('%')
            counts[lemma.replace('_', ' '), rest[0].replace('5', '3'), offset] += int(tagged)

    entries = collections.defaultdict(list)
    for name, code, number in POS_FILES:
        with open(os.path.join(wordnet, 'index.' + name), encoding='utf-8') as f:
            for line in f:
                if line.startswith('  '):
                    continue
                t = line.split()
                lemma = t[0].replace('_', ' ')
                for rank, offset in enumerate(t[-int(t[2]):]):
                    entries[lemma].append((counts[lemma, number, offset], rank, name, code, offset))

    ipa = {}
    with open(cmudict, encoding='latin-1') as f:
        for line in f:
            word, variant, phones = line.split(None, 2)
            word, phones = word.lower(), phones.split()
            stress = [p[-1] for p in phones if p[-1].isdigit()]
            if variant == '1':
                first_stress, ipa[word] = stress, to_ipa(phones)
            elif '1' in stress and '1' in first_stress and stress.index('1') != first_stress.index('1') \
                    and ', ' not in ipa[word]:
                ipa[word] += ', ' + to_ipa(phones)   # record: the noun and the verb are stressed differently

    irregular = collections.defaultdict(list)
    for name, _, _ in POS_FILES:
        with open(os.path.join(wordnet, name + '.exc'), encoding='utf-8') as f:
            for line in f:
                form, *bases = line.split()
                for base in bases:
                    if '_' not in form and form != base:
                        irregular[base].append((name, form))

    rows = []
    for word in sorted(set(entries) | set(ipa)):
        found = entries.get(word, [])
        # A reader who taps "walker" wants the person who walks, not Alice Walker
        if any(e[3:] not in names for e in found):
            found = [e for e in found if e[3:] not in people]
        found = sorted(found, key=lambda e: (-e[0], e[3:] in names, e[1]))
        total = sum(e[0] for e in found)
        by_pos = collections.Counter()
        for e in found:
            by_pos[e[2]] += e[0]
        # Drop word types that are hardly ever used, such as "cat" as a verb
        kept = [p for p in dict.fromkeys(e[2] for e in found) if not total or by_pos[p] >= total * 0.05]
        # First the commonest sense of each word type, then the next commonest senses overall
        chosen = [next(e for e in found if e[2] == p) for p in kept][:MAX_SENSES]
        chosen += [e for e in found if e not in chosen and e[2] in kept and (e[0] or not total)][:MAX_SENSES - len(chosen)]
        chosen.sort(key=lambda e: (kept.index(e[2]), -e[0], e[3:] in names, e[1]))
        senses = []
        for _, _, name, code, offset in chosen:
            words, gloss, quoted = synsets[code, offset]
            stem = word[:-1] if len(word) > 3 else word
            example = next((q for q in quoted if len(q) <= MAX_EXAMPLE and re.search(r'\b' + re.escape(stem), q, re.I)), '')
            synonyms = [w for w in words if w.lower() != word][:MAX_SYNONYMS]
            opposites = [synsets[c, o][0][i] for c in ('a' if code == 'a' else code) for o, i in antonyms[code, offset, word]
                         if (c, o) in synsets]
            senses.append([name, shorten(gloss, MAX_GLOSS), example, synonyms, opposites[:2]])
        forms = list(dict.fromkeys(f for p, f in irregular.get(word, []) if p in kept))[:5]
        if senses or ipa.get(word):
            rows.append('\t'.join([word, ipa.get(word, ''), str(total), ','.join(kept), ','.join(forms),
                                   json.dumps(senses, ensure_ascii=False, separators=(',', ':'))]))

    os.makedirs(os.path.dirname(OUTPUT), exist_ok=True)
    with open(OUTPUT, 'wb') as raw, gzip.GzipFile('', 'wb', 9, raw, mtime=0) as f:
        f.write('\n'.join(rows).encode('utf-8'))
    print(f'{len(rows):,} words, {os.path.getsize(OUTPUT):,} bytes')


if __name__ == '__main__':
    main(*sys.argv[1:3])
