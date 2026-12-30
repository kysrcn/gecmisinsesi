"""Editorial glossary plus opt-in TDK GTS lookup. Only search words leave host."""
import csv
import re
import threading
import time
from collections import OrderedDict
from pathlib import Path
from urllib.parse import urlencode
import httpx
from .analysis import normalize, words
from .data import LEXICON, ALIASES

LOCAL = dict(LEXICON)
with (Path(__file__).parent / 'lexicon' / 'divan.tsv').open(encoding='utf-8') as stream:
    for row in csv.reader(stream, delimiter='\t'):
        if not row or row[0].startswith('#'): continue
        lemma, meaning, context, cues = row
        if lemma in LOCAL: raise ValueError('Duplicate lemma: ' + lemma)
        LOCAL[lemma] = [{'meaning': meaning, 'context': context, 'cues': [s for s in cues.split(',') if s]}]

SPELLINGS = {'ā':'â','ī':'î','ū':'û','ḥ':'h','ḫ':'h','ḳ':'k','Ḳ':'k','ṣ':'s','ẓ':'z','ṭ':'t','ḍ':'d','ġ':'g','ñ':'n'}
EXPLICIT = dict(ALIASES, **{'şem\'':'şem','şem‘':'şem','şem’':'şem','dutuşan':'tutuşmak','denlü':'denli', 'zülfü':'zülf','gönlüm':'gönül','gönlünde':'gönül','gönlünden':'gönül','aşığın':'âşık','âşığın':'âşık'})
SUFFIXES = ('lerindeki','larındaki','lerinden','larından','lerinde','larında','lerimin','larımın','lerim','larım','lerin','ların','inden','ından','ünden','undan','indeki','ındaki','ünde','unda','inde','ında','den','dan','ten','tan','ler','lar','nin','nın','nün','nun','im','ım','um','üm','in','ın','un','ün','yi','yı','yu','yü','ye','ya','de','da','te','ta','i','ı','u','ü','e','a')

def clean(word):
    value = normalize(word.strip())
    value = ''.join(SPELLINGS.get(c,c) for c in value)
    return value.strip(' .,;:!?“”"()[]{}\n\t').replace('’', "'").replace('‘', "'").rstrip("'")

def fold(word): return word.translate(str.maketrans('âîû', 'aiu'))

FOLDED = {}
for lemma in LOCAL:
    FOLDED.setdefault(fold(lemma), []).append(lemma)

def match_local(query):
    if query in LOCAL: return [(query, 'exact')]
    if query in EXPLICIT and EXPLICIT[query] in LOCAL: return [(EXPLICIT[query], 'known_form')]
    if query in FOLDED: return [(x, 'spelling_variant') for x in FOLDED[query]]
    # Persian izafet and productive endings are candidates, never certain lemmatization.
    stems = []
    if re.search(r"[-'][ıiuü]$",query): stems.append(query[:-2])
    for suffix in SUFFIXES:
        if query.endswith(suffix) and len(query)-len(suffix)>=2:
            stems.append(query[:-len(suffix)])
    found = []
    for stem in stems:
        for lemma in ([stem] if stem in LOCAL else FOLDED.get(fold(stem), [])):
            if lemma not in [x[0] for x in found]: found.append((lemma, 'stem_candidate'))
    return found[:5]

class TDKClient:
    def __init__(self):
        self.cache = OrderedDict()
        self.lock = threading.Lock()
        self.last_request = 0.0
    def search(self, term):
        # One request per miss; at most 2 in a lookup, no retries or bulk scraping.
        with self.lock:
            now = time.monotonic()
            cached = self.cache.get(term)
            if cached and cached[0] > now:
                self.cache.move_to_end(term)
                return cached[1], True
            if now - self.last_request < .5:
                return {'state':'busy','entries':[]}, False
            self.last_request = now
        try:
            with httpx.Client(timeout=4.0, follow_redirects=False, trust_env=False) as client:
                response = client.get('https://sozluk.gov.tr/gts', params={'ara': term}, headers={'Accept':'application/json','User-Agent':'GecmisinSesi-Education/1.2'})
            if response.status_code == 429: return {'state':'rate_limited','entries':[]}, False
            response.raise_for_status()
            if len(response.content) > 1_000_000: raise ValueError('Oversized dictionary response')
            payload = response.json()
            if isinstance(payload, dict) and payload.get('error'):
                result = {'state':'not_found' if 'bulunamad' in str(payload['error']).lower() else 'unavailable','entries':[]}
            elif isinstance(payload, list):
                entries = []
                for article in payload[:10]:
                    if not isinstance(article,dict): continue
                    for meaning in (article.get('anlamlarListe') or [])[:20]:
                        if not isinstance(meaning,dict) or not isinstance(meaning.get('anlam'),str): continue
                        entries.append({'lemma':str(article.get('madde') or term), 'meaning':meaning['anlam'], 'context':'TDK sözlük anlamıdır; şiirdeki anlam otomatik seçilmemiştir.', 'cues':[], 'matched_cues':[], 'source':'TDK · Güncel Türkçe Sözlük', 'source_url':'https://sozluk.gov.tr/gts?'+urlencode({'ara':term}), 'match_type':'tdk_exact_query', 'labels':[str(x.get('tam_adi','')) for x in meaning.get('ozelliklerListe',[]) if isinstance(x,dict)]})
                if not entries and payload: raise ValueError('Unexpected TDK schema')
                result = {'state':'found' if entries else 'not_found','entries':entries}
            else: raise ValueError('Unexpected TDK schema')
        except (httpx.HTTPError, ValueError, TypeError):
            return {'state':'unavailable','entries':[]}, False
        with self.lock:
            self.cache[term] = (time.monotonic() + (3600 if result['entries'] else 300), result)
            self.cache.move_to_end(term)
            while len(self.cache)>256: self.cache.popitem(last=False)
        return result, False

TDK = TDKClient()

def lookup(word, context='', source='auto'):
    query = clean(word)
    if not re.fullmatch(r"[a-zçğıöşüâîû]+(?:[-' ][a-zçğıöşüâîû]+)*",query):
        raise ValueError('Latin harfleriyle bir kelime veya tamlama girin.')
    matches = match_local(query)
    ctx = set(words(context))
    entries = []
    if source!='tdk':
        for lemma, kind in matches:
            for item in LOCAL[lemma]:
                entries.append(dict(item, lemma=lemma, matched_cues=sorted(ctx.intersection(item['cues'])), source='Yerel divan sözlüğü · Editoryal', source_url=None, match_type=kind, labels=['Uzman incelemesi bekleyen kısa açıklama']))
        entries.sort(key=lambda e:-len(e['matched_cues']))
    tdk = {'state':'not_requested','cached':False,'queried':[]}
    # Uncertain suffix matches don't suppress the exact online lookup.
    if source=='tdk' or (source=='auto' and (not matches or all(kind=='stem_candidate' for _,kind in matches))):
        term = query
        result, cached = TDK.search(term)
        tdk.update(state=result['state'],cached=cached,queried=[term])
        entries.extend(result['entries'])
    candidates = []
    if query in EXPLICIT and EXPLICIT[query] not in LOCAL:
        candidates.append({'word':EXPLICIT[query], 'reason':'Bilinen tarihî biçim için güncel madde önerisi; anlamı bağlamla doğrulayın.'})
    if not any(e['source'].startswith('TDK') for e in entries) and fold(query)!=query:
        candidates.append({'word':fold(query),'reason':'Uzun ünlü işareti olmadan yeniden arama önerisi; eş anlam garantisi değildir.'})
    if source=='tdk':
        candidates += [{'word':lemma,'reason':'Yerel sözlükteki olası madde; kök kesinleştirilmedi.'} for lemma,_ in matches if lemma!=query]
    return {'query':query,'lemma': entries[0]['lemma'] if entries else query,'entries':entries, 'tdk':tdk,'suggestions':candidates[:6], 'local_entry_count':len(LOCAL),
            'method':'Yerel açıklamalar anahtar sözcüklerle sıralanır; ekten türetilen kökler yalnız adaydır. TDK anlamları şiir bağlamına otomatik atanmaz.'}
