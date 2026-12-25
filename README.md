<p align="center">
  <a href="https://tahmidxp96.github.io/Shobdo-Vandar/"><img src="docs/assets/poster-wide.png" alt="Shobdo Vandar v1.6.1. Tap ভাতের, get ভাত. Free English and Bangla dictionaries for Kindle." width="100%"></a>
</p>

<h1 align="center">শব্দ ভান্ডার · Shobdo Vandar</h1>

<p align="center">
  Free English and Bangla dictionaries for your Kindle.<br>
  Tap a word in any book and read its meaning without leaving the page.
</p>

<p align="center">
  <a href="https://tahmidxp96.github.io/Shobdo-Vandar/"><b>Website</b></a> &nbsp;·&nbsp;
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
  <a href="https://github.com/tahmidxp96/Shobdo-Vandar/releases/download/v1.6.1/Shobdo_Vandar_en-bn_v1.6.1.mobi"><img src="docs/assets/download-en-bn.png" alt="Download English to Bangla" width="32%"></a>
  <a href="https://github.com/tahmidxp96/Shobdo-Vandar/releases/download/v1.6.1/Shobdo_Vandar_bn-en_v1.6.1.mobi"><img src="docs/assets/download-bn-en.png" alt="Download Bangla to English" width="32%"></a>
  <a href="https://github.com/tahmidxp96/Shobdo-Vandar/releases/download/v1.6.1/Shobdo_Vandar_bn-bn_v1.6.1.mobi"><img src="docs/assets/download-bn-bn.png" alt="Download Bangla to Bangla" width="32%"></a>
</p>

| Dictionary | Entries | Reading |
| :--- | ---: | :--- |
| [English → Bangla](https://github.com/tahmidxp96/Shobdo-Vandar/releases/download/v1.6.1/Shobdo_Vandar_en-bn_v1.6.1.mobi) | 93,960 | English books, with meanings in Bangla |
| [Bangla → English](https://github.com/tahmidxp96/Shobdo-Vandar/releases/download/v1.6.1/Shobdo_Vandar_bn-en_v1.6.1.mobi) | 50,928 | Bangla books, with meanings in English |
| [Bangla → Bangla](https://github.com/tahmidxp96/Shobdo-Vandar/releases/download/v1.6.1/Shobdo_Vandar_bn-bn_v1.6.1.mobi) | 46,552 | Bangla books, with definitions and word origins in Bangla |

Older versions are on the [releases page](https://github.com/tahmidxp96/Shobdo-Vandar/releases).

## Install

1. Connect your Kindle to a computer with a USB cable.
2. Copy the `.mobi` files into the `documents/dictionaries/` folder on the Kindle.
3. Eject the Kindle, then open **Settings → Language & Dictionaries → Dictionaries**.
4. Choose Shobdo Vandar for **English** and for **Bangla**.

Now press and hold any word in a book.

<p align="center"><img src="docs/assets/border.png" alt="" width="100%"></p>

## New in v1.6.1: endings come loose

<p align="center"><img src="docs/assets/endings.gif" alt="ভাতের, করেছিলেন and খেয়েছি woven in thread. Their gold endings fall away and leave ভাত, করা and খাওয়া." width="100%"></p>

Bangla words usually carry endings, and v1.6.0 shipped without the list that leads from each form to its headword. In v1.6.1, tapping ভাতের opens ভাত.

![The same four words tapped in v1.6.0 and v1.6.1](docs/assets/comparison.png)

<details>
<summary><b>Everything that changed, side by side</b></summary>
<br>

| When you tap | v1.6.0 | v1.6.1 |
| :--- | :--- | :--- |
| A noun with an ending, নদীর | Nothing found | Opens **নদী** |
| A verb in use, খেয়েছি | Nothing found | Opens **খাওয়া** |
| The last word of a sentence, ভাত। | Nothing found, because Kindle selects the দাঁড়ি too | Opens **ভাত** |
| A word an old font conversion misspelled, অকস্মাৎ | Filed under অকস্মাত্ | Filed under **অকস্মাৎ** |
| An English plural, armouries | An entry with no meaning | Opens **armoury**, অস্ত্রাগার |
| Any form of করা | No forms in the finished file | 235 forms lead to it |

The Bangla rows are from the Bangla → Bangla dictionary. The full list is in the [changelog](CHANGELOG.md).

</details>

> [!NOTE]
> These files have not been tried on a physical Kindle yet. If a word fails on yours, please [open an issue](https://github.com/tahmidxp96/Shobdo-Vandar/issues).

**Coming next, not in v1.6.1:** a fuller lookup page with pronunciation, word type, examples, opposites and origin. [See the preview](https://tahmidxp96.github.io/Shobdo-Vandar/#coming-next).

<p align="center"><img src="docs/assets/border.png" alt="" width="100%"></p>

## Build it yourself

You need Python 3.8 or later and Amazon's `kindlegen` compiler. On a Mac, installing [Kindle Previewer 3](https://d2bzeorukaqrvt.cloudfront.net/KindlePreviewerInstaller.pkg) is enough, because the script finds the compiler inside it.

```bash
git clone https://github.com/tahmidxp96/Shobdo-Vandar.git
cd Shobdo-Vandar
python3 kindle_dictionary_builder.py
```

| Command | What it does |
| :--- | :--- |
| `python3 kindle_dictionary_builder.py` | Builds both dictionaries, English–Bangla and Bangla, from the source data |
| `python3 kindle_dictionary_builder.py --separate` | Also builds Bangla–English and Bangla–Bangla as separate dictionaries |
| `python3 kindle_dictionary_builder.py --without MuntashirAkon` | Leaves one source out of every dictionary |
| `python3 kindle_dictionary_builder.py -c` | Compiles again without reading the source data |
| `python3 kindle_dictionary_builder.py -p "হিতৈষী"` | Previews one entry in the terminal |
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
- **Releases:** merging a new version number in `version.json` makes GitHub Actions build the files, run the lookup check and publish the release with them. A failed lookup stops it.

<p align="center"><img src="docs/assets/border.png" alt="" width="100%"></p>

## Where the words come from

The two dictionaries hold 182,441 entries, merged from these sources.

<details>
<summary><b>Sources, record counts and licences</b></summary>
<br>

| Source | Records Processed | Translation Pathway | Primary Lexical Characteristics | Link | License |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Aparajeyo** | 186,776 | English ➔ Bangla | Comprehensive synonym groups and parts of speech | [Aparajeyo Community](https://facebook.com/groups/aparajeyobangla) | Open Source |
| **MinhasKamal** | 93,421 | English ➔ Bangla | Standard colloquial vocabulary mapping | [MinhasKamal/BengaliDictionary](https://github.com/MinhasKamal/BengaliDictionary) | MIT License |
| **Ridmik** | 13,474 | Bangla ➔ English | Standardized lexical mappings | [Ridmik Keyboard](https://github.com/ridmik) | MIT License |
| **Ankur** | 1,984 | English ➔ Bangla | Traditional terminology vocabulary | [Ankur Project](http://www.ankur.org.bd/) | GPL License |
| **Wiktionary** | 24 | English ➔ Bangla | Collaborative contextual examples & POS tags | [Wiktionary](https://www.wiktionary.org/) | CC-BY-SA 3.0 |
| **Wiktionary (Bengali section)** | 15,752 | Bangla ➔ English | English meanings, word types, romanization and example sentences for 9,936 words | [English Wiktionary via kaikki.org](https://kaikki.org/dictionary/Bengali/) | CC-BY-SA 4.0 |
| **Hunspell** | 30 | Bangla ➔ English | Orthographical verified spelling lemmas | [Hunspell BN](https://github.com/tushar-rishav/hunspell-bn) | LGPL / GPL |
| **BoiBhai** | 11 | Bangla ➔ Bangla | Crowdsourced native monolingual glossary | [BoiBhai bn-dict](https://github.com/BoiBhai/bn-dict-database) | Open Source |
| **MuntashirAkon** | 46,551 | Bangla ➔ Bangla | Comprehensive HTML definitions, POS, and Sanskrit etymology | [MuntashirAkon/BanglaDictionary](https://github.com/MuntashirAkon/BanglaDictionary) | GPL License |

**Credits**

* **MinhasKamal (Bangla Dictionary):** Large-scale English-to-Bangla translation mappings hosted at the [MinhasKamal/BengaliDictionary](https://github.com/MinhasKamal/BengaliDictionary) repository (licensed under the permissive MIT License).
* **Aparajeyo Dictionary:** Compiled English-to-Bangla and Bangla-to-English database compiled by Nazmul Hossain Nihal and the open-source [Aparajeyo Bangla Express Community](https://facebook.com/groups/aparajeyobangla).
* **Ridmik Dictionary:** Open-source Bangla-to-English dictionary assets by Ridmik Labs, creators of the open-source [Ridmik Keyboard](https://github.com/ridmik).
* **Ankur Dictionary:** English-to-Bangla translation terminology database compiled by the open-source [Ankur Bangla Project](http://www.ankur.org.bd/) (distributed under the GPL License).
* **Wiktionary Bilingual Dataset:** Collaborative community-driven definitions and bilingual translations from [Wiktionary](https://www.wiktionary.org/) (distributed under the CC-BY-SA 3.0 License). The Bangla-to-English entries are adapted from the Bengali section of [English Wiktionary](https://en.wiktionary.org/) by its contributors, extracted by [kaikki.org](https://kaikki.org/dictionary/Bengali/), under [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/).
* **Hunspell Spelling Dictionary:** Standardized Bengali spell-checker lemmas and orthographical reference definitions from [Hunspell](https://hunspell.github.io/) / [hunspell-bn](https://github.com/tushar-rishav/hunspell-bn) (distributed under the LGPL/GPL License).
* **BoiBhai Monolingual Dictionary:** Crowdsourced and collaborative Bengali-to-Bengali monolingual dictionary containing pronunciation, etymology, ontology, and native definition data from [BoiBhai bn-dict-database](https://github.com/BoiBhai/bn-dict-database).
* **Princeton WordNet 3.0:** English senses, examples, similar words and opposites from [WordNet](https://wordnet.princeton.edu/), Copyright 2006 by Princeton University (WordNet License). See `EnglishReference/`.
* **CMU Pronouncing Dictionary:** English pronunciations from [CMUdict](http://www.speech.cs.cmu.edu/cgi-bin/cmudict), Copyright 1993-2008 Carnegie Mellon University (BSD style license). See `EnglishReference/`.
* **MuntashirAkon Monolingual Dictionary:** Extensive Bangla-to-Bangla monolingual definitions and grammatical etymologies from [MuntashirAkon/BanglaDictionary](https://github.com/MuntashirAkon/BanglaDictionary) (distributed under the GNU GPL License).

</details>

The code is under the [MIT License](LICENSE). The word lists remain the property of their authors and projects.

## About

Shobdo Vandar began as Tahmid's hobby project: a way to learn Python and automated releases, and to have a good dictionary for reading Bangla literature on a Kindle. It was first written with Antigravity, an AI pair programmer running Gemini 3.5 Flash.
