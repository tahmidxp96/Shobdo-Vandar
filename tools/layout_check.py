import glob, os, re, subprocess, sys, time
sys.path.insert(0, '.')
import kindle_dictionary_builder as K
import mobi
d, ref = sys.argv[1:3]
K.init_database(); K.populate_staging(); K.build_master_lexicon()
K.KindleDictionaryCompiler('out', d).compile_all()
t = time.time()
kg = '/Applications/Kindle Previewer 3.app/Contents/lib/fc/bin/kindlegen'
r = subprocess.run([kg, 'out/dict.opf', '-o', 'o.mobi'], capture_output=True, text=True)
warn = sorted({l[:120] for l in r.stdout.splitlines() if 'arning' in l or 'rror' in l})
src = sum(os.path.getsize(f) for f in glob.glob('out/*.html'))
size = os.path.getsize('out/o.mobi') if os.path.exists('out/o.mobi') else 0
print(f'::notice title=size::{d} {ref} rc={r.returncode} {time.time()-t:.0f}s mobi={size} html={src} warn={warn[:6]}')
folder, path = mobi.extract('out/o.mobi')
text = open(path, encoding='utf-8', errors='replace').read()
for w in {'en-bn': ['happy', 'bank'], 'bn-en': ['হাত', 'অভিব্যক্তি'], 'bn-bn': ['শৈল', 'বিচি']}[d]:
    i = text.find(f'<b>{w}</b>')
    print(f'::notice title=entry::{ref} {w} at {i}: ' + text[max(0, i-200):i+1400].replace('\n', ' ').replace('%', '%25'))
print('::notice title=start::' + ref + text[:1500].replace('\n', ' '))
