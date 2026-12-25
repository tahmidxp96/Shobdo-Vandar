# MinhasKamal Bengali Dictionary Staging 📚🇧🇩

This folder holds the high-coverage CSV source file for the **MinhasKamal Bengali Dictionary**.

---

## ⚖️ License & Attribution

* **Original Creator/Author:** Minhas Kamal
* **Original Repository:** [MinhasKamal/BengaliDictionary](https://github.com/MinhasKamal/BengaliDictionary)
* **License:** GNU General Public License, version 3 (GPL-3.0), as stated in the original repository. The full text is in [`LICENSE`](LICENSE).
* **Correction:** before December 2026 this file wrongly said the data was under the MIT License.

---

## 🛠️ Pipeline Integration

The compilation script `kindle_dictionary_builder.py` automatically processes the `BengaliDictionary_93.csv` file:
1. Parses each English headword and its comma-separated list of Bangla meanings.
2. Formats and normalizes the meanings, separating synonym clusters to build a clean index mapping.
3. Ingests all `93,421` records into the master builder lexicon.
