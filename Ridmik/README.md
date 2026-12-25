# Ridmik Dictionary Staging 📚🇧🇩

This folder holds the English-to-Bangla word database of **Ridmik Dictionary**, an open-source Android app.

---

## ⚖️ License & Attribution

* **Original Creator/Author:** Rafi Kamal
* **Original Project:** [rafi-kamal/Bangla-Dictionary](https://github.com/rafi-kamal/Bangla-Dictionary). The `dictionary` file here is identical to its `assets/dictionary`. Its README says it is based on Ankur's dictionary database.
* **License:** GNU General Public License, version 2 (GPL-2.0), as stated in the original repository. The full text is in [`COPYING.txt`](COPYING.txt).
* **Correction:** before December 2026 this file wrongly credited Ridmik Labs, the makers of Ridmik Keyboard, and an MIT licence.

---

## 🛠️ Pipeline Integration

The compilation script `kindle_dictionary_builder.py` automatically processes the `dictionary` file:
1. Scans the file line-by-line using a fast parsing regex helper.
2. Identifies Bangla lemma keys and their English translated equivalents.
3. Cleans, normalizes, and maps Bangla character variations.
4. Ingests all `13,474` direct translations into the master builder staging database.
