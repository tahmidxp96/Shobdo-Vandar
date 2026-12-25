import json
import os
import sqlite3
import sys
import tempfile
import unittest
import xml.etree.ElementTree as ET

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

import entry_layout
from entry_layout import EntryLayout, fix_spelling, format_origin, parse_bangla_definition, split_senses

SHOILO = ('<p>শৈল [ śaila ] বি. পর্বত।</p><p>☐ বিণ. 1 শিলাসম্বন্ধীয়; 2 শিলাজাত।</p><p> [সং. শিলা + অ]।</p>'
          '<p>শৈলজ বিণ. পর্বতজাত।</p><p>শৈলজা বিণ. (স্ত্রী.) পর্বতে জাতা।</p><p>☐ বি. পার্বতী।</p>')


def meaning(*words, **extra):
    return dict({'pos': 'unk', 'meanings': list(words), 'source': 'Ridmik'}, **extra)


class LayoutCase(unittest.TestCase):
    def render(self, layout, lemma, senses):
        head, body = layout.render(lemma, senses)
        ET.fromstring(f'<root>{head}{body}</root>')     # kindlegen needs well-formed markup
        return head, body


class TestEnglishBangla(LayoutCase):
    @classmethod
    def setUpClass(cls):
        cls.layout = EntryLayout('en-bn')

    def test_bangla_meaning_comes_first(self):
        head, body = self.render(self.layout, 'happy', [meaning('সুখী'), meaning('আনন্দময়')])
        self.assertIn('/ˈhæpi/', head)
        self.assertIn('adjective', head)
        self.assertTrue(body.startswith('<div><b>সুখী, আনন্দময়</b></div>'))
        self.assertIn('happier, happiest', body)
        self.assertIn('<small>opposite:</small> unhappy', body)

    def test_inflected_headword_names_its_base(self):
        for word, base in (('walked', 'walk'), ('mice', 'mouse'), ('shipped', 'ship'), ('cities', 'city'), ('recited', 'recite'), ('notates', 'notate')):
            self.assertEqual(self.layout.base_form(word), base)
        self.assertIsNone(self.layout.base_form('happiness'))

    def test_common_noun_beats_famous_name(self):
        self.assertIn('travels by foot', self.layout.english_entry('walker')['senses'][0][1])

    def test_unknown_word_and_missing_meaning(self):
        self.assertEqual(self.render(self.layout, 'zzxq', [meaning('ক & খ')]), ('', '<div><b>ক &amp; খ</b></div>'))
        self.assertIn('IN ENGLISH', self.render(self.layout, 'happy', [])[1])

    def test_no_symbols_that_kindle_fonts_lack(self):
        body = self.render(self.layout, 'run', [meaning('দৌড়ানো', context='move', example_en='Run!', example_bn='দৌড়াও!')])[1]
        self.assertNotRegex(body, '[\u2190-\u21ff\u2600-\u27bf\U0001f000-\U0001ffff]')


class TestBanglaDefinitions(LayoutCase):
    def test_sections(self):
        entry = parse_bangla_definition(SHOILO, 'শৈল')
        self.assertEqual(entry['latin'], 'śaila')
        self.assertEqual(entry['blocks'], [(['বি'], ['পর্বত।']), (['বিণ'], [fix_spelling('শিলাসম্বন্ধীয়'), 'শিলাজাত।'])])
        self.assertEqual(entry['origin'], ['সং. শিলা + অ'])
        self.assertEqual([r[0] for r in entry['related']], ['শৈলজ', 'শৈলজা', ''])

    def test_abbreviations_are_spelled_out(self):
        _, body = self.render(EntryLayout('bn-bn'), 'শৈল', [meaning(SHOILO, source='MuntashirAkon')])
        for text in ('বিশেষ্য', 'বিশেষণ', 'সংস্কৃত শিলা + অ', '(স্ত্রীলিঙ্গ)', 'সম্পর্কিত শব্দ'):
            self.assertIn(text, body)
        self.assertNotIn('বিণ.', body)

    def test_unusual_definition_is_kept_whole(self):
        raw = '<p>কোনো নিয়ম না মানা লেখা</p>'
        self.assertEqual(EntryLayout('bn-bn').render('কোনো', [meaning(raw, source='MuntashirAkon')])[1], fix_spelling(raw))

    def test_long_phrase_lists_are_capped(self):
        layout = EntryLayout('bn-bn')
        phrases = [f'হাত {c}কা' for c in 'কখগঘচছজঝটঠডঢতথদধনপফব']
        layout.headwords = set(phrases)
        raw = '<p>হাত [ hāta ] বি. কর।</p>' + ''.join(f'<p>{p} ক্রি. অর্থ।</p>' for p in phrases)
        _, body = self.render(layout, 'হাত', [meaning(raw, source='MuntashirAkon')])
        self.assertEqual(body.count(' অর্থ</div>'), entry_layout.MAX_PHRASES)
        self.assertIn(phrases[-1], body)

    def test_sense_numbers(self):
        self.assertEqual(split_senses('১. এক; ২. ৫ টাকা; ৩. তিন'), ['এক', '৫ টাকা', 'তিন'])
        self.assertEqual(split_senses('৪৫৪ গ্রাম'), ['৪৫৪ গ্রাম'])

    def test_origin_suffix_is_not_a_language(self):
        self.assertEqual(format_origin('বাং. √ কর্ + আ', english=True), 'Bangla √কর্ + আ')
        self.assertEqual(format_origin('আ. কিতাব', english=True), 'Arabic কিতাব')

    def test_spelling_repair(self):
        self.assertEqual(fix_spelling('স্হান উত্পন্ন হঠাত্'), 'স্থান উৎপন্ন হঠাৎ')
        self.assertEqual(fix_spelling('পা\u09af\u09bc'), 'পা\u09df')
        self.assertEqual(fix_spelling('পত্র সত্তা'), 'পত্র সত্তা')


class TestBanglaEnglish(LayoutCase):
    def test_equivalents_come_from_the_english_sources(self):
        with tempfile.TemporaryDirectory() as folder:
            db = os.path.join(folder, 'lexicon.db')
            conn = sqlite3.connect(db)
            conn.execute('CREATE TABLE source_ingestion (source_name, headword_raw, lookup_direction, sense_text_raw)')
            conn.executemany('INSERT INTO source_ingestion VALUES (?, ?, ?, ?)', [
                ('Ridmik', 'arm', 'en-bn', 'হাত, বাহু'), ('Ridmik', 'hand', 'en-bn', 'হাত'), ('Ridmik', 'hands', 'en-bn', 'হাত'),
                ('MuntashirAkon', 'হাত', 'bn-bn', '<p>হাত [ hāta ] বি. কর।</p><p>[সং. হস্ত]।</p>')])
            conn.commit()
            conn.close()
            head, body = self.render(EntryLayout('bn-en', db), 'হাত', [meaning('UNHANDED')])
        self.assertEqual(head, ' /hāta/ <i>noun</i>')
        self.assertTrue(body.startswith('<div><b>hand, arm</b></div>'), body)
        self.assertIn('Sanskrit হস্ত', body)

    def test_wiktionary_meanings_replace_the_reversed_list(self):
        layout = EntryLayout('bn-en')
        layout.equivalents = {'নিয়ে': {'about': None}}
        senses = [meaning('form of নেওয়া: to take', source='Wiktionary', pos='verb', pronunciation='niẏe'),
                  meaning('with', source='Wiktionary', pos='postposition', example='তাকে নিয়ে – with them')]
        head, body = self.render(layout, 'নিয়ে', senses)
        self.assertEqual(head, ' /niẏe/ <i>verb, postposition</i>')
        self.assertTrue(body.startswith('<div><b>1</b> <b>form of নেওয়া: to take</b></div>'), body)
        self.assertIn('<i>তাকে নিয়ে – with them</i>', body)
        self.assertNotIn('about', body)


if __name__ == '__main__':
    unittest.main()
