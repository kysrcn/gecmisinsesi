import io
import tempfile
import unittest
import wave
from pathlib import Path
from unittest.mock import patch
from fastapi.testclient import TestClient
from app.main import app
from app.music import compose_plan, render_wav

client = TestClient(app)

class MusicTests(unittest.TestCase):
    def test_rhythm_from_syllables(self):
        p=compose_plan('Saçma ey göz', 60)
        self.assertEqual([n['syllable'] for n in p['notes']], ['saç','ma','ey','göz'])
        self.assertEqual([n['duration'] for n in p['notes']], [1,.5,1,1])
        self.assertEqual(p['notes'][-1]['midi'],62)
        self.assertEqual(p['duration_seconds'],4.6)
    def test_repeatable_and_sensitive_to_poem(self):
        a=compose_plan('Gönlümde kalan ses',84)
        self.assertEqual(a,compose_plan('Gönlümde kalan ses',84))
        b=compose_plan('Defterde kalan söz',84)
        self.assertNotEqual(a['id'],b['id'])
        self.assertNotEqual([n['midi'] for n in a['notes']],[n['midi'] for n in b['notes']])
        self.assertGreater(compose_plan('Gönlümde kalan ses',60)['duration_seconds'],a['duration_seconds'])
    def test_wav_audio_has_nonzero_samples(self):
        with tempfile.TemporaryDirectory() as td:
            for timbre in ['flute','strings']:
                p=compose_plan('Bir ses',84,timbre)
                path=Path(td)/'song.wav'
                render_wav(p,path)
                with wave.open(str(path),'rb') as w:
                    self.assertEqual(w.getframerate(),22050)
                    self.assertEqual(w.getnchannels(),1)
                    self.assertAlmostEqual(w.getnframes()/w.getframerate(),p['duration_seconds'],places=3)
                    self.assertTrue(any(w.readframes(w.getnframes())))
                self.assertFalse(path.with_suffix('.tmp').exists())
    def test_generate_play_download_without_external_service(self):
        with tempfile.TemporaryDirectory() as td, patch('app.main.MUSIC_DIR',Path(td)):
            result=client.post('/api/music',json={'text':'Saçma ey göz','bpm':84,'timbre':'flute'})
            self.assertEqual(result.status_code,200)
            d=result.json()
            audio=client.get(d['audio_url'])
            self.assertEqual(audio.status_code,200)
            self.assertIn('audio/wav',audio.headers['content-type'])
            self.assertIn('attachment',audio.headers['content-disposition'])
            self.assertEqual(audio.content[:4],b'RIFF')
            with wave.open(io.BytesIO(audio.content)) as w:
                self.assertGreater(w.getnframes(),22050)
            self.assertEqual(len(list(Path(td).glob('*.wav'))),1)
            again=client.post('/api/music',json={'text':'Saçma ey göz','bpm':84,'timbre':'flute'}).json()
            self.assertEqual(again['audio_url'],d['audio_url'])
            self.assertEqual(client.get('/api/music/not-a-file.wav').status_code,404)
            self.assertEqual(client.get('/api/music/'+'0'*32+'.wav').status_code,404)
    def test_invalid_and_duration_limit(self):
        for body in [{'text':'  '},{'text':'123'},{'text':'su','bpm':59},{'text':'su','timbre':'unknown'}, {'text':'su\n'*13}, {'text':'göz '*500}]:
            self.assertEqual(client.post('/api/music',json=body).status_code,422)
    def test_cache_is_bounded(self):
        with tempfile.TemporaryDirectory() as td, patch('app.main.MUSIC_DIR',Path(td)):
            for i in range(20):
                (Path(td)/(str(i).zfill(32)+'.wav')).write_bytes(b'old')
            r=client.post('/api/music',json={'text':'su'})
            self.assertEqual(r.status_code,200)
            self.assertEqual(len(list(Path(td).glob('*.wav'))),20)
    def test_busy_generation(self):
        from app.main import MUSIC_LOCK
        with MUSIC_LOCK:
            r=client.post('/api/music',json={'text':'Bir ses'})
        self.assertEqual(r.status_code,429)

if __name__=='__main__': unittest.main()
