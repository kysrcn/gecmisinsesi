"""Auditable orthographic heuristics; deliberately not a scholarly scansion engine."""
import re
import unicodedata
from itertools import combinations

VOWELS = set('aeıioöuüâîû')
LONG = set('âîû')
METERS = [
    ('Fâilâtün / Fâilâtün / Fâilâtün / Fâilün', '-.--' * 3 + '-.-'),
    ('Mefâîlün / Mefâîlün / Mefâîlün / Mefâîlün', '.---' * 4),
    ('Mefâîlün / Mefâîlün / Feûlün', '.---.---.--'),
    ('Feilâtün / Feilâtün / Feilâtün / Feilün', '..--' * 3 + '..-'),
    ('Mef‘ûlü / Mefâîlü / Mefâîlü / Feûlün', '--..--..--..--'),
]

def normalize(text):
    return unicodedata.normalize('NFC', text).replace('İ', 'i').replace('I', 'ı').lower()

def words(text):
    return re.findall(r'[a-zçğıöşüâîû]+', normalize(text))

def syllables(word):
    """Vowel nuclei; assign one intervening consonant to following onset."""
    nuclei = [i for i, c in enumerate(word) if c in VOWELS]
    if not nuclei:
        return []
    cuts = [0] + [max(a + 1, b - 1) for a, b in zip(nuclei, nuclei[1:])] + [len(word)]
    return [word[a:b] for a, b in zip(cuts, cuts[1:])]

def scan(line):
    tokens = words(line)
    out = []
    for wi, word in enumerate(tokens):
        for s in syllables(word):
            out.append({'text': s, 'word_index': wi, 'value': '-' if s[-1] not in VOWELS or any(c in LONG for c in s) else '.'})
    raw = ''.join(s['value'] for s in out)
    # End-of-line syllable is conventionally long; raw observation remains available.
    pattern = raw[:-1] + '-' if raw else ''
    wasl = [i + 1 for i, (a, b) in enumerate(zip(tokens, tokens[1:])) if a[-1] not in VOWELS and b[0] in VOWELS]
    return {'line': line, 'syllables': out, 'raw_pattern': raw, 'pattern': pattern, 'count': len(out), 'possible_wasl_after_words': wasl}

def compare(pattern, target):
    # Dynamic programming exposes insertions/deletions instead of silently padding.
    dp = [[0] * (len(target) + 1) for _ in range(len(pattern) + 1)]
    for i in range(len(pattern) + 1): dp[i][0] = i
    for j in range(len(target) + 1): dp[0][j] = j
    for i, a in enumerate(pattern, 1):
        for j, b in enumerate(target, 1):
            dp[i][j] = min(dp[i-1][j] + 1, dp[i][j-1] + 1, dp[i-1][j-1] + (a != b))
    return dp[-1][-1]

def common_suffix(items):
    if not items: return ''
    result = ''
    for chars in zip(*(x[::-1] for x in items)):
        if len(set(chars)) != 1: break
        result = chars[0] + result
    return result

# Only explicit pedagogic segmentation entries, never arbitrary suffix stripping.
ENDING_FORMS = {'gözlerim': ('göz', 'lerim'), 'sözlerim': ('söz', 'lerim'), 'yaşım': ('yaş', 'ım'), 'başım': ('baş', 'ım')}

def rhyme_group(lines, indices):
    tokenized = [words(lines[i]) for i in indices]
    if any(not w for w in tokenized): return None
    tails = [w[:] for w in tokenized]
    repeated = []
    while all(tails) and len({w[-1] for w in tails}) == 1:
        repeated.insert(0, tails[0][-1])
        for w in tails: w.pop()
    ends = [w[-1] if w else '' for w in tails]
    suffix_redif = ''
    forms = [ENDING_FORMS.get(w) for w in ends]
    if all(forms) and len({f[1] for f in forms}) == 1:
        suffix_redif = forms[0][1]
        ends = [f[0] for f in forms]
    rhyme = common_suffix(ends) if all(ends) else ''
    if not repeated and not rhyme and not suffix_redif: return None
    return {'lines': [i + 1 for i in indices], 'end_words': [w[-1] for w in tokenized],
            'word_redif_candidate': ' '.join(repeated), 'suffix_redif_candidate': suffix_redif,
            'rhyme_candidate': rhyme, 'rhyme_size': len(rhyme),
            'explanation': 'Ortak yazılı son karşılaştırıldı. Redif için aynı anlam ve dil bilgisi görevi insan tarafından doğrulanmalıdır; ses benzerliği ve cinas otomatik doğrulanmaz.'}

def analyze(text, selection=None):
    lines = [x.strip() for x in text.splitlines() if x.strip()]
    scanned = [scan(x) for x in lines]
    if not any(x['count'] for x in scanned):
        raise ValueError('En az bir Türkçe ünlü içeren dize girin.')
    rankings = []
    for name, target in METERS:
        distances = [compare(s['pattern'], target) for s in scanned]
        score = round(100 * (1 - sum(distances) / sum(max(s['count'], len(target)) for s in scanned)), 1)
        rankings.append({'name': name, 'pattern': target, 'similarity': score, 'distances': distances})
    rankings.sort(key=lambda x: -x['similarity'])
    if selection:
        groups = [rhyme_group(lines, [i - 1 for i in selection])]
    else:
        # Pairwise comparison retains rhyme subgroups in a gazel; never assumes all lines rhyme.
        groups = [rhyme_group(lines, pair) for pair in combinations(range(len(lines)), 2)]
    groups = [g for g in groups if g]
    return {'method': 'Yerel, kurallı ve sezgisel ön inceleme', 'lines': scanned, 'meters': rankings[:3], 'rhyme_groups': groups,
            'warnings': ['Benzerlik yüzdesi doğruluk olasılığı değildir. Yalnızca beş kalıp karşılaştırılır.',
                         'İmale, zihaf, med ve ulama uygulanmaz; olası ulama sınırları işaretlenir. Tarihî telaffuz ve eksik uzun ünlüler sonucu değiştirebilir.',
                         'Kafiye adayları yazı benzerliğidir. Ek çözümlemesi yalnızca küçük, açık bir örnek tablosuna dayanır.']}
