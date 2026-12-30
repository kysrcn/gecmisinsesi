"""Small single-process resource guards for a public demonstration deployment."""
from collections import deque
import threading
import time
from starlette.responses import JSONResponse


class PublicGuard:
    def __init__(self, app, public_mode=False, limit=60, music_limit=6, max_body=65536):
        self.app = app
        self.public_mode = public_mode
        self.limit = limit
        self.music_limit = music_limit
        self.max_body = max_body
        self.requests = deque()
        self.music_requests = deque()
        self.lock = threading.Lock()

    async def __call__(self, scope, receive, send):
        if scope['type'] != 'http' or scope['method'] != 'POST':
            return await self.app(scope, receive, send)
        if self.public_mode:
            now = time.monotonic()
            with self.lock:
                for queue in (self.requests, self.music_requests):
                    while queue and queue[0] <= now - 60:
                        queue.popleft()
                is_music = scope['path'] == '/api/music'
                limited = len(self.requests) >= self.limit or (is_music and len(self.music_requests) >= self.music_limit)
                if not limited:
                    self.requests.append(now)
                    if is_music:
                        self.music_requests.append(now)
            if limited:
                response = JSONResponse({'detail': 'Uygulama şu anda yoğun. Bir dakika sonra tekrar deneyin.'}, status_code=429, headers={'Retry-After': '60'})
                return await response(scope, receive, send)
        headers = dict(scope.get('headers', []))
        try:
            if int(headers.get(b'content-length', b'0')) > self.max_body:
                return await self.too_large(scope, receive, send)
        except ValueError:
            return await JSONResponse({'detail': 'Geçersiz istek boyutu.'}, status_code=400)(scope, receive, send)
        body = bytearray()
        while True:
            message = await receive()
            if message['type'] == 'http.disconnect':
                return
            body.extend(message.get('body', b''))
            if len(body) > self.max_body:
                return await self.too_large(scope, receive, send)
            if not message.get('more_body', False):
                break
        delivered = False
        async def replay():
            nonlocal delivered
            if not delivered:
                delivered = True
                return {'type': 'http.request', 'body': bytes(body), 'more_body': False}
            return await receive()
        return await self.app(scope, replay, send)

    async def too_large(self, scope, receive, send):
        response = JSONResponse({'detail': 'İstek çok büyük. Daha kısa bir şiirle deneyin.'}, status_code=413)
        return await response(scope, receive, send)
