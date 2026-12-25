"""
Joins the Bangla-English and Bangla-Bangla entries of the lexicon into one entry per headword.

A Kindle uses one dictionary at a time for each book language, so a reader of Bangla books had to switch between
the two. In the merged dictionary (direction 'bn') a tap shows the English meaning first, then the Bangla definition.

Each sense gets a 'part': 'en' or 'bn' for the side it belongs to. When an entry lacks one side and its spelling is
also a form of a word that has it, an 'en-base' or 'bn-base' sense names that word. Without it the merge would hide
meanings: Kindle opens the entry of an exact match, so পাহাড়ে with a Bangla entry only would no longer lead to "hill".
"""
import json

SIDES = {'bn-en': 'en', 'bn-bn': 'bn'}


def merged_rows(conn, spelling_key, definition_pos, inflect, verb_forms):
    """
    Returns (lemma, senses, inflections) for every headword of either Bangla dictionary, sorted by headword.

    spelling_key maps the spellings of one word to one string, definition_pos finds the word types in a Bangla
    definition, and inflect(lemma, pos) lists the forms of a word. verb_forms maps each form of the commonest verbs to
    those verbs; the Bangla-English entries have already given such forms up to the verb.
    """
    entries = {}
    query = """SELECT lemma, pos, senses_json, inflections_json FROM master_lexicon
               WHERE lookup_direction = ? ORDER BY LOWER(lemma), lemma"""
    for direction, side in SIDES.items():
        for lemma, pos, senses_json, inflections_json in conn.execute(query, (direction,)):
            entry = entries.setdefault(spelling_key(lemma), {'pos': {}, 'en': [], 'bn': [], 'forms': {}})
            seen = [s['meanings'] for s in entry[side]]
            entry[side] += [dict(s, part=side) for s in json.loads(senses_json) if s['meanings'] not in seen]
            entry['pos'].update((p, None) for p in (pos or '').split(', ') if p not in ('', 'unk'))
            entry['forms'].setdefault(side, set()).update(json.loads(inflections_json or '[]'))

    for lemma, entry in entries.items():
        for sense in entry['bn']:
            entry['pos'].update((p.strip(), None) for p in (definition_pos(sense['meanings'][0]) or '').split(',') if p.strip())
        # Listed afresh and never re-sorted: the Kindle compiler shares equal lists, which keeps the index small
        forms = inflect(lemma, ', '.join(entry['pos']))
        if 'en' in entry['forms']:
            kept = entry['forms']['en']
            forms = [f for f in forms if f in kept or f not in verb_forms or lemma in verb_forms[f]]
        entry['forms'] = forms

    bases = _bases(entries, verb_forms)
    rows = []
    for lemma, entry in sorted(entries.items(), key=lambda item: item[0].lower()):
        senses = entry['en'] + entry['bn']
        for side in SIDES.values():
            if not entry[side] and (lemma, side) in bases:
                base = bases[lemma, side]
                senses.append({'part': f'{side}-base', 'lemma': base, 'senses': entries[base][side],
                               'certain': base in verb_forms.get(lemma, []), 'source': 'Merged', 'meanings': []})
        rows.append((lemma, senses, entry['forms']))
    return rows


def _bases(entries, verb_forms):
    """Maps (headword, side) to the word it may be a form of, for the sides that a word could supply."""
    found = {}
    for base, entry in entries.items():
        for form in entry['forms']:
            if form not in entries:
                continue
            for side in SIDES.values():
                if entry[side] and not entries[form][side]:
                    # A common verb wins, then the longest word, which leaves the shortest ending to explain
                    rank = (base in verb_forms.get(form, []), len(base), base)
                    found[form, side] = max(found.get((form, side), rank), rank)
    return {key: rank[-1] for key, rank in found.items()}
