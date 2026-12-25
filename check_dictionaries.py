#!/usr/bin/env python3
# Copyright (c) 2026 Tahmid
# This software is released under the MIT License.
# See the LICENSE file in the project root for full license details.
"""
Release check: confirms that tapping common inflected words reaches the right headword.

It reads the compiled .mobi files, not the build database, because the Kindle compiler can
drop the whole inflection index and still report success.

Usage: python3 check_dictionaries.py [build_dir]
"""

import glob
import os
import struct
import sys
import unicodedata

NO_INDEX = 0xFFFFFFFF
TAG_INFLECTION_GROUP = 0x2A
TAG_RULE = 0x1A

# Tapped word -> headword it must reach
BANGLA_LOOKUPS = {
    'ভাতের': 'ভাত', 'ভাতে': 'ভাত', 'সন্নিকটে': 'সন্নিকট', 'মানুষের': 'মানুষ', 'মানুষকে': 'মানুষ', 'মানুষগুলোর': 'মানুষ',
    'হাতে': 'হাত', 'দেশের': 'দেশ', 'নদীর': 'নদী', 'বইয়ের': 'বই', 'ছেলেরা': 'ছেলে', 'মায়ের': 'মা',
    'করি': 'করা', 'করছে': 'করা', 'করেছিলেন': 'করা', 'খেয়েছি': 'খাওয়া', 'খাচ্ছে': 'খাওয়া',
    'গেলাম': 'যাওয়া', 'গিয়েছিল': 'যাওয়া', 'শুনেছি': 'শোনা', 'দেখলাম': 'দেখা',
    # Kindle selects the দাঁড়ি along with the last word of a sentence
    'ভাত।': 'ভাত', 'করেছে।': 'করা',
}
OPTIONAL = {'bn-en', 'bn-bn'}   # built only with --separate
LOOKUPS = {
    'en-bn': {
        'walked': 'walk', 'children': 'child', 'stopped': 'stop', 'cities': 'city',
        'went': 'go', 'books': 'book', 'armouries': 'armoury',
    },
    'bn': BANGLA_LOOKUPS,
    'bn-en': BANGLA_LOOKUPS,
    'bn-bn': BANGLA_LOOKUPS,
}


def canonical(text):
    return unicodedata.normalize('NFC', text).lower()


def read_varint(data, pos):
    """Reads a big-endian 7-bit integer whose last byte has the high bit set."""
    value = 0
    while True:
        byte = data[pos]
        pos += 1
        value = (value << 7) | (byte & 0x7F)
        if byte & 0x80:
            return value, pos


class IndexReader:
    """Reads one INDX structure: a header record followed by its data records."""

    def __init__(self, records, first):
        header = records[first]
        if header[:4] != b'INDX':
            raise ValueError(f"record {first} is not an index")
        tag_start, = struct.unpack_from('>L', header, 4)
        record_count, = struct.unpack_from('>L', header, 24)
        self.total, = struct.unpack_from('>L', header, 36)
        encoding, = struct.unpack_from('>L', header, 28)
        self.wide, char_count, _, char_table = struct.unpack_from('>4L', header, 0xA4)
        self.chars = None
        if encoding == 0xFDEA and char_count:
            self.chars = struct.unpack_from(f'>{char_count}H', header, char_table + 4)

        tag_len, self.control_bytes = struct.unpack_from('>2L', header, tag_start + 4)
        self.tags = [tuple(header[tag_start + i:tag_start + i + 4]) for i in range(12, tag_len, 4)]

        self.entries = []  # (record, start, end)
        for record in records[first + 1:first + 1 + record_count]:
            table, count = struct.unpack_from('>2L', record, 20)
            starts = list(struct.unpack_from(f'>{count}H', record, table + 4)) + [table]
            self.entries.extend((record, starts[i], starts[i + 1]) for i in range(count))

    def label(self, number):
        record, start, _ = self.entries[number]
        return record[start + 1:start + 1 + record[start]]

    def text(self, number):
        raw = self.label(number)
        if self.chars is None:
            return raw.decode('utf-8', 'replace')
        codes = struct.unpack(f'>{len(raw) // 2}H', raw) if self.wide == 0 else raw
        return ''.join(chr(self.chars[c] if c < len(self.chars) else c) for c in codes)

    def values(self, number, wanted):
        """Returns the values stored for one tag of an entry."""
        record, start, _ = self.entries[number]
        control = start + 1 + record[start]
        pos = control + self.control_bytes
        plan = []
        for tag, per_entry, mask, end in self.tags:
            if end:
                control += 1
                continue
            bits = record[control] & mask
            if not bits:
                continue
            if bits == mask and bin(mask).count('1') > 1:
                size, pos = read_varint(record, pos)
                plan.append((tag, None, size))
            else:
                plan.append((tag, bits // (mask & -mask) * per_entry, None))
        for tag, count, size in plan:
            found = []
            stop = pos + size if size is not None else None
            while (pos < stop) if stop is not None else (len(found) < count):
                value, pos = read_varint(record, pos)
                found.append(value)
            if tag == wanted:
                return found
        return []


def apply_rule(headword, rule):
    """Applies a compiled inflection rule to the UTF-8 bytes of a headword."""
    word = bytearray(headword)
    mode, pos = None, len(word)
    for byte in rule:
        if byte in (1, 2, 3, 4):
            at_start = byte in (1, 4)
            if mode is None or (mode in (1, 4)) != at_start:
                pos = 0 if at_start else len(word)
            mode = byte
        elif 0x0A <= byte <= 0x13:
            if mode not in (2, 3):
                mode, pos = 2, len(word)
            pos -= byte - 0x0A
        elif mode == 1:
            word.insert(pos, byte)
            pos += 1
        elif mode == 2:
            word.insert(pos, byte)
        elif mode == 3:
            pos -= 1
            del word[pos]
        elif mode == 4:
            del word[pos]
        else:
            raise ValueError("unknown inflection rule")
    return bytes(word)


def read_records(path):
    with open(path, 'rb') as f:
        data = f.read()
    count, = struct.unpack_from('>H', data, 76)
    offsets = [struct.unpack_from('>L', data, 78 + 8 * i)[0] for i in range(count)] + [len(data)]
    return [data[offsets[i]:offsets[i + 1]] for i in range(count)]


class Dictionary:
    """The headword index and inflection index of a compiled .mobi dictionary."""

    def __init__(self, path):
        records = read_records(path)
        headword_index, inflection_index = struct.unpack_from('>2L', records[0], 0x28)
        if headword_index == NO_INDEX:
            raise ValueError("the file has no headword index")
        self.headwords = IndexReader(records, headword_index)
        self.inflections = None
        if inflection_index != NO_INDEX:
            self.inflections = IndexReader(records, inflection_index)

        self.positions = {}
        for number in range(len(self.headwords.entries)):
            self.positions.setdefault(canonical(self.headwords.text(number)), []).append(number)

    def forms(self, number):
        """Returns every inflected form that redirects to one headword entry."""
        found = set()
        if self.inflections is None:
            return found
        # Rules are written against the UTF-8 headword, whatever encoding the headword index uses
        headword = self.headwords.text(number).encode('utf-8')
        for group in self.headwords.values(number, TAG_INFLECTION_GROUP):
            for rule in self.inflections.values(group, TAG_RULE):
                word = apply_rule(headword, self.inflections.label(rule))
                found.add(canonical(word.decode('utf-8', 'replace')))
        return found

    def reaches(self, tapped, headword):
        return any(canonical(tapped) in self.forms(n) for n in self.positions.get(canonical(headword), []))


def check_file(path, lookups):
    """Returns a list of problems found in one compiled dictionary."""
    dictionary = Dictionary(path)
    if dictionary.inflections is None:
        return ["the compiler left out the inflection index, so no inflected word can be looked up"]
    return [f"tapping '{tapped}' does not reach '{headword}'"
            for tapped, headword in lookups.items()
            if canonical(tapped) not in dictionary.positions and not dictionary.reaches(tapped, headword)]


def describe(path):
    """The figures that decide how much work a lookup is, to compare one build with another."""
    dictionary = Dictionary(path)
    lists = sum(1 for n in range(len(dictionary.inflections.entries)) if dictionary.inflections.values(n, TAG_RULE))
    return (f"{os.path.getsize(path) / 1e6:.1f} MB, {len(dictionary.headwords.entries):,} headwords, "
            f"{lists:,} lists of word forms")


def main():
    build_dir = sys.argv[1] if len(sys.argv) > 1 else 'build'
    failed = False
    for direction, lookups in LOOKUPS.items():
        if direction in OPTIONAL and not os.path.isdir(os.path.join(build_dir, direction)):
            continue
        paths = glob.glob(os.path.join(build_dir, direction, '*.mobi'))
        if not paths:
            print(f"FAIL {direction}: no .mobi file in {os.path.join(build_dir, direction)}")
            failed = True
        for path in paths:
            problems = check_file(path, lookups)
            for problem in problems:
                print(f"FAIL {direction}: {problem}")
            if not problems:
                print(f"OK   {direction}: all {len(lookups)} inflected words can be looked up")
                print(f"     {direction}: {describe(path)}")
            failed = failed or bool(problems)
    return 1 if failed else 0


if __name__ == '__main__':
    sys.exit(main())
