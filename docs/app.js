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

  // --- Entries used by the demos ---
  // Copied from the v1.7.0 build. `more` holds what the small Kindle in the hero leaves out.
  const bangla = '<p class="gap"><small>বাংলা অর্থ</small></p>';
  const entries = {
    rice: { head: '<b>ভাত</b> /bhat/ <i>noun</i>', body: `<p><b>cooked rice</b></p>${bangla}<p><i>বিশেষণ</i> দীপ্ত, আলোকিত, উদ্ভাসিত</p><p><i>বিশেষ্য</i> ফুটন্ত জলে চাল সিদ্ধ করে প্রস্তুত খাবারবিশেষ, অন্ন</p>`, more: '<p class="gap"><small>উৎস</small> সংস্কৃত √ভা + ত; পালি ভত্ত &lt; সংস্কৃত ভক্ত</p>' },
    river: { head: '<b>নদী</b> /nodi/ <i>noun</i>', body: `<p><b>river</b></p>${bangla}<p><i>বিশেষ্য</i> … স্বাভাবিক জলপ্রবাহ; স্রোতস্বিনী, তটিনী, তরঙ্গিণী</p>`, more: '<p class="gap"><small>উৎস</small> সংস্কৃত √নদ্ + অ + ঈ</p>' },
    woman: { head: '<b>মহিলা</b> /mohila/ <i>noun</i>', body: `<p><b>woman</b><br><i>এই মহিলাটা কে? – Who is this woman?</i></p>${bangla}<p><i>বিশেষ্য</i></p><p class="in"><b>১</b> নারী, নারীজাতি<br><b>২</b> (বাং.) ভদ্র বা সম্ভ্রান্ত নারী</p>`, more: '<p class="gap"><small>উৎস</small> সংস্কৃত √মহ্ (=পূজা) + ইল +আ</p>' },
    cloud: { head: '<b>মেঘ</b> /megh/ <i>noun</i>', body: `<p class="in"><b>1</b> <b>cloud</b><br><b>2</b> <b>rain</b></p>${bangla}<p><i>বিশেষ্য</i></p><p class="in"><b>১</b> আকাশে ভাসমান জলীয় বাষ্পপুঞ্জ, জলধর, নীরদ</p>`, more: '<p class="gap"><small>উৎস</small> সংস্কৃত √মিহ্ + অ</p>' },
    love: { head: '<b>ভালোবাসা</b> /bhalōbaśa/ <i>verb</i>', body: `<p><b>to love</b></p>${bangla}<p><i>ক্রিয়া</i></p><p class="in"><b>১</b> প্রণয়যুক্ত বা প্রেমযুক্ত হওয়া<br><b>২</b> অনুরাগী হওয়া <i>(গান ভালোবাসে)</i></p>`, more: '<p class="gap"><small>উৎস</small> বাংলা ভালো + বাসা³</p>' },
    do: { head: '<b>করা</b> /kôra/ <i>verb</i>', body: `<p><b>to do</b><br><i>কাজটা করেছি – I have done the work</i></p>${bangla}<p><i>ক্রিয়া</i></p><p class="in"><b>১</b> কিছু সম্পাদন বা সাধন করা</p>` },
    eat: { head: '<b>খাওয়া</b> /khaōẇa/ <i>verb</i>', body: '<p class="in"><b>1</b> <b>to eat</b><br><i>আমার খাওয়া হল না। – I didn\'t end up eating.</i></p><p class="in"><b>2</b> <b>to drink</b></p>' },
    armoury: { head: '<b>armoury</b> <i>noun</i>', body: '<p><b>অস্ত্রাগার</b></p><p class="gap"><small>IN ENGLISH</small></p><p class="in">all the weapons and equipment that a country has<br><small>similar:</small> arsenal, armory</p>' }
  };

  // Tapped words and the ending each one loses; `parts` is explained in loom.js
  const words = {
    'bhater': { tapped: 'ভাতের', base: 'ভাত', parts: [{ t: 'ভা' }, { t: 'তে', keep: 'ত' }, { t: 'র', end: true }], ending: [3, 4], entry: 'rice' },
    'bhat-dari': { tapped: 'ভাত।', base: 'ভাত', parts: [{ t: 'ভাত' }, { t: '।', end: true }], ending: [3], entry: 'rice' },
    'nodir': { tapped: 'নদীর', base: 'নদী', parts: [{ t: 'নদী' }, { t: 'র', end: true }], ending: [3], entry: 'river' },
    'korchhilen': { tapped: 'করছিলেন', base: 'করা', parts: [{ t: 'কর' }, { t: 'ছিলেন', end: true }], ending: [2, 3, 4, 5, 6], added: 'া', entry: 'do' },
    'kheyechhi': { tapped: 'খেয়েছি', base: 'খাওয়া', parts: [{ t: 'খে', keep: 'খ' }, { t: 'য়েছি', end: true }], ending: [1, 2, 3, 4, 5, 6], added: 'াওয়া', entry: 'eat' },
    'manushgulor': { tapped: 'মানুষগুলোর', base: 'মানুষ', parts: [{ t: 'মানুষ' }, { t: 'গুলোর', end: true }], ending: [5, 6, 7, 8, 9] },
    'armouries': { tapped: 'armouries', base: 'armoury', parts: [{ t: 'armour' }, { t: 'ies', end: true }], ending: [6, 7, 8], added: 'y', entry: 'armoury' }
  };

  // `old` and `oldBangla` are what v1.6.1 showed, in its Bangla ➔ English and Bangla ➔ Bangla files
  const joined = {
    rice: { bangla: 'ভাত', english: 'cooked rice', old: ['CHOPSUEYমুরগিবা গোমাংস'], oldBangla: 'ভাত 1 [ bhāta 1 ] বিণ. দীপ্ত, আলোকিত, উদ্ভাসিত (প্রভাত, প্রতিভাত)। …' },
    river: { bangla: 'নদী', english: 'river', old: ['HANDPRINT', 'RIVER', 'RIPOFF'], oldBangla: 'নদী [ nadī ] বি. পর্বত, হ্রদ বা অন্য কোনো জলপ্রবাহ থেকে …' },
    woman: { bangla: 'মহিলা', english: 'woman', old: ['FEMALE MALE', 'WOMANED', 'WOMANS', 'WOMANING'], oldBangla: 'মহিলা [ mahilā ] বি. ১. নারী, নারীজাতি; ২. (বাং.) ভদ্র বা সম্ভ্রান্ত নারী। …' },
    cloud: { bangla: 'মেঘ', english: 'cloud', old: ['CLOUD UP', 'CLOUDS UP'], oldBangla: 'মেঘ [ mēgha ] বি. 1 আকাশে ভাসমান জলীয় বাষ্পপুঞ্জ, জলধর, নীরদ; …' },
    love: { bangla: 'ভালোবাসা', english: 'to love', old: null, oldBangla: 'ভালোবাসা [ bhālō-bāsā ] ক্রি. ১. প্রণয়যুক্ত বা প্রেমযুক্ত হওয়া; …' }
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
    popupWordTitle.innerHTML = entries[word.entry].head;
    popupWordDef.innerHTML = entries[word.entry].body;
    popupDictSource.textContent = word.entry === 'armoury' ? 'Shobdo Vandar English–Bangla' : 'Shobdo Vandar Bangla';
    popup.style.display = 'block';
  }

  kindleWords.forEach(el => el.addEventListener('click', () => openPopup(el)));
  document.getElementById('popup-close-btn').addEventListener('click', closePopup);
  document.addEventListener('click', e => {
    if (!popup.contains(e.target) && !e.target.classList.contains('kindle-word')) closePopup();
  });
  openPopup(kindleWords[0]);

  /** Fills a row of word buttons and returns a function that presses one. */
  function chipRow(row, items, label, onChoose) {
    const press = id => [...row.children].forEach(c => c.setAttribute('aria-pressed', c.dataset.word === id));
    Object.entries(items).forEach(([id, item]) => {
      const chip = make('button', 'word-chip', label(item));
      chip.type = 'button';
      chip.dataset.word = id;
      chip.addEventListener('click', () => onChoose(id, true));
      row.append(chip);
    });
    return press;
  }

  /** Plays a demo once when it first comes into view, unless the visitor has already used it. */
  function playWhenSeen(canvas, row, id, choose) {
    choose(id, false);
    const seen = new IntersectionObserver(found => {
      if (!found.some(f => f.isIntersecting)) return;
      seen.disconnect();
      if (row.querySelector('[aria-pressed="true"]').dataset.word === id) choose(id, true);
    }, { threshold: 0.8 });
    seen.observe(canvas);
  }

  // --- What's new: two dictionaries sewn into one ---
  const joinCanvas = document.getElementById('join-cloth');
  const joinChips = document.getElementById('join-chips');
  const joiner = Loom.joiner(joinCanvas);
  const newEntry = document.getElementById('entry-new');
  const pressJoin = chipRow(joinChips, joined, item => item.bangla, chooseJoin);

  function chooseJoin(id, play) {
    const item = joined[id], entry = entries[id];
    pressJoin(id);
    const list = make('ol');
    list.append(...(item.old || []).map(text => make('li', '', text)));
    document.getElementById('entry-old-english').replaceChildren(make('b', '', item.bangla), item.old ? (item.old.length > 1 ? list : make('p', '', item.old[0])) : make('p', '', 'No entry found'));
    document.getElementById('entry-old-bangla').replaceChildren(make('b', '', item.bangla), make('p', '', item.oldBangla));
    newEntry.innerHTML = `<p>${entry.head}</p>${entry.body}${entry.more || ''}`;
    newEntry.classList.toggle('is-waiting', play && !Loom.still());
    joinCanvas.setAttribute('aria-label', `Two pieces of cloth, ${item.bangla} and ${item.english}, sewn together with red thread`);
    joiner.show(item, { play, onSettle: () => newEntry.classList.remove('is-waiting') });
  }

  // --- The ending comes loose ---
  const chips = document.getElementById('word-chips');
  const endingSum = document.getElementById('ending-sum');
  const endingCanvas = document.getElementById('ending-cloth');
  const unraveller = Loom.unraveller(endingCanvas);
  const pressEnding = chipRow(chips, words, item => item.tapped, choose);

  function choose(id, play) {
    const word = words[id];
    pressEnding(id);
    codeList(document.getElementById('ending-codes'), word.tapped, word.ending);
    const chars = Loom.letters(word.tapped);
    const dropped = word.ending.map(i => chars[i].glyph.replace('◌', '')).join('');
    const sign = text => (/^\p{M}/u.test(text) ? '◌' : '') + text;
    endingSum.replaceChildren(word.tapped, make('i', '', ' − '), make('s', '', sign(dropped)),
      ...(word.added ? [make('i', '', ' + '), sign(word.added)] : []), make('i', '', ' = '), make('b', '', word.base));
    unraveller.show(word, { play });
  }

  document.documentElement.style.setProperty('--par', `url(${Loom.borderImage()})`);
  Loom.ready('ভাতের armouries').then(() => {
    playWhenSeen(joinCanvas, joinChips, 'rice', chooseJoin);
    playWhenSeen(endingCanvas, chips, 'bhater', choose);
  });
  weave(woven);

  let lastWidth = innerWidth, resizing;
  addEventListener('resize', () => {
    if (innerWidth === lastWidth) return;
    lastWidth = innerWidth;
    clearTimeout(resizing);
    resizing = setTimeout(() => { weave(woven, true); unraveller.redraw(); joiner.redraw(); }, 200);
  });


  // --- GitHub API Integration ---
  const repoOwner = 'tahmidxp96';
  const repoName = 'Shobdo-Vandar';
  const apiEndpoint = `https://api.github.com/repos/${repoOwner}/${repoName}/releases/latest`;

  const releaseStatusText = document.getElementById('release-status-text');
  const releaseMetaContainer = document.getElementById('release-meta-container');
  const releaseVerTag = document.getElementById('release-ver-tag');
  const releaseDateEl = document.getElementById('release-date');

  // Download buttons by the dictionary code in the file name
  const downloads = { 'en-bn': document.getElementById('dl-en-bn'), 'bn': document.getElementById('dl-bn') };

  // Fallback version static assets (used if API fails or rate-limits)
  const defaultVersion = 'v1.7.0';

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

      // Point the download buttons at the latest files and show their sizes
      (data.assets || []).forEach(asset => {
        const [, code] = asset.name.match(/^Shobdo_Vandar_(.+?)_v.*\.mobi$/) || [];
        const button = downloads[code];
        if (!button) return;
        button.href = asset.browser_download_url;
        const size = formatBytesToMB(asset.size);
        if (size) button.closest('.download-card').querySelector('[data-size]').textContent = `~${size}`;
      });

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
