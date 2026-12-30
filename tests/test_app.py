import unittest
from fastapi.testclient import TestClient
from app.main import app
from app.analysis import syllables, scan, compare

client = TestClient(app)
class AnalysisTests(unittest.TestCase):
    def test_syllables_and_final(self):
        self.assertEqual(syllables('gözlerim'), ['göz','le','rim'])
        self.assertEqual(syllables('âlem'), ['â','lem'])
        self.assertEqual(scan('su')['raw_pattern'], '.')
        self.assertEqual(scan('su')['pattern'], '-')
        self.assertEqual(compare('.--', '.--'), 0)
        self.assertEqual(compare('.--', '.---'), 1)
    def test_su_kasidesi(self):
        sample = client.get('/api/samples').json()[0]
        r = client.post('/api/analyze',json={'text':sample['text']})
        self.assertEqual(r.status_code,200)
        d = r.json()
        self.assertEqual([l['count'] for l in d['lines']], [14,15])
        self.assertEqual(d['rhyme_groups'][0]['word_redif_candidate'],'su')
        self.assertEqual(d['rhyme_groups'][0]['rhyme_candidate'],'')
        # Historical sound/rhyme analysis cannot be recovered from this spelling alone.
        self.assertEqual(len(d['meters']),3)
    def test_suffix_redif(self):
        d=client.post('/api/analyze',json={'text':'Yollarda kaldı gözlerim\nDefterde kaldı sözlerim'}).json()
        g=d['rhyme_groups'][0]
        self.assertEqual(g['suffix_redif_candidate'],'lerim')
        self.assertEqual(g['rhyme_candidate'],'öz')
    def test_gazel_subgroups_and_selection(self):
        poem='Bir damla su\nBir başka su\nYalnız gece\nDöner yine su'
        d=client.post('/api/analyze',json={'text':poem}).json()
        self.assertTrue(any(g['lines']==[2,4] for g in d['rhyme_groups']))
        d=client.post('/api/analyze',json={'text':poem,'rhyme_lines':[1,2,4]}).json()
        self.assertEqual(d['rhyme_groups'][0]['lines'],[1,2,4])
    def test_validation(self):
        for text in ['', '   ', '123 !!!', '\n'.join(['su']*41), 'a'*12001]:
            self.assertEqual(client.post('/api/analyze',json={'text':text}).status_code,422)
        for selection in [[1],[1,1],[0,2],[1,3]]:
            self.assertEqual(client.post('/api/analyze',json={'text':'su\nsu','rhyme_lines':selection}).status_code,422)
    def test_dictionary_context_and_unknown(self):
        d=client.post('/api/dictionary',json={'word':'odlara','context':'gönlümdeki odlara'}).json()
        self.assertEqual(d['lemma'],'od')
        self.assertIn('gönlümdeki',d['entries'][0]['matched_cues'])
        d=client.post('/api/dictionary',json={'word':'bilinmeyen','source':'local'}).json()
        self.assertEqual(d['entries'],[])
    def test_static_and_ai(self):
        self.assertEqual(client.get('/').status_code,200)
        self.assertIn('text/css',client.get('/static/style.css').headers['content-type'])
        audio=client.get('/static/eslik.wav')
        self.assertEqual(audio.content[:4],b'RIFF')
        self.assertFalse(client.get('/api/status').json()['ai']['enabled'])
    def test_all_samples(self):
        for sample in client.get('/api/samples').json():
            self.assertEqual(client.post('/api/analyze',json={'text':sample['text']}).status_code,200)

if __name__ == '__main__': unittest.main()
