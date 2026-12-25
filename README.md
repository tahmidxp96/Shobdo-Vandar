# Shobdo vandar (শব্দ ভান্ডার) 📚🇧🇩

A developer-centric reference project and high-performance compilation pipeline showing how to build custom, search-compliant Kindle bilingual and monolingual dictionaries from raw lexicographical datasets.

[![GitHub Release](https://img.shields.io/github/v/release/tahmidxp96/Shobdo-Vandar?logo=github&style=for-the-badge&color=3383FF)](https://github.com/tahmidxp96/Shobdo-Vandar/releases)
[![Total Downloads](https://img.shields.io/github/downloads/tahmidxp96/Shobdo-Vandar/total?logo=github&style=for-the-badge&color=2EA043)](https://github.com/tahmidxp96/Shobdo-Vandar/releases)
[![Python Version](https://img.shields.io/badge/python-3.8+-blue.svg?logo=python&style=for-the-badge&color=FFD43B)](https://www.python.org/)
[![Kindle Compatible](https://img.shields.io/badge/format-Kindle%20MOBI-orange.svg?style=for-the-badge)](https://www.amazon.com/gp/feature.html?ie=UTF8&docId=1000765211)

---

## 📖 The Kindle Dictionary Blueprint

Official documentation on building custom Kindle dictionaries is notoriously sparse, fragmented, and outdated. This repository serves as a modern, open-source boilerplate to demystify Kindle's proprietary formatting standards. 

By analyzing this codebase, you can easily adapt the pipeline to compile high-fidelity dictionaries for any language pair. The project highlights four essential implementation areas:

1. **XHTML Schema Compliance (`idx` Namespace)**: Demonstrates how to structure dictionary entries using standard Kindle markup elements—such as `<idx:entry>`, `<idx:orth>`, and `<idx:infl>`—to allow Kindle's indexing system to parse and index inflections successfully.
2. **OPF Package Metadata Configuration**: Shows how to properly structure target and source languages (`DictionaryInLanguage`, `DictionaryOutLanguage`) and declare lookup indexes inside the mandatory `<x-metadata>` block of the `.opf` manifest.
3. **Database Integration & Normalization**: Standardizes, deduplicates, and merges unstructured source data (from SQLite or JSON formats) into a unified relational database before sharding the output into size-compliant XHTML files to prevent compiler crashes.
4. **Embedded KindleGen Toolchain Invocation**: Automatically resolves and calls Amazon's Kindle compiler from a Python environment, ensuring compatibility on both local setups and headless CI/CD runner pipelines.

---

## 📐 System Architecture & Data Flow

This diagram illustrates how raw source lexicons are ingested, consolidated, formatted into Kindle-compliant markups, and compiled into optimized dictionary files:

```text
 ┌────────────────────────────────────────────────────────────────────────┐
 │                        DATA PIPELINE ARCHITECTURE                      │
 └────────────────────────────────────────────────────────────────────────┘

  [ Raw Lexicons ]        [ Normalization & DB ]         [ Document Generation ]
  ┌──────────────┐        ┌────────────────────┐         ┌─────────────────────┐
  │ MinhasKamal  │───┐    │                    │         │  XHTML Sharding     │
  └──────────────┘   │    │                    │         │  (Max 1000 entries) │
  ┌──────────────┐   │    │                    │         │  ┌────────────────┐ │
  │  Aparajeyo   │───┼───>│ kindle_dictionary_ │────────>│  │ content_N.html │ │
  └──────────────┘   │    │     builder.py     │         │  └────────────────┘ │
  ┌──────────────┐   │    │                    │         │  - xmlns:idx markup │
  │    Ridmik    │───┤    │                    │         │  - <idx:entry> tags │
  └──────────────┘   │    │  - SQLite Staging  │         └──────────┬──────────┘
  ┌──────────────┐   │    │    (lexicon.db)    │                    │
  │    Ankur     │───┤    │  - Deduplication   │                    ▼
  └──────────────┘   │    │  - Normalization   │         ┌─────────────────────┐
  ┌──────────────┐   │    └────────────────────┘         │ OPF Meta / Nav XML  │
  │  Wiktionary  │───┤                                   │ - dict.opf          │
  └──────────────┘   │                                   │ - nav.html          │
  ┌──────────────┐   │                                   └──────────┬──────────┘
  │   Hunspell   │───┤                                              │
  └──────────────┘   │                                              ▼
  ┌──────────────┐   │                                   ┌─────────────────────┐
  │   BoiBhai    │───┤                                   │  Tri-Directional    │
  └──────────────┘   │                                   │  Kindle MOBI Books  │
  ┌──────────────┐   │                                   └──────────┬──────────┘
  │MuntashirAkon │───┘                                              │
  └──────────────┘                                                  │
                                                                    ▼
  [ Compiler Invocation ]                                [ Distribution ]
  ┌────────────────────────────────────────────────┐     ┌─────────────────────┐
  │           Kindle Previewer 3 Toolchain         │     │  Direct Sideload    │
  │  ┌──────────────────────────────────────────┐  │     │  (USB to device)    │
  │  │      Embedded kindlegen Compiler         │  │     └──────────▲──────────┘
  │  └────────────────────┬─────────────────────┘  │                │
  │                       │                        ├────────────────┘
  │                       ▼                        │
  │  ┌──────────────────────────────────────────┐  │     ┌─────────────────────┐
  │  │        High-Fidelity .MOBI Outputs       │──┼────>│   GitHub Releases   │
  │  │  - Shobdo_Vandar_en-bn_v1.6.1.mobi       │  │     │   (Automated CI)    │
  │  │  - Shobdo_Vandar_bn-en_v1.6.1.mobi       │  │     └─────────────────────┘
  │  │  - Shobdo_Vandar_bn-bn_v1.6.1.mobi       │  │
  │  └──────────────────────────────────────────┘  │
  └────────────────────────────────────────────────┘
```

---

## 🧠 Project Origins & AI Collaboration

This repository began as a personal hobby project. The goal was twofold: to gain a practical understanding of writing robust Python scripts and managing GitHub CI/CD workflows, and to create an accurate, highly responsive dictionary for reading Bangla literature on a Kindle.

The codebase was developed in close collaboration with an AI pair-programmer:
* **Assistant:** **Antigravity** (an agentic AI developer)
* **Cognitive Model:** **Gemini 3.5 Flash** (responsible for parsing optimizations, SQL querying structures, and automated tests)

This project demonstrates how pairing standard developer workflows with AI capabilities can produce reliable, production-ready output from fragmented, legacy documentations.

---

## 📥 Downloading Compiled Dictionaries

You do not need to build these files manually. The compilation pipeline runs automatically on every release, compiling and attaching ready-to-use `.mobi` files to the release page.

1. Navigate to the **[Releases](https://github.com/tahmidxp96/Shobdo-Vandar/releases)** page.
2. Download the dictionary binary you need from the assets section:
   * **`Shobdo_Vandar_en-bn_v1.6.1.mobi`** (English-to-Bangla: **93,960 entries**, ~10.4 MB)
   * **`Shobdo_Vandar_bn-en_v1.6.1.mobi`** (Bangla-to-English: **50,928 entries**, ~6.4 MB)
   * **`Shobdo_Vandar_bn-bn_v1.6.1.mobi`** (Bangla-to-Bangla: **46,552 entries**, ~9.2 MB)

---

## 📲 Installation on Kindle Devices

To load the compiled dictionaries onto any physical Kindle (including Kindle Paperwhite, Oasis, Scribe, and Basic models):

1. **Connect your Kindle** to your computer via a USB cable.
2. Open your system file manager and navigate to the mounted **Kindle** directory.
3. Copy the downloaded `.mobi` files into the Kindle's **`documents/dictionaries/`** folder:
   ```text
   Kindle/
   └── documents/
       └── dictionaries/
            ├── Shobdo_Vandar_en-bn_v1.6.1.mobi
            ├── Shobdo_Vandar_bn-en_v1.6.1.mobi
            └── Shobdo_Vandar_bn-bn_v1.6.1.mobi
   ```
4. **Safely eject** the Kindle from your computer.
5. **Activate the Dictionaries:**
   * On your device, go to **Settings ➔ Language & Dictionaries ➔ Dictionaries**.
   * Under the **English** language category, select **Shobdo Vandar English-to-Bangla Dictionary**.
   * Under the **Bangla** language category, select **Shobdo Vandar Bangla-to-English Dictionary** and **Shobdo Vandar Bangla-to-Bangla Dictionary**.
6. Highlight any English or Bangla word inside an e-book to view instant, context-rich definitions.

---

## 🛠️ Local Development & Manual Compilation

This project was natively designed and developed on **macOS (Apple Silicon/Intel)**, leveraging Amazon's official macOS Kindle Previewer 3 installation to compile high-fidelity `.mobi` dictionaries. 

However, because the dictionary-building script is written in standard cross-platform Python, **Windows** and **Linux** users can easily run the compilation suite locally by following standard setup instructions.

### Prerequisites

Regardless of your operating system, you will need:
* **Python 3.8+** (with standard libraries).
* **KindleGen compiler** (Amazon's proprietary MOBI dictionary compiler).

---

### 💻 Cross-Platform Setup Guide

Below are the step-by-step instructions for setting up the toolchain on your preferred environment:

#### 🍏 macOS (Native Development Platform)
* **Setup Step**: Install the official Kindle Previewer 3.
  * [Download official macOS PKG installer](https://d2bzeorukaqrvt.cloudfront.net/KindlePreviewerInstaller.pkg).
* **Compiler Resolution**: The python builder script automatically resolves standard macOS installation folders (e.g. `/Applications/Kindle Previewer 3.app`) to locate the embedded `kindlegen` executable.

#### 🪟 Windows (Highly Compatible)
* **Setup Step**: Install the official Kindle Previewer 3 for Windows.
  * [Download official Windows EXE installer](https://d2bzeorukaqrvt.cloudfront.net/KindlePreviewerInstaller.exe).
* **Compiler Resolution**: 
  1. Once installed, copy the compiler `kindlegen.exe` from your local application data path:
     `C:\Users\<Your_Username>\AppData\Local\Amazon\Kindle Previewer 3\lib\fc\bin\kindlegen.exe`
  2. Paste it directly into the **root folder of this repository** as `kindlegen.exe`. The script will automatically detect and use it.
  3. Once Python 3 and the `kindlegen.exe` binary are in the root directory, the workflow is identical to macOS.

#### 🐧 Linux (Alternative Configuration)
* **Setup Step**: Amazon does not distribute Kindle Previewer 3 for Linux, but you can utilize the final official standalone **KindleGen v2.9 for Linux** release.
  1. Download the legacy 32-bit Linux tarball from the [Internet Archive Mirror](https://archive.org/details/kindlegen2.9) or other reliable sources.
  2. Extract the `kindlegen` binary and copy it to the root of this repository.
  3. Make it executable: `chmod +x kindlegen`
  4. **CRITICAL STEP**: Because the legacy KindleGen is a 32-bit executable, modern 64-bit Linux distributions (like Ubuntu/Debian 64-bit) require 32-bit execution compatibility libraries. Install them by running:
     ```bash
     sudo apt-get update
     sudo apt-get install libc6-i386
     ```
  5. Execution succeeds perfectly once the 32-bit compatibility package is installed on the host.

---

### Execution Guide


1. **Clone the Repository**:
   ```bash
   git clone https://github.com/tahmidxp96/Shobdo-Vandar.git
   cd Shobdo-Vandar
   ```

2. **Run the Complete Build Suite** (performs database staging, consolidation, and full MOBI generation for all 3 directions):
   ```bash
   python3 kindle_dictionary_builder.py
   ```

3. **Recompile MOBI Binaries Only** (skips raw ingestion stages for rapid pipeline prototyping):
   ```bash
   python3 kindle_dictionary_builder.py -c
   ```
   * Also build one merged Bangla dictionary (`bn`), which shows the English meaning and then the Bangla definition. This is a test build and not part of the releases:
   ```bash
   python3 kindle_dictionary_builder.py --merged
   ```
   * Leave a source out of every dictionary, for example the MuntashirAkon Bangla definitions:
   ```bash
   python3 kindle_dictionary_builder.py --merged --without MuntashirAkon
   ```

4. **Preview Dictionary Layouts Directly in Terminal**:
   You can verify how an entry is displayed on Kindle popups and full-page layouts using the terminal lookup previewer:
   ```bash
   python3 kindle_dictionary_builder.py -p "benevolent"
   # Or monolingual lookup
   python3 kindle_dictionary_builder.py -p "হিতৈষী"
   ```

5. **Check the Compiled Dictionaries**:
   Confirm that inflected words can be looked up in the finished `.mobi` files. Every pull request runs the same check.
   ```bash
   python3 check_dictionaries.py
   ```

---

## 🔎 What a Lookup Page Shows

The meaning always comes first, so it is readable in the small pop-up without scrolling. The rest follows below it.

| Dictionary | Parts of an entry |
| --- | --- |
| English–Bangla | pronunciation, word type, Bangla meanings, irregular forms, English senses with examples, similar words, opposites, and the basic word for plurals and past tenses |
| Bangla–English | pronunciation in Latin letters, word type, English equivalents with the most common first, origin |
| Bangla–Bangla | pronunciation in Latin letters, other forms, word type, numbered senses with examples, origin, phrases, related words |

A part is left out when the sources have nothing for that word. The layout is in `entry_layout.py`. Its limits (`MAX_PHRASES` and others) keep entries short so that they open quickly.

---

## 📊 Lexicon Architecture & Coverage

The builder compiles custom dictionaries by normalising data across multiple staging references:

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

### Consolidated Output Statistics:
* **English-to-Bangla (`en-bn`)**: `93,960` unique entries
* **Bangla-to-English (`bn-en`)**: `56,541` unique entries
* **Bangla-to-Bangla (`bn-bn`)**: `46,552` unique entries
* **Total Combined Database**: **`197,053`** deduplicated, high-fidelity words

---

## 🤖 CI/CD Automation

This repository utilizes GitHub Actions (`.github/workflows/release.yml`) for continuous deployment. 

Whenever a release version tag (e.g., `v1.6.1`) is pushed to the repository:
1. A fresh macOS environment is provisioned on GitHub runners.
2. The latest **Kindle Previewer 3** package is dynamically fetched and installed.
3. The `kindle_dictionary_builder.py` script initializes the ingestion pipeline, performs standardizations, and runs the MOBI compilation for all three targets.
4. `check_dictionaries.py` opens the compiled files and confirms that common inflected words (such as ভাতের and "walked") reach their headword. The release stops if any lookup fails.
5. The workflow bundles the completed `.mobi` binaries and publishes them directly to your repository's Releases page.

---

## 📄 License & Attribution

The builder and compilation pipeline scripts are distributed under the **MIT License**. All raw lexicographical resources remain the intellectual property of their respective authors and projects:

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
