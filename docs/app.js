document.addEventListener('DOMContentLoaded', () => {
  // --- Tabs ---
  const tabButtons = document.querySelectorAll('.tab-btn[data-tab]');
  const tabPanes = document.querySelectorAll('.tab-pane');

  tabButtons.forEach(btn => {
    btn.addEventListener('click', () => {
      tabButtons.forEach(b => b.classList.toggle('active', b === btn));
      tabPanes.forEach(p => p.classList.toggle('active', p.id === `tab-${btn.dataset.tab}`));
    });
  });

  const nextTabs = document.querySelectorAll('#next-tabs [role="tab"]');
  nextTabs.forEach((tab, i) => {
    tab.tabIndex = i ? -1 : 0;
    tab.addEventListener('click', () => {
      nextTabs.forEach(t => {
        const on = t === tab;
        t.classList.toggle('active', on);
        t.setAttribute('aria-selected', on);
        t.tabIndex = on ? 0 : -1;
        document.getElementById(t.getAttribute('aria-controls')).hidden = !on;
      });
    });
    tab.addEventListener('keydown', e => {
      const step = { ArrowRight: 1, ArrowLeft: -1 }[e.key];
      if (!step) return;
      const next = nextTabs[(i + step + nextTabs.length) % nextTabs.length];
      next.click();
      next.focus();
    });
  });

  // --- Words used by the demos ---
  // Entries are copied from the v1.6.1 build and shortened. `parts` marks the ending, see loom.js.
  const RICE = ['ভাত 1 [ bhāta 1 ] বিণ. দীপ্ত, আলোকিত, উদ্ভাসিত।', 'ভাত 2 [ bhāta 2 ] বি. ফুটন্ত জলে চাল সিদ্ধ করে প্রস্তুত খাবারবিশেষ, অন্ন।'];
  const NOT_FOUND = 'No entry found';
  const words = {
    'bhater': {
      tapped: 'ভাতের', base: 'ভাত', parts: [{ t: 'ভা' }, { t: 'তে', keep: 'ত' }, { t: 'র', end: true }],
      ending: [3, 4], line: ['গরম ', ' গন্ধে ঘর ভরে গেল।'], entry: RICE, dict: 'Bangla ➔ Bangla', old: NOT_FOUND
    },
    'bhat-dari': {
      tapped: 'ভাত।', base: 'ভাত', parts: [{ t: 'ভাত' }, { t: '।', end: true }],
      ending: [3], line: ['আজ রান্না হয়েছে শুধু ', ''], entry: RICE, dict: 'Bangla ➔ Bangla', old: NOT_FOUND
    },
    'nodir': {
      tapped: 'নদীর', base: 'নদী', parts: [{ t: 'নদী' }, { t: 'র', end: true }],
      ending: [3], line: ['', ' ধারে সন্ধ্যা নামছে।'],
      entry: ['নদী [ nadī ] বি. … স্বাভাবিক জলপ্রবাহ; স্রোতস্বিনী, তটিনী, তরঙ্গিণী।'], dict: 'Bangla ➔ Bangla', old: NOT_FOUND
    },
    'korechhilen': {
      tapped: 'করেছিলেন', base: 'করা', parts: [{ t: 'ক' }, { t: 'রে', keep: 'র' }, { t: 'ছিলেন', end: true }],
      ending: [2, 3, 4, 5, 6, 7], added: 'া', line: ['কাজটি তিনি একাই ', ' বলে শুনেছি।'],
      entry: ['করা [ karā ] ক্রি.', '১. কিছু সম্পাদন বা সাধন করা (কাজ করা, রান্না করা, ঝগড়া করা);', '… ৩. নির্মাণ করা, তৈরি করা (বাড়ি করা); …'], dict: 'Bangla ➔ Bangla', old: NOT_FOUND
    },
    'kheyechhi': {
      tapped: 'খেয়েছি', base: 'খাওয়া', parts: [{ t: 'খে', keep: 'খ' }, { t: 'য়েছি', end: true }],
      ending: [1, 2, 3, 4, 5, 6], added: 'াওয়া', line: ['আমরা ', ', এবার তোমরা বসো।'],
      entry: ['খাওয়া [ khāōẏā ] ক্রি.', '১. ভোজন করা, আহার করা;', '২. পান করা (চা দুধ খাওয়া); …'], dict: 'Bangla ➔ Bangla', old: NOT_FOUND
    },
    'manushgulor': {
      tapped: 'মানুষগুলোর', base: 'মানুষ', parts: [{ t: 'মানুষ' }, { t: 'গুলোর', end: true }],
      ending: [5, 6, 7, 8, 9], line: ['মেলায় ', ' মুখে হাসি।'],
      entry: ['মানুষ [ mānuṣa ] বি.', '1 হোমো সাপিয়েনস প্রজাতির প্রাণী, মনুষ্য, নর (মানুষ মরণশীল);', '2 ব্যক্তি (মেয়েমানুষ, মনের মানুষ)। …'], dict: 'Bangla ➔ Bangla', old: NOT_FOUND
    },
    'armouries': {
      tapped: 'armouries', base: 'armoury', parts: [{ t: 'armour' }, { t: 'ies', end: true }],
      ending: [6, 7, 8], added: 'y', line: ['The old ', ' stood empty that winter.'],
      entry: ['অস্ত্রাগার'], dict: 'English ➔ Bangla', old: 'The entry opens, but it has no meaning in it'
    }
  };

  const make = (tag, className, text) => {
    const el = document.createElement(tag);
    if (className) el.className = className;
    if (text !== undefined) el.textContent = text;
    return el;
  };

  function codeList(list, text, ending = []) {
    list.replaceChildren(...Loom.letters(text).map((letter, i) => {
      const li = make('li', ending.includes(i) ? 'is-ending' : '');
      li.append(make('b', '', letter.glyph), make('code', '', letter.code));
      return li;
    }));
  }

  // --- Hero loom ---
  const weaveInput = document.getElementById('weave-input');
  const weaveCodes = document.getElementById('weave-codes');
  const weaveConjuncts = document.getElementById('weave-conjuncts');
  const clothCanvas = document.getElementById('loom-cloth');
  const kindle = document.getElementById('kindle-simulator');
  const heroContent = document.querySelector('.hero-content');
  const loom = Loom.cloth(clothCanvas, document.getElementById('loom-shuttle'), {
    left: () => heroContent.getBoundingClientRect().left,
    room: () => {
      const from = heroContent.getBoundingClientRect().left, k = kindle.getBoundingClientRect().left;
      // Beside the text the Kindle covers part of the cloth; below it, the cloth is free
      return (k > heroContent.getBoundingClientRect().right ? k - 40 : clothCanvas.clientWidth - from) - from;
    }
  });
  let woven = 'শব্দ ভান্ডার';

  function weave(text, instant) {
    woven = text;
    clothCanvas.setAttribute('aria-label', `${text} woven in white thread on indigo Jamdani cloth`);
    codeList(weaveCodes, text);
    const items = [...weaveCodes.children];
    const joined = Loom.conjuncts(text);
    weaveConjuncts.textContent = joined.length ? `Joined letters: ${joined.map(j => `${Array.from(j).join(' + ').replace(/্/g, '◌্')} = ${j}`).join(',  ')}` : '';
    Loom.ready(text).then(() => {
      if (woven !== text) return;
      loom.weave(text, { instant, onProgress: p => items.forEach((li, i) => li.classList.toggle('is-woven', i < p * items.length + 0.01)) });
    });
  }

  document.getElementById('weave-form').addEventListener('submit', e => {
    e.preventDefault();
    weave(weaveInput.value.trim().replace(/\s+/g, ' ') || 'শব্দ ভান্ডার');
    scrollTo({ top: 0, behavior: Loom.still() ? 'auto' : 'smooth' });
  });

  // --- Kindle Lookup Simulator ---
  const popup = document.getElementById('kindle-lookup-popup');
  const popupWordTitle = document.getElementById('popup-word-title');
  const popupWordDef = document.getElementById('popup-word-def');
  const popupDictSource = document.getElementById('popup-dict-source');
  const kindleWords = document.querySelectorAll('.kindle-word');
  const closePopup = () => {
    popup.style.display = 'none';
    kindleWords.forEach(w => w.classList.remove('is-tapped'));
  };

  function openPopup(el) {
    const word = words[el.dataset.word];
    kindleWords.forEach(w => w.classList.toggle('is-tapped', w === el));
    popupWordTitle.textContent = word.base;
    popupWordDef.replaceChildren(...word.entry.map(line => make('p', '', line)));
    popupDictSource.textContent = `Shobdo Vandar ${word.dict}`;
    popup.style.display = 'block';
  }

  kindleWords.forEach(el => el.addEventListener('click', () => openPopup(el)));
  document.getElementById('popup-close-btn').addEventListener('click', closePopup);
  document.addEventListener('click', e => {
    if (!popup.contains(e.target) && !e.target.classList.contains('kindle-word')) closePopup();
  });
  openPopup(kindleWords[0]);

  // --- What's new: the ending comes loose ---
  const chips = document.getElementById('word-chips');
  const popupOld = document.getElementById('popup-old');
  const popupNew = document.getElementById('popup-new');
  const endingSum = document.getElementById('ending-sum');
  const endingCanvas = document.getElementById('ending-cloth');
  const unraveller = Loom.unraveller(endingCanvas);

  function choose(id, play) {
    const word = words[id];
    [...chips.children].forEach(c => c.setAttribute('aria-pressed', c.dataset.word === id));
    codeList(document.getElementById('ending-codes'), word.tapped, word.ending);
    const chars = Loom.letters(word.tapped);
    const dropped = word.ending.map(i => chars[i].glyph.replace('◌', '')).join('');
    endingSum.replaceChildren(word.tapped, make('i', '', ' − '), make('s', '', (/^\p{M}/u.test(dropped) ? '◌' : '') + dropped),
      ...(word.added ? [make('i', '', ' + '), (/^\p{M}/u.test(word.added) ? '◌' : '') + word.added] : []), make('i', '', ' = '), make('b', '', word.base));
    document.querySelectorAll('[data-line]').forEach(line => line.replaceChildren(word.line[0], make('mark', '', word.tapped), word.line[1]));
    popupOld.replaceChildren(make('b', '', word.tapped), make('p', '', word.old));
    popupNew.replaceChildren(make('b', '', word.base), ...word.entry.map(line => make('p', '', line)));
    popupNew.classList.toggle('is-waiting', play && !Loom.still());
    unraveller.show(word, { play, onSettle: () => popupNew.classList.remove('is-waiting') });
  }

  Object.entries(words).forEach(([id, word]) => {
    const chip = make('button', 'word-chip', word.tapped);
    chip.type = 'button';
    chip.dataset.word = id;
    chip.addEventListener('click', () => choose(id, true));
    chips.append(chip);
  });

  document.documentElement.style.setProperty('--par', `url(${Loom.borderImage()})`);
  Loom.ready('ভাতের armouries').then(() => {
    choose('bhater', false);
    // The first word plays by itself once it is in view; after that, only on a tap
    const seen = new IntersectionObserver(entries => {
      if (!entries.some(e => e.isIntersecting)) return;
      seen.disconnect();
      if (chips.querySelector('[aria-pressed="true"]').dataset.word === 'bhater') choose('bhater', true);
    }, { threshold: 0.8 });
    seen.observe(endingCanvas);
  });
  weave(woven);

  let lastWidth = innerWidth, resizing;
  addEventListener('resize', () => {
    if (innerWidth === lastWidth) return;
    lastWidth = innerWidth;
    clearTimeout(resizing);
    resizing = setTimeout(() => { weave(woven, true); unraveller.redraw(); }, 200);
  });


  // --- GitHub API Integration ---
  const repoOwner = 'tahmidxp96';
  const repoName = 'Shobdo-Vandar';
  const apiEndpoint = `https://api.github.com/repos/${repoOwner}/${repoName}/releases/latest`;

  const releaseStatusText = document.getElementById('release-status-text');
  const releaseMetaContainer = document.getElementById('release-meta-container');
  const releaseVerTag = document.getElementById('release-ver-tag');
  const releaseDateEl = document.getElementById('release-date');

  // DOM references for download buttons
  const dlEnBnBtn = document.getElementById('dl-en-bn');
  const dlBnEnBtn = document.getElementById('dl-bn-en');
  const dlBnBnBtn = document.getElementById('dl-bn-bn');

  // Fallback version static assets (used if API fails or rate-limits)
  const defaultVersion = 'v1.6.1';

  function formatGitHubDate(dateString) {
    const options = { year: 'numeric', month: 'long', day: 'numeric' };
    const date = new Date(dateString);
    return date.toLocaleDateString('en-US', options);
  }

  function formatBytesToMB(bytes) {
    if (!bytes) return null;
    return `${(bytes / (1024 * 1024)).toFixed(1)} MB`;
  }

  // Attempt to fetch latest release metadata
  fetch(apiEndpoint)
    .then(response => {
      if (!response.ok) {
        throw new Error(`GitHub API returned status: ${response.status}`);
      }
      return response.json();
    })
    .then(data => {
      const tagName = data.tag_name;
      const publishedAt = data.published_at;
      const formattedDate = formatGitHubDate(publishedAt);

      // Update Release Info Bar
      releaseStatusText.innerHTML = `🟢 Live connection established.`;
      releaseVerTag.textContent = tagName;
      releaseDateEl.textContent = formattedDate;
      releaseMetaContainer.style.display = 'block';

      // Look through release assets to update download buttons with exact URLs and sizes
      let enBnFound = false;
      let bnEnFound = false;
      let bnBnFound = false;

      if (data.assets && data.assets.length > 0) {
        data.assets.forEach(asset => {
          const name = asset.name;
          const url = asset.browser_download_url;
          const sizeMB = formatBytesToMB(asset.size);

          if (name.includes('en-bn') && name.endsWith('.mobi')) {
            dlEnBnBtn.href = url;
            if (sizeMB) {
              const sizeLabel = dlEnBnBtn.closest('.download-card').querySelector('.stat-val:nth-child(2)');
              // Let's find the specific stat-item containing file size
              const cardStats = dlEnBnBtn.closest('.download-card').querySelectorAll('.stat-item');
              cardStats.forEach(stat => {
                if (stat.querySelector('.stat-label').textContent.toUpperCase().includes('SIZE')) {
                  stat.querySelector('.stat-val').textContent = `~${sizeMB}`;
                }
              });
            }
            enBnFound = true;
          } else if (name.includes('bn-en') && name.endsWith('.mobi')) {
            dlBnEnBtn.href = url;
            if (sizeMB) {
              const cardStats = dlBnEnBtn.closest('.download-card').querySelectorAll('.stat-item');
              cardStats.forEach(stat => {
                if (stat.querySelector('.stat-label').textContent.toUpperCase().includes('SIZE')) {
                  stat.querySelector('.stat-val').textContent = `~${sizeMB}`;
                }
              });
            }
            bnEnFound = true;
          } else if (name.includes('bn-bn') && name.endsWith('.mobi')) {
            dlBnBnBtn.href = url;
            if (sizeMB) {
              const cardStats = dlBnBnBtn.closest('.download-card').querySelectorAll('.stat-item');
              cardStats.forEach(stat => {
                if (stat.querySelector('.stat-label').textContent.toUpperCase().includes('SIZE')) {
                  stat.querySelector('.stat-val').textContent = `~${sizeMB}`;
                }
              });
            }
            bnBnFound = true;
          }
        });
      }

      console.log(`GitHub release API parsed successfully. Version loaded: ${tagName}`);
    })
    .catch(error => {
      console.warn('Could not fetch latest release info from GitHub API. Falling back to default links.', error);
      
      // Fallback UI
      releaseStatusText.innerHTML = `🟡 Offline/Cached Mode.`;
      releaseVerTag.textContent = defaultVersion;
      releaseDateEl.textContent = 'December 2026';
      releaseMetaContainer.style.display = 'block';
    });
});
