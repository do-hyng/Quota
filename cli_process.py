"""Short-lived, hidden Windows CLI processes. No shell, transcript or stderr log."""
from contextlib import contextmanager
import json
import os
from pathlib import Path
import subprocess
import tempfile
import threading
import time

import win32job

LOCAL = Path(os.environ.get('LOCALAPPDATA') or Path.home() / 'AppData/Local')
BASE = LOCAL / 'Quota'
MAX_OUTPUT = 2 * 1024 * 1024


class CheckError(Exception):
    """Only fixed UI codes may cross the worker boundary."""


def executable(name):
    # Do not look in the working directory or invoke cmd/PowerShell shims.
    paths = [Path(p.strip('"')) for p in os.get_exec_path() if Path(p.strip('"')).is_absolute()]
    paths += [Path.home() / '.local/bin', LOCAL / 'agy/bin']
    for folder in paths:
        native = folder / (name + '.exe')
        if native.is_file():
            return [str(native)]
        if name == 'codex' and (folder / 'codex.cmd').is_file():
            vendor = folder / 'node_modules/@openai/codex/node_modules/@openai/codex-win32-x64/vendor'
            for subdir in ('bin', 'codex'):
                binary = vendor / 'x86_64-pc-windows-msvc' / subdir / 'codex.exe'
                if binary.is_file():
                    return [str(binary)]
    raise CheckError('missing')


def document(raw):
    def unique(items):
        result = dict(items)
        if len(result) != len(items):
            raise CheckError('invalid')
        return result

    def invalid_constant(_):
        raise CheckError('invalid')

    try:
        obj = json.loads(raw, object_pairs_hook=unique, parse_constant=invalid_constant)
    except (ValueError, RecursionError):
        raise CheckError('invalid') from None
    if not isinstance(obj, dict):
        raise CheckError('invalid')
    return obj


@contextmanager
def working_directory(root):
    folder = tempfile.TemporaryDirectory(dir=root, prefix='quota-', ignore_cleanup_errors=True)
    try:
        yield folder.name
    finally:
        # Windows can hold a killed child's current directory briefly after wait().
        for delay in (0, .05, .1, .2, .4):
            if delay:
                time.sleep(delay)
            folder.cleanup()
            if not os.path.exists(folder.name):
                break


class Client:
    def __init__(self, name, cancel, seconds=25):
        self.command = executable(name)
        self.cancel = cancel
        self.deadline = time.monotonic() + seconds
        self.env = os.environ.copy()
        self.flags = subprocess.CREATE_NO_WINDOW
        if name == 'agy':
            self.env['AGY_CLI_DISABLE_AUTO_UPDATE'] = 'true'
            self.flags = subprocess.DETACHED_PROCESS
        if name == 'claude':
            self.env['CLAUDE_CODE_SKIP_PROMPT_HISTORY'] = '1'
            self.env['DISABLE_AUTOUPDATER'] = '1'

    @contextmanager
    def process(self, args, timeout, *, rpc=False):
        deadline = min(self.deadline, time.monotonic() + timeout)
        if self.cancel.is_set() or time.monotonic() >= deadline:
            raise CheckError('temporary')
        startup = subprocess.STARTUPINFO(dwFlags=subprocess.STARTF_USESHOWWINDOW,
                                         wShowWindow=subprocess.SW_HIDE)
        # Never fall back to a directory inside the project (even with a custom TMP).
        temp_root = LOCAL / 'Temp'
        temp_root.mkdir(parents=True, exist_ok=True)
        if temp_root.resolve().is_relative_to(Path(__file__).resolve().parent):
            raise CheckError('unsupported')
        with working_directory(temp_root) as cwd:
            with subprocess.Popen([*self.command, *args], cwd=cwd, env=self.env,
                                  startupinfo=startup, creationflags=self.flags,
                                  stdin=subprocess.PIPE if rpc else subprocess.DEVNULL,
                                  stdout=subprocess.PIPE, stderr=subprocess.DEVNULL) as child:
                # A job also closes inherited pipes held by any CLI helpers.
                job = win32job.CreateJobObject(None, '')
                done = threading.Event()

                def watchdog():
                    while not done.wait(.05):
                        if self.cancel.is_set() or time.monotonic() >= deadline:
                            win32job.TerminateJobObject(job, 1)
                            return

                watcher = threading.Thread(target=watchdog, daemon=True)
                try:
                    info = win32job.QueryInformationJobObject(job, win32job.JobObjectExtendedLimitInformation)
                    info['BasicLimitInformation']['LimitFlags'] |= win32job.JOB_OBJECT_LIMIT_KILL_ON_JOB_CLOSE
                    win32job.SetInformationJobObject(job, win32job.JobObjectExtendedLimitInformation, info)
                    win32job.AssignProcessToJobObject(job, child._handle)
                    watcher.start()
                    try:
                        yield child
                    finally:
                        done.set()
                        watcher.join()
                finally:
                    job.Close()
                    if child.poll() is None:
                        child.kill()
                    child.wait()
                    if self.cancel.is_set() or time.monotonic() >= deadline:
                        raise CheckError('temporary')

    def capture(self, args, timeout=5):
        with self.process(args, timeout) as child:
            raw = child.stdout.read(MAX_OUTPUT + 1)
            if len(raw) > MAX_OUTPUT:
                raise CheckError('invalid')
            code = child.wait()
        try:
            return code, raw.decode('utf-8-sig')
        except UnicodeError:
            raise CheckError('invalid') from None
