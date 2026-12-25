# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [1.7.1] - 2026-12-26

The words and lookup pages are the same as in v1.7.0. If you install it, delete the v1.7.0 files from your Kindle and choose the new ones in its dictionary settings.

### Changed
- Much smaller files: Bangla is 13.8 MB instead of 32.6 MB, and English–Bangla is 13.9 MB instead of 19.3 MB. The old files carried a copy of their source that a Kindle never reads.
- The dictionaries build in about half the time, and `tools/build_on_mac.sh` runs the tests, the build and the lookup check on a Mac.

### Fixed
- Corrected the credits and licences of the word lists, and named the ones whose licence is not confirmed.

---

## [1.7.0] - 2026-12-25

### Added
- One Bangla dictionary (`bn`) replaces the separate Bangla-to-English and Bangla-to-Bangla files. A tap shows the English meaning first, then the Bangla definition. **Remove the two older Bangla files from your Kindle and choose the new one in its dictionary settings.**
- A fuller lookup page. English words show pronunciation, word type, irregular forms, examples, similar words and opposites (from WordNet and CMUdict). Bangla words show pronunciation, numbered senses, origin, phrases and related words.
- A cover and a how-to-read page in each dictionary.
- When a Bangla word has a meaning in only one language and may be a form of another word, the entry names that word and gives the missing meaning.
- `--separate` still builds the two Bangla dictionaries on their own, and `--without SOURCE` leaves a source out.
- 5,647 new Bangla words with English meanings, from the Bengali section of English Wiktionary (CC BY-SA 4.0).
- Entries spelled like a form of a common verb also name the verb (নাও: "form of নেওয়া: to take", then "boat").
- `tools/build_wiktionary.py` rebuilds the Wiktionary data from a newer extract.

### Changed
- 4,288 existing Bangla words now show Wiktionary's meanings, with word type and pronunciation (ভাত: "cooked rice", not "CHOPSUEY").

---

## [1.6.1] - 2026-12-25

### Fixed
- Inflected words can be looked up again. v1.6.0 placed the inflection markup where the Kindle compiler ignores it, and the Bangla word lists were too varied for the compiler to index.
- Bangla endings are now spelled correctly after a consonant (ভাতের, not ভাতএর).
- Bangla verbs now get verb forms (করছে, খেয়েছি, গিয়েছিল) instead of noun endings, using the word types in the MuntashirAkon definitions.
- The last word of a sentence can match when Kindle selects the দাঁড়ি with it (ভাত।).
- Headwords misspelled by an old font conversion are corrected (অকস্মাত্ to অকস্মাৎ, স্হান to স্থান).
- English words without a listed part of speech now get noun and verb forms, with corrected doubling (stopped) and plurals (beliefs).
- Removed 388 English headwords that had no definition, so that a word such as "armouries" reaches "armoury".

### Added
- `check_dictionaries.py` looks up common inflected words in the compiled files. It runs on every pull request and before each release, together with the unit tests.

---

## [1.6.0] - 2026-07-01

### Added
- Added comprehensive unit testing suite (`tests/test_dictionary_builder.py`) validating normalizers, morphology, and XML rendering rules.
- Added cross-platform auto-compiler detection supporting Windows Kindle Previewer paths.
- Added interactive near-match suggestions to CLI word preview using case-insensitive SQL `LIKE` queries.
- Added database post-build cleanup option (`--cleanup` CLI flag) to drop staging tables and run vacuuming.

### Changed
- Refactored Bangla Morphology Engine to perform POS-aware conjugations (verbs end in `ওয়া` or standard `া` vs nominal endings).
- Enhanced English Morphology Engine with irregular rules and short adjective limits.
- Wrapped SQLite connection lifecycles in safe `try...finally` resource managers.
- Corrected MinhasKamal ingestion license metadata mapping from `GPLv3` to `MIT`.
- Standardized logging under custom configuration writing to `build.log` and `sys.stdout` with ANSI filters.
- Sanitized `MuntashirAkon` raw markup (converts `&nbsp;` to `&#160;` and strips trailing unclosed tags) to guarantee well-formed XHTML.

### Fixed
- Fixed layout nesting schema to place `<idx:infl>` inside `<idx:short>` (outside of `<idx:orth>`).
- Added XML attribute quote-escaping for single and double quotes.
- Fixed case-sensitivity metadata checking in frontend website (`docs/app.js`).
- Propagated compilation failure exit codes in GitHub Actions headless runner.

---

## [1.5.2] - 2026-05-26

### Changed
- Implemented cache layer for macOS Kindle Previewer 3 compiler
- Optimized setup-workflow with actions/cache to bypass bulky PKG installation on subsequent runs

---

## [1.5.1] - 2026-05-26

### Changed
- Implemented custom release notes extractor for GitHub Releases
- Updated workflow file to inject latest changelog block in releases description body using body_path

---

## [1.5.0] - 2026-05-25

### Added
- Added MuntashirAkon large-scale monolingual Bangla-to-Bangla (bn-bn) dictionary target

### Changed
- Ingested 46,558 rich definitions from MuntashirAkon SQLite database
- Sanitized and formatted XHTML definitions for strict Kindle compliance
- Optimized dual bilingual and monolingual CLI preview lookups with tag-stripping

---

## [1.4.0] - 2026-05-25

### Added
- Added monolingual Bangla-to-Bangla (bn-bn) dictionary target

### Changed
- Integrated crowdsourced BoiBhai JSON database
- Extended BanglaMorphologyEngine lemmatization to monolingual search
- Optimized tri-directional MOBI ebook compiling and publishing.

---

## [1.3.0] - 2026-05-24

### Added
- Added three new staging sources: Ankur, Wiktionary, and Hunspell
- Added rule-based BanglaMorphologyEngine for automatic suffix inflections
- Added priority-based fallback merge strategy in build_master_lexicon
- Added Georgia serif premium Oxford e-ink typography and phonetic IPA formatting
- Added custom branding and Tahmid creator metadata

### Changed
- Changed root README and LICENSE files to update licensing attributions and statistics.

### Removed
- Removed obsolete BanglaAcademy reference folder

---

## [1.2.0] - 2026-05-21

### Added
- Added an ASCII architecture diagram to the README illustrating data flow from raw lexicons through SQLite normalization to sharded XHTML files and KindleGen MOBI generation.
- Added badges for release version, total downloads, Python compatibility, and Kindle format to README.

### Changed
- Revamped the README documentation completely to be more professional, modern, and detailed.
- Polished the GitHub Actions release workflow (`.github/workflows/release.yml`) for robust and silent automated installation and verification of the Kindle Previewer compiler on macOS.

---

## [1.1.0] - 2026-05-21

### Added
- **Native Dictionary Lookup support**: Added the official `<x-metadata>` wrapper inside the `dict.opf` package file containing `DictionaryInLanguage`, `DictionaryOutLanguage`, and `DefaultLookupIndex` tags.
- **AI Collaboration Recognition**: Added origin story and details of the AI pair-programming collaboration with Antigravity (powered by Gemini 3.5 Flash).

### Fixed
- **XML Namespace prefix binding**: Corrected namespace prefix from `xmlns:dx` to `xmlns:idx` inside all sharded XHTML files, allowing KindleGen to compile entry elements (`idx:entry`, `idx:orth`, `idx:infl`) without warnings or catalog failures.
- **Lowercased BookType**: Standardized the `BookType` metadata to lowercase `dictionary` for flawless indexing and cataloging on Kindle systems.
- **README badges links**: Corrected GitHub repository names from `Shobdo_Vandar` to `Shobdo-Vandar` in shields.io badges to resolve load errors.

### Removed
- **Heavy Installers**: Deleted large third-party setup files (`Aparajeyo Bangla Express - Dictionary.msi` and `aparajeyo_lite.zip`) from tracking and the workspace, successfully removing repository bloat.

---

## [1.0.0] - 2026-05-21

### Added
- **Kindle Dictionary Builder Pipeline**: Created the unified python pipeline `kindle_dictionary_builder.py` providing SQLite data ingestion, consolidation, normalisation, and sharding.
- **Staging Database Schema**: Relational SQLite database `lexicon.db` featuring ingestion tracking, duplicate reduction, morphological inflections, and source attribution metrics.
- **CI/CD Automation**: Automated release workflow triggering on tag push, downloading Amazon's compiler silently, and packaging compiled `.mobi` assets.
- **Git Ignore Config**: Set up workspace file ignores for compiler temporary products and platform binaries.
