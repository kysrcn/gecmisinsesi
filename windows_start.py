"""Double-click launcher support. Standard library only; no admin permissions needed."""
import hashlib
import os
from pathlib import Path
import socket
import subprocess
import sys
import time
import urllib.request
import webbrowser

ROOT = Path(__file__).resolve().parent


def run(args):
    subprocess.run(args, cwd=ROOT, check=True)


def free_port():
    for port in range(8000, 8011):
        with socket.socket() as sock:
            try:
                sock.bind(('127.0.0.1', port))
                return port
            except OSError:
                continue
    raise RuntimeError('8000–8010 bağlantı noktaları dolu. Açık uygulamaları kapatıp yeniden deneyin.')


def main():
    if sys.version_info < (3, 10):
        raise RuntimeError('Python 3.10 veya üzeri gerekiyor. Python 3.12 kurabilirsiniz.')
    env_dir = ROOT / '.venv'
    executable = env_dir / ('Scripts/python.exe' if os.name == 'nt' else 'bin/python')
    if not executable.is_file():
        print('İlk kurulum: uygulama ortamı hazırlanıyor…', flush=True)
        run([sys.executable, '-m', 'venv', str(env_dir)])
    requirements = ROOT / 'requirements.txt'
    digest = hashlib.sha256(requirements.read_bytes()).hexdigest()
    marker = env_dir / '.gecmisin_sesi_requirements'
    check = subprocess.run([str(executable), '-c', 'import fastapi, uvicorn, httpx'], cwd=ROOT,
                           stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    if check.returncode or not marker.exists() or marker.read_text() != digest:
        print('Gerekli paketler kuruluyor. Bu aşama internet gerektirir…', flush=True)
        run([str(executable), '-m', 'pip', 'install', '-r', str(requirements)])
        marker.write_text(digest)
    port = free_port()
    url = f'http://127.0.0.1:{port}'
    print(f'\nGeçmişin Sesi başlatılıyor: {url}\nBu pencereyi açık tutun. Durdurmak için Ctrl+C kullanın.\n', flush=True)
    server = subprocess.Popen([str(executable), '-m', 'uvicorn', 'app.main:app',
                               '--host', '127.0.0.1', '--port', str(port)], cwd=ROOT)
    try:
        deadline = time.monotonic() + 40
        # Ignore system proxy settings for the local readiness check.
        opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))
        while time.monotonic() < deadline:
            if server.poll() is not None:
                raise RuntimeError('Uygulama başlatılamadı. Yukarıdaki hata mesajını kontrol edin.')
            try:
                with opener.open(url + '/api/status', timeout=1) as response:
                    ready = response.status == 200
                if ready:
                    if not webbrowser.open(url):
                        print('Tarayıcıda bu adresi açın: ' + url, flush=True)
                    server.wait()
                    return server.returncode or 0
            except OSError:
                time.sleep(.3)
        raise RuntimeError('Uygulama zamanında açılamadı. Yukarıdaki mesajları kontrol edin.')
    except KeyboardInterrupt:
        print('\nUygulama kapatılıyor…', flush=True)
        return 0
    finally:
        if server.poll() is None:
            server.terminate()
            try:
                server.wait(timeout=8)
            except subprocess.TimeoutExpired:
                server.kill()
                server.wait()


if __name__ == '__main__':
    try:
        sys.exit(main())
    except KeyboardInterrupt:
        sys.exit(0)
    except (OSError, RuntimeError, subprocess.CalledProcessError) as exc:
        print('\nBaşlatma tamamlanamadı: ' + str(exc), flush=True)
        print('İlk kurulumda internet bağlantınızı ve Python kurulumunuzu kontrol edin.', flush=True)
        sys.exit(1)
