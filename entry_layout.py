"""
Lays out the lookup page of a dictionary entry.

An entry is built from up to three kinds of data:
  - the meanings in the master lexicon, always shown first because the Kindle pop-up is small;
  - EnglishReference (WordNet and CMUdict) for English pronunciation, usage, synonyms and opposites;
  - the MuntashirAkon Bangla dictionary, whose definitions are one HTML blob each. They are parsed
    here into pronunciation, word type, numbered senses, origin, phrases and related words.

Kindle dictionaries are compiled to the old MOBI format, so the markup sticks to p, b, i, small and
simple spacing. kindlegen turns left margins into wide block quotes and drops top margins given in em, and a
Kindle indents p by default, so lines are plain div elements with spacing in px. Links are left out because the pop-up disables them, and every list has a limit so that
no entry is slow to open.
"""
import gzip
import html
import json
import os
import re
import sqlite3
import unicodedata
from xml.sax.saxutils import escape

ROOT = os.path.dirname(os.path.abspath(__file__))
ENGLISH_REFERENCE = os.path.join(ROOT, 'EnglishReference', 'english_reference.tsv.gz')

MAX_EQUIVALENTS = 10     # English words shown for a Bangla headword
MAX_PHRASES = 12
MAX_RELATED = 12
MAX_ALSO = 20            # further phrases that are only named, because they have their own entry

STYLESHEET = """
body { font-family: serif; margin: 0; padding: 0; }
p { margin: 0; text-indent: 0; }
.label { margin-top: 6px; }
hr { margin: 6px 0; }
"""

LABELS = {
    'en-bn': {'english': 'IN ENGLISH', 'forms': 'FORMS'},
    'bn-en': {'origin': 'ORIGIN'},
    'bn': {'bangla': 'বাংলা অর্থ', 'origin': 'উৎস', 'phrases': 'বাগধারা ও প্রয়োগ', 'related': 'সম্পর্কিত শব্দ', 'also': 'আরও', 'variant': 'অন্য রূপ'},
    'bn-bn': {'origin': 'উৎস', 'phrases': 'বাগধারা ও প্রয়োগ', 'related': 'সম্পর্কিত শব্দ', 'also': 'আরও', 'variant': 'অন্য রূপ'},
}

ENGLISH_POS = {'noun': 'noun', 'verb': 'verb', 'adj': 'adjective', 'adv': 'adverb'}

# label -> (Bangla name, English name)
BANGLA_POS = {
    'বি': ('বিশেষ্য', 'noun'), 'বিণ': ('বিশেষণ', 'adjective'), 'ক্রি': ('ক্রিয়া', 'verb'),
    'অস-ক্রি': ('অসমাপিকা ক্রিয়া', 'non-finite verb'), 'ক্রি-বিণ': ('ক্রিয়াবিশেষণ', 'adverb'),
    'অব্য': ('অব্যয়', 'particle'), 'সর্ব': ('সর্বনাম', 'pronoun'), 'স্ত্রী': ('স্ত্রীলিঙ্গ', 'feminine'),
}

LANGUAGES = {
    'সং': ('সংস্কৃত', 'Sanskrit'), 'বাং': ('বাংলা', 'Bangla'), 'আ': ('আরবি', 'Arabic'), 'ফা': ('ফারসি', 'Persian'),
    'ইং': ('ইংরেজি', 'English'), 'হি': ('হিন্দি', 'Hindi'), 'প্রা': ('প্রাকৃত', 'Prakrit'), 'পা': ('পালি', 'Pali'),
    'পো': ('পর্তুগিজ', 'Portuguese'), 'তুর': ('তুর্কি', 'Turkish'), 'তুর্': ('তুর্কি', 'Turkish'),
    'ধ্বন্যা': ('ধ্বন্যাত্মক', 'imitative'), 'দেশি': ('দেশি', 'native Bangla'), 'তু': ('তুলনীয়', 'compare'),
}

ABBREVIATIONS = {
    'আল': 'আলংকারিক', 'সচ': 'সচরাচর', 'স্ত্রী': 'স্ত্রীলিঙ্গ', 'পুং': 'পুংলিঙ্গ', 'আঞ্চ': 'আঞ্চলিক', 'ব্রজ': 'ব্রজবুলি',
    'গ্রা': 'গ্রাম্য', 'অপ্র': 'অপ্রচলিত', 'অশু': 'অশুদ্ধ', 'প্রা. বাং': 'প্রাচীন বাংলা', 'বি. প': 'বিজ্ঞান পরিভাষা',
}

BANGLA_LETTER = r'\u0981-\u09e3'
POS = r'(?:অস-ক্রি|ক্রি-বিণ|ক্রি\.\s*বিণ|ক্রি|বিণ|বি|অব্য|সর্ব|স্ত্রী)\.'
POS_RUN = rf'(?<![{BANGLA_LETTER}-]){POS}(?:\s*{POS})*'
PARAGRAPH_HEAD = re.compile(
    rf"^(?P<words>(?:[^\[\]।;–—.()]|\([^()]*\)){{1,70}}?)\s*"
    rf"(?:\[\s*(?P<latin>[a-zA-Z\u00c0-\u024f\u0300-\u036f\u1e00-\u1eff\u09bc\u2018\u2019',.()\s\d১২৩৪⁰¹²³⁴-⁹~-]+?)\s*\]\s*[–—]?\s*(?P<pos1>{POS_RUN})?"
    rf"|[–—]\s*(?P<pos2>{POS_RUN})?"
    rf"|(?P<pos3>{POS_RUN}))\s*(?P<rest>.*)$", re.S)
SUPERSCRIPTS = str.maketrans('0123456789০১২৩৪৫৬৭৮৯', '⁰¹²³⁴⁵⁶⁷⁸⁹' * 2)
SUPERSCRIPT = '[⁰¹²³⁴-⁹]'


def fix_spelling(text):
    """
    Repairs two spellings left by the source's old font conversion: স্হান -> স্থান, উত্পন্ন -> উৎপন্ন.

    ড়, ঢ় and য় become single code points, as headwords are spelled, so that the two can be compared.
    """
    text = unicodedata.normalize('NFC', text)
    for split, single in (('\u09a1\u09bc', '\u09dc'), ('\u09b0\u09bc', '\u09dc'), ('\u09a2\u09bc', '\u09dd'), ('\u09af\u09bc', '\u09df')):
        text = text.replace(split, single)
    text = text.replace('স্হ', 'স্থ')
    return re.sub(rf'ত্(?=[পকসফখ]|[^{BANGLA_LETTER}\u200c\u200d]|$)', 'ৎ', text)


def paragraphs_of(definition):
    text = re.sub(r'<sup>\s*(.*?)\s*</sup>', lambda m: m.group(1).translate(SUPERSCRIPTS), definition, flags=re.S)
    text = re.sub(r'</p>|</li>|</tr>', '\n\n', text)
    text = re.sub(r'<br\s*/?>|</td>', ' ', text)
    text = html.unescape(re.sub(r'<[^>]+>', '', text)).replace('\xa0', ' ')
    return [p for p in (re.sub(r'\s+', ' ', part).strip() for part in text.split('\n\n')) if p]


def split_pos(run):
    """'বি. ক্রি. বিণ.' -> ['বি', 'ক্রি-বিণ']"""
    labels = [re.sub(r'^ক্রি\.\s*বিণ$', 'ক্রি-বিণ', l[:-1]) for l in re.findall(POS, run or '')]
    return list(dict.fromkeys(labels))


def split_senses(text):
    """Splits '১. ক; ২. খ' at numbers that count up from one, so numbers inside a definition are left alone."""
    marks, at, number = [], 0, 1
    while True:
        bangla = ''.join('০১২৩৪৫৬৭৮৯'[int(d)] for d in str(number))
        m = re.compile(rf'(?:^|(?<=[\s;।)]))(?:{number}|{bangla})(?:\.\s*|\s+)').search(text, at)
        if not m:
            break
        marks.append(m)
        at, number = m.end(), number + 1
    if len(marks) < 2:
        return [text.strip()]
    lead = text[:marks[0].start()].strip()
    ends = [m.start() for m in marks[1:]] + [len(text)]
    senses = [text[m.end():end].strip(' ;') for m, end in zip(marks, ends)]
    if lead:
        senses[0] = f'{lead} {senses[0]}'
    return [s for s in senses if s]


def parse_bangla_definition(definition, headword):
    """
    Returns {'variants', 'latin', 'blocks': [(pos, senses)], 'origin', 'related': [(words, pos, senses)]}, or None
    when the definition does not follow the dictionary's usual pattern and is better shown as it is.
    """
    parts = paragraphs_of(definition)
    head = PARAGRAPH_HEAD.match(parts[0]) if parts else None
    if not head or '<table' in definition or '<li' in definition:
        return None

    entry = {'variants': [], 'latin': '', 'blocks': [], 'origin': [], 'related': []}
    plain = fix_spelling(re.sub(SUPERSCRIPT, '', headword)).strip()

    def names(words):
        # Variants are separated by commas; notes such as (-র্তিন্) are not spellings
        cleaned = re.sub(SUPERSCRIPT, '', re.sub(r'\([^()]*\)', '', words))
        return [w.strip(' -') for w in cleaned.split(',') if w.strip(' -')]

    current = None      # where a following '☐' paragraph belongs
    for n, part in enumerate(parts):
        part = fix_spelling(part)
        if part.startswith('['):
            # The origin of a related word would be mistaken for the headword's own
            if current is entry['blocks']:
                entry['origin'].append(part.strip('[]।. '))
            continue
        if part.startswith('☐'):
            m = re.match(rf'☐\s*({POS_RUN})?\s*(.*)$', part, re.S)
            block = (split_pos(m.group(1)), split_senses(m.group(2)))
            if current is entry['blocks'] or not entry['related']:
                entry['blocks'].append(block)
            else:
                entry['related'].append(('',) + block)
            continue
        m = PARAGRAPH_HEAD.match(part)
        if m:
            words = names(m.group('words'))
            block = (split_pos(m.group('pos1') or m.group('pos2') or m.group('pos3')), split_senses(m.group('rest')))
            if n == 0 or plain in words:
                current = entry['blocks']
                entry['latin'] = entry['latin'] or re.sub(rf'{SUPERSCRIPT}|[\u09bc\d.]', '', m.group('latin') or '').strip()
                if n == 0:
                    entry['variants'] = [w for w in words if w != plain]
                if any(block[1]):
                    current.append(block)
            else:
                current = entry['related']
                current.append((', '.join(words),) + block)
        elif re.match(POS_RUN, part):
            run = re.match(POS_RUN, part).group()
            entry['related'].append(('', split_pos(run), split_senses(part[len(run):])))
        elif current is entry['blocks'] and not entry['origin'] and not re.match(r'\S+\.', part):
            entry['blocks'].append(([], [part]))
        else:
            entry['related'].append(('', [], [part]))
    return entry if any(any(senses) for _, senses in entry['blocks']) else None


def expand_abbreviations(text):
    def replace(m):
        return '(' + ABBREVIATIONS.get(m.group(1), m.group(1) + '.') + (m.group(2) or '') + ')'
    text = re.sub(r'\(([^()]{1,8}?)\.(\s[^()]*)?\)', lambda m: replace(m) if m.group(1) in ABBREVIATIONS else m.group(0), text)
    text = re.sub(rf'(?<![{BANGLA_LETTER}])দ্র(?:ঃ|\.|(?=\s*$))', 'দ্রষ্টব্য', text)
    return text


def format_origin(origin, english=False):
    text = re.sub(r'√\s+', '√', expand_abbreviations(origin))
    text = re.sub(rf'(?<![{BANGLA_LETTER}])({"|".join(sorted(LANGUAGES, key=len, reverse=True))})[.,]',
                  lambda m: LANGUAGES[m.group(1)][english], text)
    text = re.sub(r'\s+', ' ', text).strip(' .')
    # These two stand alone; any other bare abbreviation is a suffix, such as the আ in √কর্ + আ
    return {'দেশি': LANGUAGES['দেশি'][english], 'ধ্বন্যা': LANGUAGES['ধ্বন্যা'][english]}.get(text, text)


def markup_sense(text, headword):
    """Escapes a sense and sets the bracketed examples, which repeat the headword, in italics."""
    text = expand_abbreviations(text).strip()
    text = re.sub(r'[;।]?\s*$', '', text)
    stem = headword[:-1] if len(headword) > 3 else headword
    parts = re.split(r'(\([^()]*\))', text)
    return ''.join(f'<i>{escape(p)}</i>' if p.startswith('(') and stem in p else escape(p) for p in parts)


def paragraph(content, style=None):
    return f'<div class="{style}">{content}</div>' if style else f'<div>{content}</div>'


def label(text):
    return f'<small><b>{escape(text)}</b></small> '


def load_english_reference(path=ENGLISH_REFERENCE):
    reference = {}
    if os.path.exists(path):
        with gzip.open(path, 'rt', encoding='utf-8') as f:
            for line in f:
                word, rest = line.rstrip('\n').split('\t', 1)
                reference[word] = rest       # parsed on use, which keeps loading fast
    return reference


class EntryLayout:
    def __init__(self, direction, db_name=None):
        self.direction = direction
        self.labels = LABELS[direction]
        self.english = load_english_reference() if direction != 'bn-bn' else {}
        self.definitions, self.equivalents, self.headwords, self.meanings = {}, {}, set(), {}
        self.irregular = {}
        if direction == 'en-bn':
            for word, row in self.english.items():
                for form in filter(None, row.split('\t')[3].split(',')):
                    self.irregular.setdefault(form, word)
        if db_name and os.path.exists(db_name):
            self._load_lexicon(db_name)

    def _load_lexicon(self, db_name):
        conn = sqlite3.connect(db_name)
        try:
            if self.direction == 'en-bn':
                if conn.execute("SELECT 1 FROM sqlite_master WHERE name = 'master_lexicon'").fetchone():
                    self.meanings = {w.lower(): s for w, s in conn.execute(
                        "SELECT lemma, senses_json FROM master_lexicon WHERE lookup_direction = 'en-bn'")}
                return
            if not conn.execute("SELECT 1 FROM sqlite_master WHERE name = 'source_ingestion'").fetchone():
                return
            if self.direction in ('bn-bn', 'bn'):
                self.headwords = {fix_spelling(w) for (w,) in conn.execute(
                    "SELECT headword_raw FROM source_ingestion WHERE lookup_direction = 'bn-bn'")}
            if self.direction == 'bn-bn':
                return
            # Keyed by the repaired spelling, so a headword matches whether or not it was repaired earlier
            self.definitions = {fix_spelling(w): d for w, d in conn.execute(
                "SELECT headword_raw, sense_text_raw FROM source_ingestion WHERE source_name = 'MuntashirAkon'")}
            # Turn the English-Bangla sources around: rice = ভাত gives ভাত = rice
            for english, bangla in conn.execute(
                    "SELECT headword_raw, sense_text_raw FROM source_ingestion WHERE lookup_direction = 'en-bn'"):
                for meaning in re.split(r'[,;।]', bangla):
                    self.equivalents.setdefault(fix_spelling(meaning.strip()), {})[english.lower()] = None
        finally:
            conn.close()

    def english_entry(self, word):
        row = self.english.get(word.lower())
        if row is None:
            return None
        ipa, weight, pos, forms, senses = row.split('\t')
        return {'ipa': ipa, 'weight': int(weight), 'pos': [p for p in pos.split(',') if p],
                'forms': [f for f in forms.split(',') if f], 'senses': json.loads(senses)}

    def base_form(self, word):
        """walked -> walk, mice -> mouse. None when the word is a headword of its own in WordNet."""
        word = word.lower()
        entry = self.english_entry(word)
        if not word.isalpha() or (entry and entry['senses']):
            return None
        candidates = [self.irregular.get(word)]
        for suffix, endings in (('ies', ['y']), ('ied', ['y']), ('ing', ['', 'e']), ('ed', ['', 'e']), ('es', ['', 'e']), ('s', [''])):
            if word.endswith(suffix) and len(word) > len(suffix) + 2:
                stem = word[:-len(suffix)]
                # states -> state, not stat; hoping -> hope, not hop; but walked -> walk
                silent_e = suffix == 'es' or re.search(r'(?:^|[^aeiou])[aeiou][^aeiouwxy]$', stem)
                candidates += [stem + e for e in (reversed(endings) if silent_e else endings)]
                if suffix in ('ing', 'ed') and stem[-1] == stem[-2]:
                    candidates.append(stem[:-1])
        for base in filter(None, candidates):
            entry = self.english_entry(base)
            if entry and entry['senses']:
                return base
        return None

    def render(self, lemma, senses):
        """Returns (markup that follows the bold headword, markup of the entry body)."""
        if self.direction == 'en-bn':
            return self._render_english(lemma, senses)
        if self.direction == 'bn-en':
            return self._render_bangla_english(lemma, senses)
        if self.direction == 'bn':
            return self._render_merged(lemma, senses)
        return self._render_bangla(lemma, senses)

    @staticmethod
    def _headline(pronunciation, pos):
        out = f' /{escape(pronunciation.strip("/ "))}/' if pronunciation and pronunciation.strip('/ ') else ''
        return out + (f' <i>{escape(", ".join(pos))}</i>' if pos else '')

    @staticmethod
    def _pronunciation(senses):
        return next((s['pronunciation'] for s in senses if s.get('pronunciation')), '')

    @staticmethod
    def _known_pos(senses):
        return list(dict.fromkeys(s['pos'] for s in senses if s.get('pos', 'unk').lower() not in ('', 'unk', 'unknown', 'none')))

    def _meanings(self, senses):
        """Meanings from the lexicon. Bare single words share one line; senses with a context or example get their own."""
        rich = [s for s in senses if s.get('context') or s.get('example_en') or s.get('example')]
        plain = list(dict.fromkeys(m for s in senses if s not in rich for m in s['meanings']))
        lines = [(f'<b>{escape(", ".join(plain))}</b>', '')] if plain else []
        for s in rich:
            context = f' <i>({escape(s["context"])})</i>' if s.get('context') else ''
            example = s.get('example_en') or s.get('example') or ''
            example = re.sub(r'\s*\|\s*bn:\s*', ' – ', re.sub(r'^(?:en|ex):\s*', '', example))
            example, _, synonyms = example.partition('[syns:')
            example, _, origin = example.partition('| etym:')
            if s.get('example_bn'):
                example += ' – ' + s['example_bn']
            extra = f'<br/><i>{escape(example.strip())}</i>' if example.strip() else ''
            if synonyms.strip(' ]'):
                similar = 'সমার্থক' if self.direction == 'bn-bn' else 'similar'
                extra += f'<br/><small>{similar}:</small> {escape(synonyms.strip(" ]"))}'
            if origin.strip():
                extra += f'<br/>{label(self.labels.get("origin", "ORIGIN"))}{escape(origin.strip())}'
            lines.append((f'<b>{escape(", ".join(s["meanings"]))}</b>{context}', extra))
        if len(lines) == 1:
            return paragraph(''.join(lines[0]))
        return ''.join(paragraph(f'<b>{n}</b> {line}{extra}') for n, (line, extra) in enumerate(lines, 1))

    def _render_english(self, lemma, senses):
        entry = self.english_entry(lemma)
        pos = self._known_pos(senses)
        body = self._meanings(senses) if senses else ''
        base = self.base_form(lemma)
        if base:
            meanings = [m for s in json.loads(self.meanings.get(base, '[]')) for m in s['meanings']][:4]
            body += paragraph(f'form of <b>{escape(base)}</b>' + (f': {escape(", ".join(meanings))}' if meanings else ''))
        if not entry:
            return self._headline(self._pronunciation(senses), pos), body
        pos = list(dict.fromkeys(pos + [ENGLISH_POS[p] for p in entry['pos']]))
        if entry['forms']:
            body += paragraph(label(self.labels['forms']) + escape(', '.join(entry['forms'])), 'label')
        if entry['senses']:
            body += paragraph(label(self.labels['english']), 'label')
        for n, (word_type, gloss, example, synonyms, opposites) in enumerate(entry['senses'], 1):
            number = f'<b>{n}</b> ' if len(entry['senses']) > 1 else ''
            kind = f'<i>{ENGLISH_POS[word_type]}</i> ' if len(entry['pos']) > 1 else ''
            line = f'{number}{kind}{escape(gloss)}'
            if example:
                line += f': <i>{escape(example)}</i>'
            if synonyms:
                line += f'<br/><small>similar:</small> {escape(", ".join(synonyms))}'
            if opposites:
                line += f'<br/><small>opposite:</small> {escape(", ".join(opposites))}'
            body += paragraph(line)
        return self._headline(self._pronunciation(senses) or entry['ipa'], pos), body

    def _english_equivalents(self, lemma, senses):
        """English words for a Bangla headword, commonest first, without the inflected forms in the source."""
        found = dict(self.equivalents.get(fix_spelling(lemma), {}))
        ranked = []
        for word in found:
            entry = self.english_entry(word)
            if entry and entry['senses']:
                ranked.append((-entry['weight'], word))
        ranked.sort()
        if ranked and ranked[0][0] <= -10:       # next to a common word, one that is never used is noise
            ranked = [r for r in ranked if r[0]]
        ranked = [w for _, w in ranked]
        ranked = [w for w in ranked if not (w.endswith('s') and w[:-1] in ranked)]
        listed = list(dict.fromkeys(m.strip().lower() for s in senses for m in s['meanings'] if m.strip()))
        if not ranked:
            # Nothing to check the old word list against, so keep it, minus forms of words already in it
            known = [w for w in listed if any((self.english_entry(part) or {}).get('senses') for part in w.split())]
            ranked = known or listed or list(found)
        return ranked[:MAX_EQUIVALENTS]

    @staticmethod
    def _glosses(senses):
        """One line per sense, in the source's order."""
        body = ''
        for n, s in enumerate(senses, 1):
            number = f'<b>{n}</b> ' if len(senses) > 1 else ''
            example = f'<br/><i>{escape(s["example"].strip())}</i>' if (s.get('example') or '').strip() else ''
            body += paragraph(f'{number}<b>{escape(", ".join(s["meanings"]))}</b>{example}')
        return body

    def _english_body(self, lemma, senses):
        """The English side of a Bangla headword."""
        wiktionary = [s for s in senses if s.get('source') == 'Wiktionary']
        if wiktionary:                  # written as definitions, so better than a reversed word list
            return self._glosses(wiktionary)
        equivalents = self._english_equivalents(lemma, [s for s in senses if s.get('source') != 'Hunspell'])
        return paragraph(f'<b>{escape(", ".join(equivalents))}</b>') if equivalents else self._meanings(senses)

    def _render_bangla_english(self, lemma, senses):
        body = self._english_body(lemma, senses)
        definition = self.definitions.get(fix_spelling(lemma))
        parsed = parse_bangla_definition(definition, lemma) if definition else None
        pos = self._known_pos(senses)
        if not parsed:
            return self._headline(self._pronunciation(senses), pos), body
        pos = pos or list(dict.fromkeys(BANGLA_POS[p][1] for block, _ in parsed['blocks'] for p in block))
        if len(parsed['origin']) == 1:
            body += paragraph(label(self.labels['origin']) + escape(format_origin(parsed['origin'][0], english=True)), 'label')
        return self._headline(self._pronunciation(senses) or parsed['latin'], pos), body

    def _render_merged(self, lemma, senses):
        """One Bangla entry for both kinds of reader: the English meaning, then the Bangla definition."""
        english = [s for s in senses if s['part'] == 'en']
        bangla = [s for s in senses if s['part'] == 'bn']
        bases = {s['part'][:2]: s for s in senses if s['part'] in ('en-base', 'bn-base')}

        body = self._english_body(lemma, english)
        head, pos = self._pronunciation(english), self._known_pos(english)
        if 'en' in bases:
            base = bases['en']
            kind = 'form of' if base['certain'] else 'may be a form of'
            line = paragraph(f'{kind} <b>{escape(base["lemma"])}</b>: {escape(", ".join(self._english_words(base)))}')
        definitions = []
        for sense in bangla:
            latin, part = self._bangla_body(lemma, sense) if sense.get('source') == 'MuntashirAkon' else ('', self._meanings([sense]))
            head = head or latin or sense.get('pronunciation', '')
            definitions.append(part)
        if 'bn' in bases:
            base = bases['bn']
            words = self._first_definition(base)
            definitions.append(paragraph(f'<b>{escape(base["lemma"])}</b> শব্দের রূপ' + (f': {words}' if words else '')))
        if definitions:
            # A label sets the two languages apart, but only when both are there
            body += (paragraph(label(self.labels['bangla']), 'label') if body else '') + ''.join(definitions)
        if 'en' in bases:
            # The forms of the commonest verbs are nearly always the verb. Others may be chance (দারা is not from দা)
            body = line + body if bases['en']['certain'] else body + line
        return self._headline(head, pos), body

    def _english_words(self, base):
        """A short English meaning of the word that a form belongs to."""
        glosses = [m for s in base['senses'] if s.get('source') == 'Wiktionary' for m in s['meanings']]
        return glosses[:1] or self._english_equivalents(base['lemma'], base['senses'])[:4]

    @staticmethod
    def _first_definition(base):
        """Markup of the first Bangla sense of the word that a form belongs to."""
        for sense in base['senses']:
            if sense.get('source') != 'MuntashirAkon':
                return escape(', '.join(sense['meanings']))
            parsed = parse_bangla_definition(sense['meanings'][0], base['lemma'])
            if parsed:
                return markup_sense(next(t for _, block in parsed['blocks'] for t in block if t), fix_spelling(base['lemma']))
        return ''

    def _render_bangla(self, lemma, senses):
        source = next((s for s in senses if s.get('source') == 'MuntashirAkon'), None)
        if not source:
            return self._headline(self._pronunciation(senses), self._known_pos(senses)), self._meanings(senses)
        latin, body = self._bangla_body(lemma, source)
        return self._headline(latin, []), body

    def _bangla_body(self, lemma, source):
        """Returns (pronunciation, markup) for one definition of the MuntashirAkon dictionary."""
        parsed = parse_bangla_definition(source['meanings'][0], lemma)
        if not parsed:
            return '', fix_spelling(source['meanings'][0])

        plain = fix_spelling(lemma)
        body = ''
        if parsed['variants']:
            body += paragraph(label(self.labels['variant']) + escape(', '.join(parsed['variants'])))
        for pos, block in parsed['blocks']:
            kind = f'<i>{escape(", ".join(BANGLA_POS[p][0] for p in pos))}</i>' if pos else ''
            if len(block) == 1:
                body += paragraph(f'{kind} {markup_sense(block[0], plain)}'.strip())
                continue
            body += paragraph(kind) if kind else ''
            for n, sense in enumerate(block, 1):
                number = ''.join('০১২৩৪৫৬৭৮৯'[int(d)] for d in str(n))
                body += paragraph(f'<b>{number}</b> {markup_sense(sense, plain)}')
        if parsed['origin']:
            origins = '; '.join(format_origin(o) for o in parsed['origin'])
            body += paragraph(label(self.labels['origin']) + escape(origins), 'label')
        phrases = [r for r in parsed['related'] if ' ' in r[0].split(',')[0]]
        related = [r for r in parsed['related'] if r not in phrases]
        body += self._related('phrases', phrases, MAX_PHRASES, plain)
        body += self._related('related', related, MAX_RELATED, plain)
        return parsed['latin'], body

    def _related(self, name, items, limit, headword):
        """Lists items in full up to the limit. Past it, an item with an entry of its own is only named."""
        if not items:
            return ''
        shown, also = [], []
        for item in items:
            own = item[0] and all(w.strip() in self.headwords for w in item[0].split(','))
            (also if len(shown) >= limit and own else shown).append(item)
        out = paragraph(label(self.labels[name]), 'label')
        for words, pos, senses in shown:
            kind = f' <i>{escape(", ".join(BANGLA_POS[p][0] for p in pos))}</i>' if pos else ''
            text = '; '.join(markup_sense(s, headword) for s in senses if s)
            out += paragraph(f'<b>{escape(words)}</b>{kind} {text}'.replace('<b></b>', '').strip())
        if also:
            named = ', '.join(i[0] for i in also[:MAX_ALSO]) + ('…' if len(also) > MAX_ALSO else '')
            out += paragraph(label(self.labels['also']) + escape(named))
        return out


# --- Pages before the first entry -------------------------------------------------------------------

GUIDES = {
    'en-bn': ('How to read an entry', 'run', ' /rʌn/ <i>verb, noun</i>', [
        ('/rʌn/', 'American pronunciation. The mark ˈ comes before the stressed syllable.'),
        ('Bold Bangla', 'The meaning. It always comes first, so you can read it without scrolling.'),
        ('FORMS', 'Irregular forms, such as ran and running.'),
        ('IN ENGLISH', 'How the word is used in English, with examples, similar words and opposites. '
                       'These senses are in order of how common they are, not in the order of the Bangla meanings.'),
        ('form of', 'The basic word that a plural or a past tense belongs to, with its meaning.')]),
    'bn-en': ('How to read an entry', 'অভিব্যক্তি', ' /abhi-byakti/ <i>noun</i>', [
        ('/abhi-byakti/', 'The word in Latin letters.'),
        ('Bold English', 'English equivalents, the most common first.'),
        ('ORIGIN', 'The language the word comes from and how it is formed.')]),
    'bn': ('How to read an entry', 'শৈল', ' /śaila/', [
        ('/śaila/', 'The word in Latin letters.'),
        ('Bold English', 'The English meaning, when there is one. It always comes first.'),
        ('বাংলা অর্থ', 'The definition in Bangla, with numbered senses. Examples are in italics.'),
        ('form of', 'The basic word that this word belongs to, or may belong to, with its meaning.'),
        ('উৎস', 'The language the word comes from and how it is formed.'),
        ('বাগধারা ও প্রয়োগ', 'Idioms and phrases with the word.'),
        ('সম্পর্কিত শব্দ', 'Other words from the same root.')]),
    'bn-bn': ('অভিধান দেখার নিয়ম', 'শৈল', ' /śaila/', [
        ('/śaila/', 'রোমান হরফে শব্দটির বানান।'),
        ('১, ২, ৩', 'আলাদা আলাদা অর্থ। বন্ধনীর ভেতরে বাঁকা হরফে প্রয়োগের উদাহরণ।'),
        ('উৎস', 'শব্দটি কোন ভাষা থেকে এসেছে এবং কীভাবে গঠিত।'),
        ('বাগধারা ও প্রয়োগ', 'শব্দটি দিয়ে তৈরি বাগধারা ও শব্দগুচ্ছ।'),
        ('সম্পর্কিত শব্দ', 'একই মূল থেকে তৈরি অন্য শব্দ।')]),
}

WORDNET_NOTICE = (
    'WordNet 3.0 Copyright 2006 by Princeton University. All rights reserved. THIS SOFTWARE AND DATABASE IS PROVIDED '
    '"AS IS" AND PRINCETON UNIVERSITY MAKES NO REPRESENTATIONS OR WARRANTIES, EXPRESS OR IMPLIED. BY WAY OF EXAMPLE, BUT '
    'NOT LIMITATION, PRINCETON UNIVERSITY MAKES NO REPRESENTATIONS OR WARRANTIES OF MERCHANTABILITY OR FITNESS FOR ANY '
    'PARTICULAR PURPOSE OR THAT THE USE OF THE LICENSED SOFTWARE, DATABASE OR DOCUMENTATION WILL NOT INFRINGE ANY THIRD '
    'PARTY PATENTS, COPYRIGHTS, TRADEMARKS OR OTHER RIGHTS.')

SOURCES = {
    'en-bn': 'MinhasKamal, Ridmik, Aparajeyo, Ankur and Wiktionary (Bangla meanings); Princeton WordNet 3.0 (IN ENGLISH, '
             'FORMS); the CMU Pronouncing Dictionary, Copyright 1993-2008 Carnegie Mellon University (pronunciation).',
    'bn-en': 'Aparajeyo, MinhasKamal, Ridmik, Ankur and Wiktionary (equivalents); MuntashirAkon BanglaDictionary '
             '(pronunciation, word type, origin); Princeton WordNet 3.0 (order of the equivalents).',
    'bn': 'English Wiktionary, by its contributors, CC BY-SA 4.0 (English meanings); Aparajeyo, MinhasKamal, Ridmik and '
          'Ankur (English equivalents); Princeton WordNet 3.0 (order of the equivalents); BoiBhai{definitions}.',
    'bn-bn': 'MuntashirAkon BanglaDictionary, BoiBhai.',
}


def front_matter(direction, title, has_definitions=True):
    """A page that explains the parts of an entry and credits the sources."""
    heading, word, headline, parts = GUIDES[direction]
    rows = ''.join(paragraph(f'<b>{escape(name)}</b> {escape(text)}', 'label') for name, text in parts)
    sources = SOURCES[direction]
    if direction == 'bn':
        sources = sources.format(definitions=' and MuntashirAkon BanglaDictionary (Bangla definitions)' if has_definitions
                                 else ' (Bangla definitions)')
    if direction == 'bn-en' and os.path.exists(os.path.join(ROOT, 'Wiktionary', 'bengali_wiktionary.jsonl')):
        sources += ' English Wiktionary, by its contributors, CC BY-SA 4.0 (meanings and examples).'
    notice = '' if direction == 'bn-bn' else paragraph(f'<small>{escape(WORDNET_NOTICE)}</small>', 'label')
    return f"""<?xml version="1.0" encoding="utf-8"?>
<!DOCTYPE html PUBLIC "-//W3C//DTD XHTML 1.1//EN" "http://www.w3.org/TR/xhtml11/DTD/xhtml11.dtd">
<html xmlns="http://www.w3.org/1999/xhtml">
<head>
    <meta http-equiv="Content-Type" content="text/html; charset=utf-8" />
    <link rel="stylesheet" type="text/css" href="stylesheet.css" />
    <title>{escape(heading)}</title>
</head>
<body>
<h2>{escape(heading)}</h2>
<p><b>{escape(word)}</b>{headline}</p>
{rows}
<hr/>
<p><b>{escape(title)}</b></p>
<p>Sources: {escape(sources)}</p>
{notice}
</body>
</html>
"""
