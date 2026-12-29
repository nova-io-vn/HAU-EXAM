"""Wait for the provider's project quota, then resume the same experimental cells."""
import json
from pathlib import Path
import subprocess
import sys
import time
import urllib.error
import urllib.request

from resume_with_new_gemini_key import out
from switch import keys


def paused():
    return (out/'STOP_MAIN').exists()


def wait(seconds):
    end = time.monotonic() + seconds
    while not paused() and time.monotonic() < end:
        time.sleep(min(30, max(0, end - time.monotonic())))


def quota_probe():
    url = 'https://generativelanguage.googleapis.com/v1beta/models/gemini-3.1-flash-lite:generateContent'
    body = {'contents': [{'parts': [{'text': 'Reply with the single word OK.'}]}],
            'generationConfig': {'maxOutputTokens': 32}}
    req = urllib.request.Request(url, data=json.dumps(body).encode(), headers={
        'Content-Type': 'application/json', 'x-goog-api-key': keys()['GEMINI_API_KEY'],
    })
    try:
        with urllib.request.urlopen(req, timeout=20):
            return 0
    except urllib.error.HTTPError as error:
        if error.code != 429:
            print(f'Gemini probe HTTP {error.code}. Stopping.', flush=True)
            return None
        try:
            details = json.load(error).get('error', {}).get('details', [])
            delays = [float(d['retryDelay'].removesuffix('s')) for d in details if 'retryDelay' in d]
        except (TypeError, ValueError, KeyError):
            delays = []
        return max(60, round(max(delays, default=1800)) + 30)


def main():
    delay = int(sys.argv[1])
    for _ in range(4):
        print(f'Waiting {delay} seconds for Gemini project quota', flush=True)
        wait(delay)
        if paused():
            return
        try:
            delay = quota_probe()
        except (OSError, TimeoutError) as error:
            print(f'Gemini quota probe unavailable: {type(error).__name__}', flush=True)
            delay = 300
        if delay is None:
            return
        if delay == 0:
            script = Path(__file__).with_name('resume_with_new_gemini_key.py')
            check = (
                r"Get-CimInstance Win32_Process | Where-Object { $_.Name -match '^python' "
                r"-and $_.CommandLine -match 'resume_with_new_gemini_key[.]py|continue_final_matrix[.]py' } "
                r"| Select-Object -ExpandProperty ProcessId"
            )
            if subprocess.check_output(['powershell.exe', '-NoProfile', '-Command', check], text=True).strip():
                delay = 120
                continue
            print('Gemini probe succeeded. Resuming production jobs.', flush=True)
            code = subprocess.call([sys.executable, '-u', str(script)])
            raise SystemExit(code)
    print('Gemini quota remained unavailable after the scheduled checks.', flush=True)


if __name__ == '__main__':
    main()
