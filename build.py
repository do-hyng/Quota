"""Build a Windows x64 portable ZIP in a clean directory using the current venv."""
from hashlib import sha256
from importlib.metadata import distribution
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import zipfile

ROOT = Path(__file__).resolve().parent
DIST = ROOT / 'dist'
NAME = 'Quota-Windows-x64.zip'


def build():
    if sys.platform != 'win32' or sys.maxsize <= 2**32:
        raise SystemExit('Build with 64-bit Python on Windows.')
    DIST.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory(dir=DIST) as work:
        stage = Path(work)
        subprocess.run([
            sys.executable, '-m', 'PyInstaller', '--windowed', '--onedir', '--noupx',
            # CredRead imports this module dynamically to decode the LastWritten field.
            '--hidden-import', 'win32timezone',
            '--name', 'Quota', '--icon', str(ROOT / 'assets/Quota.ico'),
            '--add-data', str(ROOT / 'assets/Quota.ico') + ';assets',
            '--distpath', str(stage), '--workpath', str(stage / 'work'),
            '--specpath', str(stage / 'spec'), '--log-level', 'WARN',
            str(ROOT / 'widget.pyw'),
        ], check=True, cwd=ROOT)
        folder = stage / 'Quota'
        shutil.copy2(ROOT / 'USER_GUIDE.txt', folder)
        notices = folder / 'licenses'
        shutil.copytree(ROOT / 'licenses', notices)
        shutil.copy2(Path(sys.base_prefix) / 'LICENSE.txt', notices / 'Python.txt')
        for package, suffix in [('pywin32', 'licenses/win32/license.txt'),
                                ('pyinstaller', 'licenses/copying.txt')]:
            dist = distribution(package)
            license_file = next(p for p in dist.files if str(p).lower().endswith(suffix))
            shutil.copy2(dist.locate_file(license_file), notices / (package + '.txt'))
        archive = stage / NAME
        with zipfile.ZipFile(archive, 'w', compression=zipfile.ZIP_DEFLATED, compresslevel=6) as bundle:
            for path in sorted(folder.rglob('*')):
                if path.is_file():
                    bundle.write(path, path.relative_to(stage))
        archive.replace(DIST / NAME)
    digest = sha256((DIST / NAME).read_bytes()).hexdigest()
    (DIST / 'SHA256SUMS.txt').write_text(f'{digest}  {NAME}\n', encoding='ascii')
    print(digest, NAME)


if __name__ == '__main__':
    build()
