<p align="center">
  <a href="https://tahmidxp96.github.io/Shobdo-Vandar/"><img src="docs/assets/poster-wide.png" alt="Shobdo Vandar v1.7.0. One tap, both languages: ভাত and cooked rice on two cloths being sewn together with red thread." width="100%"></a>
</p>

<h1 align="center">শব্দ ভান্ডার · Shobdo Vandar</h1>

<p align="center">
  Free English to Bangla (Bengali) and Bangla to English dictionaries for your Kindle.<br>
  Tap a word in any book and read its meaning without leaving the page.<br>
  কিন্ডলের জন্য বিনামূল্যের ইংরেজি–বাংলা ও বাংলা অভিধান।
</p>

<p align="center">
  <a href="https://tahmidxp96.github.io/Shobdo-Vandar/"><b>Website</b></a> &nbsp;·&nbsp;
  <a href="https://tahmidxp96.github.io/Shobdo-Vandar/bn/"><b>বাংলা</b></a> &nbsp;·&nbsp;
  <a href="#download"><b>Download</b></a> &nbsp;·&nbsp;
  <a href="#install"><b>Install</b></a> &nbsp;·&nbsp;
  <a href="#build-it-yourself"><b>Build it yourself</b></a>
</p>

<p align="center">
  <a href="https://github.com/tahmidxp96/Shobdo-Vandar/releases"><img src="https://img.shields.io/github/v/release/tahmidxp96/Shobdo-Vandar?style=flat-square&label=release&labelColor=14205f&color=ffc53d" alt="Latest release"></a>
  <a href="https://github.com/tahmidxp96/Shobdo-Vandar/releases"><img src="https://img.shields.io/github/downloads/tahmidxp96/Shobdo-Vandar/total?style=flat-square&labelColor=14205f&color=ffc53d" alt="Total downloads"></a>
</p>

## Download

<p align="center">
  <a href="https://github.com/tahmidxp96/Shobdo-Vandar/releases/download/v1.7.1/Shobdo_Vandar_en-bn_v1.7.1.mobi"><img src="docs/assets/download-en-bn.png" alt="Download English to Bangla" width="48%"></a>
  <a href="https://github.com/tahmidxp96/Shobdo-Vandar/releases/download/v1.7.1/Shobdo_Vandar_bn_v1.7.1.mobi"><img src="docs/assets/download-bn.png" alt="Download Bangla to English and Bangla" width="48%"></a>
</p>

| Dictionary | Entries | Reading |
| :--- | ---: | :--- |
| [English → Bangla](https://github.com/tahmidxp96/Shobdo-Vandar/releases/download/v1.7.1/Shobdo_Vandar_en-bn_v1.7.1.mobi) | 93,960 | English books, with meanings in Bangla |
| [Bangla → English + Bangla](https://github.com/tahmidxp96/Shobdo-Vandar/releases/download/v1.7.1/Shobdo_Vandar_bn_v1.7.1.mobi) | 88,481 | Bangla books, with the English meaning first and the Bangla definition below |

v1.7.1 has the same words as v1.7.0 in much smaller files: 13.9 MB for English–Bangla and 13.8 MB for Bangla, down from 19.3 and 32.6 MB. Older versions are on the [releases page](https://github.com/tahmidxp96/Shobdo-Vandar/releases).

## Install

1. Connect your Kindle to a computer with a USB cable.
2. Open the `documents/dictionaries/` folder on the Kindle. Delete any older Shobdo Vandar files, then copy the two new `.mobi` files in.
3. Eject the Kindle, then open **Settings → Language & Dictionaries → Dictionaries**.
4. For English, choose **Shobdo Vandar English-to-Bangla Dictionary**. For Bangla, choose **Shobdo Vandar Bangla Dictionary**.

Now press and hold any word in a book. Tahmid tried both files on a Kindle: they work, and lookups are fast.

<p align="center"><img src="docs/assets/border.png" alt="" width="100%"></p>

## New in v1.7.0: one tap, both languages

<p align="center"><img src="docs/assets/sewing.gif" alt="Two woven cloths, one with a Bangla word and one with its English meaning, slide together and are sewn with red thread: ভাত and cooked rice, নদী and river, ভালোবাসা and to love." width="100%"></p>

Kindle uses one dictionary per language, so you had to choose between English meanings and Bangla definitions. The Bangla dictionary now has both. About 14,000 words show the two together, and the rest show the one they have.

![Four Bangla words looked up in v1.6.1 and in v1.7.0](docs/assets/comparison.png)

<details>
<summary><b>Everything that changed, side by side</b></summary>
<br>

| What changed | v1.6.1 | v1.7.0 |
| :--- | :--- | :--- |
| Files to install for Bangla books | Two, and you switch between them | **One** |
| Bangla words you can look up at once | 50,928 in English or 46,552 in Bangla | **88,481** |
| ভাত in English | CHOPSUEYমুরগিবা গোমাংস | **cooked rice** |
| ভালোবাসা in English | No entry | **to love** |
| Bangla definitions | One block of text with abbreviations such as বিণ. | Numbered senses, with বিশেষণ written out |
| An English entry such as happy | Two Bangla meanings | Also pronunciation, forms, examples and an opposite |

The full list is in the [changelog](CHANGELOG.md).

</details>

### Endings still come loose

<p align="center"><img src="docs/assets/endings.gif" alt="ভাতের, করছিলেন and খেয়েছি woven in thread. Their gold endings fall away and leave ভাত, করা and খাওয়া." width="100%"></p>

Bangla words usually carry endings. Tap ভাতের and Kindle opens ভাত, as it has since v1.6.1.

If a word fails on your Kindle, please [open an issue](https://github.com/tahmidxp96/Shobdo-Vandar/issues).

<p align="center"><img src="docs/assets/border.png" alt="" width="100%"></p>

## Build it yourself

You need Python 3.8 or later and Amazon's `kindlegen` compiler. On a Mac, `tools/get_kindlegen.sh` fetches the compiler without installing anything. If you have [Kindle Previewer 3](https://d2bzeorukaqrvt.cloudfront.net/KindlePreviewerInstaller.pkg), the script finds the compiler inside it.

```bash
git clone https://github.com/tahmidxp96/Shobdo-Vandar.git
cd Shobdo-Vandar
tools/get_kindlegen.sh      # on a Mac, once
python3 kindle_dictionary_builder.py
```

| Command | What it does |
| :--- | :--- |
| `python3 kindle_dictionary_builder.py` | Builds both dictionaries, English–Bangla and Bangla, from the source data |
| `python3 kindle_dictionary_builder.py --separate` | Also builds Bangla–English and Bangla–Bangla as separate dictionaries |
| `python3 kindle_dictionary_builder.py --without MuntashirAkon` | Leaves one source out of every dictionary |
| `python3 kindle_dictionary_builder.py -c` | Compiles again without reading the source data |
| `python3 kindle_dictionary_builder.py -p "হিতৈষী"` | Previews one entry in the terminal |
| `tools/build_on_mac.sh` | On a Mac: runs the tests, builds both dictionaries and checks them, as GitHub does before a release |
| `python3 check_dictionaries.py` | Checks that common inflected words open the right entry in the finished files |

<details>
<summary><b>Windows</b></summary>
<br>

1. Install [Kindle Previewer 3 for Windows](https://d2bzeorukaqrvt.cloudfront.net/KindlePreviewerInstaller.exe).
2. Copy `kindlegen.exe` from `C:\Users\<Your_Username>\AppData\Local\Amazon\Kindle Previewer 3\lib\fc\bin\` into the root folder of this repository.
3. Run the commands above.

</details>

<details>
<summary><b>Linux</b></summary>
<br>

Amazon has no Kindle Previewer 3 for Linux, but its last standalone compiler works.

1. Download [KindleGen 2.9 for Linux](https://archive.org/details/kindlegen2.9) and copy `kindlegen` into the root folder of this repository.
2. Make it executable with `chmod +x kindlegen`.
3. It is a 32-bit program, so 64-bit Debian or Ubuntu also needs `sudo apt-get update && sudo apt-get install libc6-i386`.
4. Run the commands above.

</details>

### How it works

```mermaid
flowchart LR
  A["8 word lists"] --> B["Merge in<br>SQLite"]
  B --> C["Add endings<br>ভাতের, ভাতে …"]
  C --> D["Compile with<br>kindlegen"]
  D --> E["Check lookups<br>and release"]
```

The project is also a worked example for anyone making a Kindle dictionary in another language, since Amazon's own documentation is thin:

- **Entry markup:** how `idx:entry`, `idx:orth` and `idx:infl` fit together so that Kindle indexes inflected forms.
- **Lookup page:** `entry_layout.py` puts the meaning first, then whatever the sources have of pronunciation, word type, examples, similar words, origin and phrases. Its limits keep entries short.
- **Package settings:** how the `.opf` file declares the two languages and the lookup index.
- **Large word lists:** how entries are merged in SQLite and split into files of 1,000 so that the compiler copes.
- **Releases:** merging a new version number in `version.json` makes GitHub Actions build the files, run the lookup check and publish the release with them. A failed lookup stops it. If the pull request already built the same version, those files are checked again and published, which saves several minutes.

<p align="center"><img src="docs/assets/border.png" alt="" width="100%"></p>

## Where the words come from

The two dictionaries hold 182,441 entries, merged from these sources.

<details>
<summary><b>Sources, record counts and licences</b></summary>
<br>

| Source | Records Processed | Translation Pathway | Primary Lexical Characteristics | Link | License |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Aparajeyo** | 186,776 | English ➔ Bangla, Bangla ➔ English | Comprehensive synonym groups and parts of speech | [Aparajeyo Community](https://facebook.com/groups/aparajeyobangla) | No licence found |
| **MinhasKamal** | 93,421 | English ➔ Bangla | Standard colloquial vocabulary mapping | [MinhasKamal/BengaliDictionary](https://github.com/MinhasKamal/BengaliDictionary) | GPL-3.0 |
| **Ridmik Dictionary** | 13,474 | English ➔ Bangla | Standardized lexical mappings | [rafi-kamal/Bangla-Dictionary](https://github.com/rafi-kamal/Bangla-Dictionary) | GPL-2.0 |
| **Ankur** | 1,984 | English ➔ Bangla | Traditional terminology vocabulary | [Ankur Project](http://www.ankur.org.bd/) | Not confirmed |
| **Wiktionary** | 24 | English ➔ Bangla | Collaborative contextual examples & POS tags | [Wiktionary](https://www.wiktionary.org/) | CC-BY-SA 3.0 |
| **Wiktionary (Bengali section)** | 15,752 | Bangla ➔ English | English meanings, word types, romanization and example sentences for 9,936 words | [English Wiktionary via kaikki.org](https://kaikki.org/dictionary/Bengali/) | CC-BY-SA 4.0 |
| **Hunspell** | 30 | Bangla ➔ English | Orthographical verified spelling lemmas | [Hunspell](https://hunspell.github.io/) | Not confirmed |
| **BoiBhai** | 11 | Bangla ➔ Bangla | Native monolingual glossary | Original repository not found | Not confirmed |
| **MuntashirAkon** | 46,551 | Bangla ➔ Bangla | Comprehensive HTML definitions, POS, and Sanskrit etymology | [MuntashirAkon/BanglaDictionary](https://github.com/MuntashirAkon/BanglaDictionary) | GPL-3.0; origin of the definitions not confirmed |

**Credits**

* **MinhasKamal (Bangla Dictionary):** English-to-Bangla word list by Minhas Kamal, from [MinhasKamal/BengaliDictionary](https://github.com/MinhasKamal/BengaliDictionary), under GPL-3.0. A copy of the licence is in `MinhasKamal/`.
* **Aparajeyo Dictionary:** English-to-Bangla and Bangla-to-English word lists credited to Nazmul Hossain Nihal and the [Aparajeyo community](https://facebook.com/groups/aparajeyobangla). We have not found a licence for this data. Its English-to-Bangla list is nearly the same as MinhasKamal's.
* **Ridmik Dictionary:** The word database of Ridmik Dictionary, an Android app by Rafi Kamal, from [rafi-kamal/Bangla-Dictionary](https://github.com/rafi-kamal/Bangla-Dictionary), under GPL-2.0. Its author says it is based on Ankur's dictionary database. A copy of the licence is in `Ridmik/`. Earlier versions of this page wrongly credited Ridmik Labs, the makers of Ridmik Keyboard, and an MIT licence.
* **Ankur Dictionary:** English-to-Bangla word list credited to the [Ankur Bangla Project](http://www.ankur.org.bd/). It has been labelled GPL here, but we have not been able to confirm its licence.
* **Wiktionary Bilingual Dataset:** Collaborative community-driven definitions and bilingual translations from [Wiktionary](https://www.wiktionary.org/) (distributed under the CC-BY-SA 3.0 License). The Bangla-to-English entries are adapted from the Bengali section of [English Wiktionary](https://en.wiktionary.org/) by its contributors, extracted by [kaikki.org](https://kaikki.org/dictionary/Bengali/), under [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/).
* **Hunspell Spelling Dictionary:** A 30-word spelling sample credited to [Hunspell](https://hunspell.github.io/)'s Bengali word list. The repository we linked to, `tushar-rishav/hunspell-bn`, could not be found in December 2026, so its origin and licence are not confirmed.
* **BoiBhai Monolingual Dictionary:** An 11-word sample credited to the BoiBhai Bengali dictionary. The repository we linked to, `BoiBhai/bn-dict-database`, could not be found in December 2026, so its origin and licence are not confirmed.
* **Princeton WordNet 3.0:** English senses, examples, similar words and opposites from [WordNet](https://wordnet.princeton.edu/), Copyright 2006 by Princeton University (WordNet License). See `EnglishReference/`.
* **CMU Pronouncing Dictionary:** English pronunciations from [CMUdict](http://www.speech.cs.cmu.edu/cgi-bin/cmudict), Copyright 1993-2008 Carnegie Mellon University (BSD style license). See `EnglishReference/`.
* **MuntashirAkon Monolingual Dictionary:** Bangla definitions and word origins from [MuntashirAkon/BanglaDictionary](https://github.com/MuntashirAkon/BanglaDictionary) by Muntashir Al-Islam, published under GPL-3.0. That project does not say where the definitions first came from, so their origin is not confirmed. A copy of the licence is in `MuntashirAkon/`.

</details>

The code is under the [MIT License](LICENSE). The MIT License does not cover the word lists. Each stays under its own licence, listed above, and where none is confirmed we say so. If you own one of these sources and a credit is wrong, please [open an issue](https://github.com/tahmidxp96/Shobdo-Vandar/issues).

## About

Shobdo Vandar began as Tahmid's hobby project: a way to learn Python and automated releases, and to have a good dictionary for reading Bangla literature on a Kindle. It was first written with Antigravity, an AI pair programmer running Gemini 3.5 Flash.
