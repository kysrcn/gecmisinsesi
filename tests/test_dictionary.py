import unittest
from unittest.mock import patch
import httpx
from fastapi.testclient import TestClient
from app.main import app
from app.dictionary import LOCAL, lookup, TDKClient

client = TestClient(app)
REAL_HTTP_CLIENT = httpx.Client
# Artificial fixture, not a copy of a TDK article.
FIXTURE = [{'madde':'deneme','anlamlarListe':[{'anlam':'Test için örnek açıklama.','ozelliklerListe':[{'tam_adi':'isim'}]}]}]

class DictionaryTests(unittest.TestCase):
    def test_glossary_integrity(self):
        self.assertGreaterEqual(len(LOCAL),190)
        for lemma,entries in LOCAL.items():
            self.assertTrue(entries)
            for e in entries:
                self.assertTrue(e['meaning'])
                self.assertTrue(e['context'])
                self.assertIsInstance(e['cues'],list)
        self.assertIn('Uyanık',lookup('bîdâr',source='local')['entries'][0]['meaning'])
    def test_known_and_uncertain_forms(self):
        for word,lemma,kind in [('odlara','od','known_form'),('güllerinde','gül','stem_candidate'),('gül-i','gül','stem_candidate'),('zülfü','zülf','known_form'),('bâdenin','bâde','stem_candidate'),('âşığın','âşık','known_form'),('hūn','hûn','exact'),('şem‘','şem','exact'),('şu‘le',"şu'le",'exact'),('gökyüzü','gökyüzü',None)]:
            d=lookup(word,source='local')
            self.assertEqual(d['lemma'],lemma)
            if kind:self.assertEqual(d['entries'][0]['match_type'],kind)
            else:self.assertEqual(d['entries'],[])
    def test_exact_precedes_suffix(self):
        d=lookup('dil',source='local')
        self.assertEqual(d['entries'][0]['match_type'],'exact')
        self.assertEqual(d['lemma'],'dil')
    def test_modes_and_preservation_on_outage(self):
        with patch('app.dictionary.TDK.search') as remote:
            self.assertTrue(lookup('gül')['entries'])
            self.assertEqual(lookup('bilinmeyen',source='local')['entries'],[])
            remote.assert_not_called()
            remote.return_value=({'state':'unavailable','entries':[]},False)
            d=lookup('güllerinde')
            self.assertEqual(d['tdk']['state'],'unavailable')
            self.assertEqual(d['entries'][0]['lemma'],'gül')
            lookup('gül',source='tdk')
            remote.assert_called_with('gül')
    def test_tdk_request_privacy_parse_and_cache(self):
        requests=[]
        def handler(r):
            requests.append(r)
            return httpx.Response(200,json=FIXTURE)
        transport=httpx.MockTransport(handler)
        service=TDKClient()
        with patch('app.dictionary.httpx.Client',side_effect=lambda **kw:REAL_HTTP_CLIENT(transport=transport,**kw)):
            data,cached=service.search('deneme')
            self.assertEqual(data['state'],'found')
            self.assertFalse(cached)
            self.assertEqual(data['entries'][0]['labels'],['isim'])
            self.assertTrue(data['entries'][0]['source_url'].startswith('https://sozluk.gov.tr/'))
            _,cached=service.search('deneme')
            self.assertTrue(cached)
        self.assertEqual(len(requests),1)
        self.assertEqual(str(requests[0].url),'https://sozluk.gov.tr/gts?ara=deneme')
        self.assertEqual(requests[0].content,b'')
    def test_tdk_failure_modes(self):
        cases=[(200,{'error':'Sonuç bulunamadı'},'not_found'),(429,{},'rate_limited'),(503,{},'unavailable'),(200,{},'unavailable'),(200,[{'unexpected':1}],'unavailable'),(200,{'error':'Bakım sürüyor'},'unavailable')]
        for code,payload,state in cases:
            with self.subTest(state=state,payload=payload):
                transport=httpx.MockTransport(lambda r:httpx.Response(code,json=payload))
                with patch('app.dictionary.httpx.Client',side_effect=lambda **kw:REAL_HTTP_CLIENT(transport=transport,**kw)):
                    self.assertEqual(TDKClient().search('deneme')[0]['state'],state)
        with patch('app.dictionary.httpx.Client',side_effect=httpx.ConnectTimeout('offline')):
            self.assertEqual(TDKClient().search('deneme')[0]['state'],'unavailable')
    def test_input_validation(self):
        for word in ['  ','https://example.com','<script>','123']:
            self.assertEqual(client.post('/api/dictionary',json={'word':word,'source':'local'}).status_code,422)
        self.assertEqual(client.post('/api/dictionary',json={'word':'gül','source':'bad'}).status_code,422)
    def test_endpoint_tdk_and_sources(self):
        remote_entry=dict(lemma='deneme',meaning='Örnek.',context='TDK',cues=[],matched_cues=[],source='TDK · Güncel Türkçe Sözlük',source_url='https://sozluk.gov.tr/',match_type='tdk_exact_query',labels=[])
        with patch('app.dictionary.TDK.search',return_value=({'state':'found','entries':[remote_entry]},False)) as remote:
            d=client.post('/api/dictionary',json={'word':'deneme','context':'şiirin özel metni','source':'auto'}).json()
        self.assertEqual(d['entries'][0]['source'],remote_entry['source'])
        remote.assert_called_once_with('deneme')
        self.assertNotIn('şiirin özel metni',str(remote.call_args))
    def test_rate_guard(self):
        service=TDKClient()
        import time
        service.last_request=time.monotonic()
        self.assertEqual(service.search('deneme')[0]['state'],'busy')

if __name__=='__main__':unittest.main()
