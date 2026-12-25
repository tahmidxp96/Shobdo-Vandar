import json
import os
import sqlite3
import sys
import tempfile
import unittest
import xml.etree.ElementTree as ET

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

import kindle_dictionary_builder as builder
from bangla_merge import merged_rows
from entry_layout import EntryLayout, fix_spelling

HAND = '<p>হাত [ hāta ] বি. দেহের অঙ্গ।[প্রাকৃ. হত্থ]।</p>'
HILLY = '<p>পাহাড়ে [ pāhāḍē ] বিণ. পর্বতময়।</p>'


class TestMergedBangla(unittest.TestCase):
    def build(self, records, without=()):
        """Returns {headword: (senses, forms, markup)} of the merged dictionary."""
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        db = os.path.join(folder.name, 'test.db')
        builder.init_database(db)
        conn = sqlite3.connect(db)
        self.addCleanup(conn.close)
        conn.executemany(
            "INSERT INTO source_ingestion (source_name, source_license, headword_raw, lookup_direction, pos_raw, sense_text_raw) "
            "VALUES (?, '', ?, ?, ?, ?)", [r for r in records if r[0] not in without])
        conn.commit()
        builder._build_master_lexicon_impl(conn)
        rows = merged_rows(conn, fix_spelling, builder.extract_bangla_pos,
                           builder.BanglaMorphologyEngine.generate_inflections, builder.common_verb_forms())
        layout = EntryLayout('bn', db)
        entries = {}
        for lemma, senses, forms in rows:
            head, body = layout.render(lemma, senses)
            ET.fromstring(f'<root>{head}{body}</root>')
            entries[lemma] = (senses, forms, body)
        self.assertEqual(len(entries), len(rows))
        return entries

    RECORDS = [
        ('Wiktionary', 'হাত', 'bn-en', 'noun', 'hand'),
        ('MuntashirAkon', 'হাত', 'bn-bn', None, HAND),
        ('Wiktionary', 'পাহাড়', 'bn-en', 'noun', 'hill'),
        ('MuntashirAkon', 'পাহাড়ে', 'bn-bn', None, HILLY),
        ('Aparajeyo', 'হাতের', 'bn-en', None, 'MANUAL'),
        ('Wiktionary', 'নেওয়া', 'bn-en', 'verb', 'to take'),
        ('MuntashirAkon', 'নাও', 'bn-bn', None, '<p>নাও [ nāō ] বি. নৌকা।</p>'),
    ]

    def test_english_comes_before_bangla(self):
        _, forms, body = self.build(self.RECORDS)['হাত']
        self.assertTrue(body.startswith('<div><b>hand</b>'))
        self.assertLess(body.index('hand'), body.index('বাংলা অর্থ'))
        self.assertLess(body.index('বাংলা অর্থ'), body.index('দেহের অঙ্গ'))
        self.assertIn('হাতে', forms)

    def test_spellings_of_one_word_share_an_entry(self):
        entries = self.build([('Aparajeyo', 'অহ\u09c7\u09be', 'bn-en', None, 'OH'),
                              ('MuntashirAkon', 'অহ\u09cb', 'bn-bn', None, '<p>অহো [ ahō ] অব্য. বিস্ময়সূচক।</p>')])
        self.assertEqual(list(entries), ['অহ\u09cb'])
        self.assertEqual([s['part'] for s in entries['অহ\u09cb'][0]], ['en', 'bn'])

    def test_missing_side_comes_from_the_base_word(self):
        entries = self.build(self.RECORDS)
        hilly, boat = entries[fix_spelling('পাহাড়ে')][2], entries['নাও'][2]
        self.assertLess(hilly.index('পর্বতময়'.replace('\u09af\u09bc', '\u09df')), hilly.index('may be a form of'))
        self.assertIn('hill', hilly)
        # A form of a very common verb names the verb first
        self.assertTrue(boat.startswith('<div>form of'))
        self.assertIn('to take', boat)
        self.assertIn('শব্দের রূপ: দেহের অঙ্গ', entries['হাতের'][2])

    def test_bangla_definitions_can_be_left_out(self):
        entries = self.build(self.RECORDS, without=['MuntashirAkon'])
        self.assertNotIn('নাও', entries)
        self.assertEqual(entries['হাত'][2], '<div><b>hand</b></div>')


if __name__ == '__main__':
    unittest.main()
