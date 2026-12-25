import glob, os, sys, time, mobi
for d, words in {'en-bn': ['happy', 'walked'], 'bn-en': ['হাত', 'মহিলা'], 'bn-bn': ['বিচি']}.items():
    p = glob.glob(f'build/{d}/*.mobi')[0]
    text = open(mobi.extract(p)[1], encoding='utf-8', errors='replace').read()
    print(f'::notice title=size::{sys.argv[1]} {d} mobi={os.path.getsize(p)} cover={"cover" in open(f"build/{d}/dict.opf").read()}')
    for w in words:
        i = text.rfind(f'<b>{w}</b>')
        print(f'::notice title=entry::{sys.argv[1]} {d} ' + text[i:i+1000].replace('\n', ' ').replace('%', '%25'))
