from pathlib import Path
import os
import re
import threading
from typing import Literal
from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field
from .analysis import analyze, normalize, words
from .data import SAMPLES
from .dictionary import lookup, LOCAL
from .music import compose_plan, render_wav
from .deployment import PublicGuard

ROOT = Path(__file__).parent
app = FastAPI(title='Geçmişin Sesi', version='1.3.0')
app.add_middleware(PublicGuard, public_mode=os.getenv('PUBLIC_MODE') == '1')
app.mount('/static', StaticFiles(directory=ROOT / 'static'), name='static')

class AnalysisRequest(BaseModel):
    text: str = Field(min_length=1, max_length=12000)
    rhyme_lines: list[int] | None = None

class DictionaryRequest(BaseModel):
    word: str = Field(min_length=1, max_length=80)
    context: str = Field(default='', max_length=12000)
    source: Literal['auto', 'local', 'tdk'] = 'auto'

@app.get('/')
def home(): return FileResponse(ROOT / 'static' / 'index.html')

@app.get('/health')
def health():
    return {'status': 'ok'}

@app.get('/api/samples')
def samples(): return SAMPLES

@app.get('/api/status')
def status(): return {'analysis': 'heuristic', 'ai': {'enabled': False, 'note': 'AI kullanılmaz. TDK seçilirse yalnız arama kelimesi TDK’ye gönderilir.'}, 'music': {'enabled': True, 'method': 'offline_rule_based', 'vocals': False}, 'dictionary': {'local_entries': len(LOCAL), 'tdk_available': True, 'tdk_note': 'Anahtarsız GTS bağlantısı; erişim arama sırasında sınanır.'}}

@app.post('/api/analyze')
def analysis(body: AnalysisRequest):
    lines = [x for x in body.text.splitlines() if x.strip()]
    if not 1 <= len(lines) <= 40: raise HTTPException(422, '1–40 dolu dize girin.')
    selected = body.rhyme_lines
    if selected is not None and (len(selected) < 2 or len(set(selected)) != len(selected) or any(i < 1 or i > len(lines) for i in selected)):
        raise HTTPException(422, 'Kafiye seçimi en az iki farklı ve geçerli dize numarası içermeli.')
    try: return analyze(body.text, selected)
    except ValueError as exc: raise HTTPException(422, str(exc))

@app.post('/api/dictionary')
def dictionary(body: DictionaryRequest):
    try:
        return lookup(body.word, body.context, body.source)
    except ValueError as exc:
        raise HTTPException(422, str(exc))



class MusicRequest(BaseModel):
    text: str = Field(min_length=1, max_length=3000)
    bpm: int = Field(default=84, ge=60, le=120)
    timbre: str = Field(default='strings', pattern='^(strings|flute)$')

MUSIC_DIR = Path(os.getenv('MUSIC_DIR', str(ROOT.parent / 'generated')))
MUSIC_LOCK = threading.Lock()

@app.post('/api/music')
def music(body: MusicRequest):
    try:
        plan = compose_plan(body.text, body.bpm, body.timbre)
    except ValueError as exc:
        raise HTTPException(422, str(exc))
    # Serialize synthesis and atomic writes; bound the number of cached files.
    if not MUSIC_LOCK.acquire(blocking=False):
        raise HTTPException(429, 'Başka bir melodi hazırlanıyor. Birkaç saniye sonra yeniden deneyin.')
    try:
        MUSIC_DIR.mkdir(parents=True, exist_ok=True)
        path = MUSIC_DIR / (plan['id'] + '.wav')
        if not path.exists():
            render_wav(plan, path)
        path.touch()
        files = sorted(MUSIC_DIR.glob('*.wav'), key=lambda p: p.stat().st_mtime)
        for old in files[:-20]:
            old.unlink(missing_ok=True)
    finally:
        MUSIC_LOCK.release()
    return dict(plan, audio_url='/api/music/' + plan['id'] + '.wav')

@app.get('/api/music/{filename}')
def music_audio(filename: str):
    if not re.fullmatch(r'[0-9a-f]{32}\.wav', filename):
        raise HTTPException(404, 'Ses bulunamadı.')
    path = MUSIC_DIR / filename
    if not path.is_file():
        raise HTTPException(404, 'Ses önbellekte bulunamadı. Şiirden yeniden oluşturun.')
    return FileResponse(path, media_type='audio/wav', filename='gecmisin-sesi-' + filename)
