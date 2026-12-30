import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from fastapi import FastAPI
from fastapi.testclient import TestClient
from app.main import app
from app.deployment import PublicGuard


class DeploymentTests(unittest.TestCase):
    def test_health_is_independent_of_dictionary_service(self):
        response = TestClient(app).get('/health')
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json(), {'status':'ok'})

    def guarded_client(self, **kw):
        sample = FastAPI()
        sample.add_middleware(PublicGuard, **kw)
        @sample.post('/api/music')
        @sample.post('/api/analyze')
        async def endpoint(): return {'ok':True}
        @sample.get('/health')
        async def health(): return {'status':'ok'}
        return TestClient(sample)

    def test_public_rate_limits_and_health_exemption(self):
        client = self.guarded_client(public_mode=True, limit=3, music_limit=1)
        self.assertEqual(client.post('/api/music',json={}).status_code,200)
        denied = client.post('/api/music',json={})
        self.assertEqual(denied.status_code,429)
        self.assertEqual(denied.headers['retry-after'],'60')
        for _ in range(2):
            self.assertEqual(client.post('/api/analyze',json={}).status_code,200)
        self.assertEqual(client.post('/api/analyze',json={}).status_code,429)
        self.assertEqual(client.get('/health').status_code,200)

    def test_local_mode_does_not_use_shared_public_quota(self):
        client = self.guarded_client(public_mode=False, limit=1, music_limit=1)
        for _ in range(3):
            self.assertEqual(client.post('/api/music',json={}).status_code,200)

    def test_body_limit_for_known_and_streamed_length(self):
        client = self.guarded_client(max_body=16)
        self.assertEqual(client.post('/api/analyze',content=b'x'*17).status_code,413)
        self.assertEqual(client.post('/api/analyze',content=iter([b'x'*8,b'y'*9])).status_code,413)
        self.assertEqual(client.post('/api/analyze',json={}).status_code,200)

    def test_music_directory_is_configurable(self):
        with tempfile.TemporaryDirectory() as td:
            env=dict(os.environ, MUSIC_DIR=td)
            script='from app.main import MUSIC_DIR; import sys; assert str(MUSIC_DIR)==sys.argv[1]'
            result=subprocess.run([sys.executable,'-c',script,td],cwd=Path(__file__).resolve().parents[1],env=env,capture_output=True,text=True)
            self.assertEqual(result.returncode,0,result.stderr)


if __name__=='__main__':unittest.main()
