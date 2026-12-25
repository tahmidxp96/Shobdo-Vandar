import sys
import os
import unittest
import json
import sqlite3
import tempfile
import xml.etree.ElementTree as ET

# Add project root to path to import kindle_dictionary_builder
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from kindle_dictionary_builder import (
    BanglaNormalizer,
    EnglishMorphologyEngine,
    BanglaMorphologyEngine,
    extract_bangla_pos,
    xml_escape_attr,
    KindleDictionaryCompiler,
    get_project_version
)

import kindle_dictionary_builder
from check_dictionaries import apply_rule
from tools.build_wiktionary import convert


class TestBanglaNormalizer(unittest.TestCase):
    def test_nfc_standardization(self):
        # 1. Test standard NFC decomposition merging (Nuqta + Ra -> Rra)
        decomposed = "\u09b0\u09bc" # র + ়
        normalized = BanglaNormalizer.normalize(decomposed)
        self.assertEqual(normalized, "\u09dc") # ড়

    def test_custom_vowel_merges(self):
        # 2. Test composite vowel conversion (E-kar + Aa-kar -> O-kar)
        decomposed_o = "\u09c7\u09be"
        normalized_o = BanglaNormalizer.normalize(decomposed_o)
        self.assertEqual(normalized_o, "\u09cb") # ো (O-kar)
        
        decomposed_ou = "\u09c7\u09d7"
        normalized_ou = BanglaNormalizer.normalize(decomposed_ou)
        self.assertEqual(normalized_ou, "\u09cc") # ৌ (Ou-kar)

    def test_punc_and_whitespace_strip(self):
        # 3. Test removal of brackets, quotes, and punctuation
        raw = " (হিতৈষী) ।"
        self.assertEqual(BanglaNormalizer.normalize(raw), "হিতৈষী")

    def test_headword_repair(self):
        for wrong, right in {"অকস্মাত্": "অকস্মাৎ", "উত্পন্ন": "উৎপন্ন", "স্হান": "স্থান", "পত্র": "পত্র", "উত্তর": "উত্তর"}.items():
            self.assertEqual(BanglaNormalizer.repair_headword(wrong), right)


class TestEnglishMorphologyEngine(unittest.TestCase):
    def test_regular_inflections(self):
        # Test regular verb forms
        forms = EnglishMorphologyEngine.generate_inflections("walk", "verb")
        self.assertIn("walks", forms)
        self.assertIn("walking", forms)
        self.assertIn("walked", forms)
        
        # Test regular noun forms
        forms = EnglishMorphologyEngine.generate_inflections("cat", "noun")
        self.assertIn("cats", forms)

    def test_irregular_overrides(self):
        # Test irregular verb override mapping
        forms = EnglishMorphologyEngine.generate_inflections("see", "verb")
        self.assertIn("saw", forms)
        self.assertIn("seen", forms)
        self.assertIn("sees", forms)
        self.assertNotIn("seeed", forms) # Ensure default regular suffix isn't generated
        
        # Test irregular noun override mapping
        forms = EnglishMorphologyEngine.generate_inflections("child", "noun")
        self.assertEqual(forms, ["children"])

    def test_spelling_rules(self):
        forms = EnglishMorphologyEngine.generate_inflections("stop", "verb")
        self.assertEqual(forms, ["stopped", "stopping", "stops"])
        self.assertIn("beliefs", EnglishMorphologyEngine.generate_inflections("belief", "noun"))
        self.assertNotIn("believes", EnglishMorphologyEngine.generate_inflections("belief", "noun"))

    def test_unknown_pos(self):
        # Most sources give no POS, so both noun and verb forms are needed
        forms = EnglishMorphologyEngine.generate_inflections("walk", "unk")
        self.assertIn("walked", forms)
        self.assertIn("walks", forms)
        self.assertEqual(EnglishMorphologyEngine.generate_inflections("quickly", "unk"), [])

    def test_adjective_length_limit(self):
        # Short adjectives should take suffixes
        short_forms = EnglishMorphologyEngine.generate_inflections("tall", "adjective")
        self.assertIn("taller", short_forms)
        self.assertIn("tallest", short_forms)
        
        # Long adjectives should NOT take suffixes
        long_forms = EnglishMorphologyEngine.generate_inflections("benevolent", "adjective")
        self.assertEqual(long_forms, [])


class TestBanglaMorphologyEngine(unittest.TestCase):
    def assertForms(self, lemma, pos, expected):
        forms = {BanglaNormalizer.compose_nuqta(f) for f in BanglaMorphologyEngine.generate_inflections(lemma, pos)}
        for form in expected.split():
            self.assertIn(BanglaNormalizer.compose_nuqta(form), forms, f"{lemma} should produce {form}")
        return forms

    def test_nominal_suffixes(self):
        self.assertForms("মানুষ", "noun", "মানুষটি মানুষগুলো মানুষকে মানুষের মানুষেরা মানুষদের")
        self.assertForms("সন্নিকট", None, "সন্নিকটে")
        self.assertForms("ছেলে", None, "ছেলের ছেলেরা ছেলেকে")
        self.assertForms("ঢাকা", None, "ঢাকার ঢাকায়")
        self.assertForms("বই", None, "বইয়ের বইটি")
        self.assertForms("মা", None, "মায়ের মাকে")
        self.assertForms("ভবিষ্যৎ", None, "ভবিষ্যতে ভবিষ্যতের")
        self.assertForms("রং", None, "রঙের")

    def test_vowel_endings_use_dependent_signs(self):
        forms = self.assertForms("ভাত", "noun", "ভাতের ভাতে")
        self.assertNotIn("ভাতএর", forms)
        self.assertNotIn("ভাতএ", forms)

    def test_verb_conjugations(self):
        forms = self.assertForms("করা", "verb", "করি করছি করছে করেছিলেন করবে করলেন করুন করার করিয়াছিল")
        self.assertNotIn("করাগুলো", forms)  # Noun suffixes should be blocked for verbs
        self.assertForms("শোনা", "verb", "শুনি শোনে শুনেছি শুনছে")
        self.assertForms("লেখা", "verb", "লিখি লেখে লিখেছেন")
        self.assertForms("রাখা", "verb", "রেখে রেখেছে রাখল")
        self.assertForms("আসা", "verb", "এসেছে এলো আসবে")
        self.assertForms("দেখানো", "verb", "দেখায় দেখাচ্ছে দেখিয়েছে")

    def test_verb_conjugations_wa_ending(self):
        self.assertForms("খাওয়া", "ক্রিয়া", "খাই খায় খাব খেলাম খেতে খেয়েছি খাচ্ছে")
        self.assertForms("যাওয়া", "verb", "গেলাম গিয়েছিল যাচ্ছে যেতে")
        self.assertForms("দেওয়া", "verb", "দেয় দিয়েছে দিচ্ছে দেবে দাও")
        self.assertForms("হওয়া", "verb", "হয় হয়েছে হচ্ছে হবে হলো")
        self.assertForms("ধোয়া", "verb", "ধুয়ে ধোয় ধুচ্ছে")

    def test_both_unicode_spellings_of_an_ending(self):
        forms = BanglaMorphologyEngine.generate_inflections("ঢাকা", "noun")
        self.assertIn("ঢাকা\u09df", forms)
        self.assertIn("ঢাকা\u09af\u09bc", forms)

    def test_sentence_final_danda(self):
        # Kindle selects "ভাত।" at the end of a sentence
        self.assertForms("ভাত", "noun", "ভাত। ভাতের।")
        self.assertForms("করা", "verb", "করা। করেছে।")
        self.assertForms("কিন্তু", "অব্য.", "কিন্তু।")

    def test_pos_from_definition(self):
        self.assertEqual(extract_bangla_pos("<p>করা [ karā ] ক্রি.<br /> ১. সাধন করা ☐ বিণ. কৃত"), "ক্রি., বিণ.")
        self.assertEqual(extract_bangla_pos("আচকা [ ācakā ] ক্রি. বিণ. হঠাত্"), "ক্রি-বিণ.")
        self.assertEqual(extract_bangla_pos("কোনো চিহ্ন নেই"), "")


class TestInflectionRules(unittest.TestCase):
    def test_apply_rule(self):
        # Rules as kindlegen writes them: insert at the start, then delete the headword
        self.assertEqual(apply_rule(b"run", b"\x01ran\x04run"), b"ran")
        self.assertEqual(apply_rule(b"walk", b"\x02de"), b"walked")


class TestXmlFormatting(unittest.TestCase):
    def test_xml_attribute_quote_escaping(self):
        # Ensure quotes inside attributes are escaped properly
        raw = 'inch"'
        escaped = xml_escape_attr(raw)
        self.assertEqual(escaped, "inch&quot;")

    def test_render_entry_xhtml_nesting(self):
        # Set up a compiler instance
        compiler = KindleDictionaryCompiler(output_dir="./build/test-build", direction="en-bn")
        
        # Render a mockup entry
        senses = [{'sense_id': 1, 'pos': 'noun', 'meanings': ['বিড়াল']}]
        inflections = ['cats']
        entry_xhtml = compiler.render_entry_xhtml("cat", "noun", senses, inflections)
        
        # Parse output and verify well-formed XML structure
        # Since it is a fragment, wrap it in a root tag
        wrapped_fragment = f"<root xmlns:idx='http://www.amazon.com/xmlns/idx'>{entry_xhtml}</root>"
        root = ET.fromstring(wrapped_fragment)
        
        # Find idx:entry -> idx:short -> idx:orth
        namespaces = {'idx': 'http://www.amazon.com/xmlns/idx'}
        entry = root.find('.//idx:entry', namespaces)
        self.assertIsNotNone(entry)
        
        short = entry.find('.//idx:short', namespaces)
        self.assertIsNotNone(short)
        
        orth = short.find('.//idx:orth', namespaces)
        self.assertIsNotNone(orth)
        
        # Amazon requires idx:infl inside idx:orth. Anywhere else, kindlegen drops the inflections
        # without an error: https://kdp.amazon.com/en_US/help/topic/G2HXJS944GL88DNV
        self.assertIsNotNone(orth.find('./idx:infl/idx:iform', namespaces))
        self.assertIsNone(short.find('./idx:infl', namespaces))


class TestWiktionary(unittest.TestCase):
    def test_conversion(self):
        records = [
            {'word': 'গোয়াল', 'pos': 'noun', 'senses': [{'glosses': ['cowshed.']}]},
            {'word': 'গোহাল', 'pos': 'noun', 'forms': [{'form': 'gōhal', 'tags': ['romanization']}],
             'senses': [{'glosses': ['alternative form of গোয়াল (gōẇal)'], 'alt_of': [{'word': 'গোয়াল'}],
                         'tags': ['alt-of', 'archaic']}]},
            {'word': '-টি', 'pos': 'suffix', 'senses': [{'glosses': ['the']}]},
            {'word': 'বই', 'pos': 'noun', 'senses': [{'glosses': ['book'], 'examples': [
                {'type': 'quotation', 'text': 'ক', 'english': 'from a novel'},
                {'type': 'example', 'text': 'বই আছে।', 'english': 'There is a book.'}]}]},
        ]
        entries = {e['word']: e for e in convert(records)}
        cowshed = BanglaNormalizer.repair_headword('গোয়াল')
        self.assertEqual(set(entries), {cowshed, 'গোহাল', 'বই'})
        self.assertEqual(entries[cowshed]['senses'], [{'gloss': 'cowshed'}])
        self.assertEqual(entries['গোহাল']['latin'], 'gōhal')
        self.assertEqual(entries['গোহাল']['senses'][0]['gloss'], f'(archaic) alternative form of {cowshed} (gōẇal): cowshed')
        self.assertEqual(entries['বই']['senses'][0]['example'], 'বই আছে। – There is a book.')

    def test_verb_named_in_entries_spelled_like_its_form(self):
        def sense(text):
            return [{'sense_id': 1, 'meanings': [text]}]
        # Headwords in the lexicon use the single code point for the last letter of these words
        take, taking = 'নেও\u09dfা', 'নি\u09dfে'
        entries = {take: sense('to take'), taking: sense('with'), 'নিলাম': sense('auction')}
        kindle_dictionary_builder.add_verb_form_senses(entries, {'নিলাম'})
        self.assertEqual([s['meanings'][0] for s in entries['নিলাম']], [f'form of {take}: to take', 'auction'])
        self.assertEqual([s['meanings'][0] for s in entries[taking]], ['with', f'form of {take}: to take'])
        self.assertEqual([s['sense_id'] for s in entries[taking]], [1, 2])
        self.assertEqual(len(entries[take]), 1)

    def test_merge_prefers_wiktionary_and_joins_spellings(self):
        with tempfile.TemporaryDirectory() as folder:
            db = os.path.join(folder, 'test.db')
            kindle_dictionary_builder.init_database(db)
            conn = sqlite3.connect(db)
            conn.executemany(
                "INSERT INTO source_ingestion (source_name, source_license, headword_raw, lookup_direction, pos_raw, "
                "sense_text_raw, example_raw) VALUES (?, '', ?, 'bn-en', ?, ?, ?)", [
                    ('Aparajeyo', 'ভাত', None, 'CHOPSUEY', None),
                    ('Wiktionary', 'ভাত', 'noun', 'cooked rice; boiled rice, as a meal', 'pron: bhat | '),
                    ('Aparajeyo', 'আকাশ', None, 'SKY', None)])
            conn.commit()
            kindle_dictionary_builder._build_master_lexicon_impl(conn)
            rows = {w: json.loads(s) for w, s in conn.execute("SELECT lemma, senses_json FROM master_lexicon")}
            conn.close()
        self.assertEqual([s['meanings'] for s in rows['ভাত']], [['cooked rice; boiled rice, as a meal']])
        self.assertEqual(rows['ভাত'][0]['pronunciation'], 'bhat')
        self.assertEqual(rows['আকাশ'][0]['meanings'], ['SKY'])


if __name__ == '__main__':
    unittest.main()
