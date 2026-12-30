import hashlib
from pathlib import Path
import tempfile
from types import SimpleNamespace
import unittest
from unittest.mock import MagicMock, patch
import windows_start as launcher

class WindowsLauncherTests(unittest.TestCase):
    def test_bootstrap_then_open_browser_when_ready(self):
        with tempfile.TemporaryDirectory() as td:
            root=Path(td)
            (root/'requirements.txt').write_text('fastapi\n')
            actions=[]
            def run(args):
                actions.append(args)
                if args[1:3]==['-m','venv']:
                    executable=Path(args[3])/('Scripts/python.exe' if launcher.os.name=='nt' else 'bin/python')
                    executable.parent.mkdir(parents=True)
                    executable.touch()
            server=MagicMock()
            server.poll.side_effect=[None,0]
            server.returncode=0
            opener=MagicMock()
            opener.open.return_value.__enter__.return_value.status=200
            with patch.object(launcher,'ROOT',root), patch.object(launcher,'run',side_effect=run), patch.object(launcher.subprocess,'run',return_value=SimpleNamespace(returncode=1)), patch.object(launcher.subprocess,'Popen',return_value=server), patch.object(launcher,'free_port',return_value=8004), patch.object(launcher.urllib.request,'build_opener',return_value=opener), patch.object(launcher.webbrowser,'open',return_value=True) as browser:
                self.assertEqual(launcher.main(),0)
                browser.assert_called_once_with('http://127.0.0.1:8004')
            self.assertEqual(len(actions),2)
            self.assertIn('venv',actions[0])
            self.assertIn('pip',actions[1])
            self.assertTrue((root/'.venv/.gecmisin_sesi_requirements').exists())
    def test_installed_dependencies_do_not_trigger_pip(self):
        with tempfile.TemporaryDirectory() as td:
            root=Path(td)
            requirements=b'fastapi\n'
            (root/'requirements.txt').write_bytes(requirements)
            executable=root/'.venv'/('Scripts/python.exe' if launcher.os.name=='nt' else 'bin/python')
            executable.parent.mkdir(parents=True)
            executable.touch()
            (root/'.venv/.gecmisin_sesi_requirements').write_text(hashlib.sha256(requirements).hexdigest())
            with patch.object(launcher,'ROOT',root), patch.object(launcher,'run') as install, patch.object(launcher.subprocess,'run',return_value=SimpleNamespace(returncode=0)), patch.object(launcher,'free_port',side_effect=RuntimeError('busy')):
                with self.assertRaises(RuntimeError):launcher.main()
                install.assert_not_called()

if __name__=='__main__':unittest.main()
