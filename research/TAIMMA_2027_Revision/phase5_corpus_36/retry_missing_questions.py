"""Keep the primary results and retry each incomplete experimental job once."""
from datetime import datetime, timezone
import subprocess
import sys
import time

from continue_final_matrix import (
    Client, active, change, check, collect, out, read, save, submit, verify,
)


PRIMARY_FOLDERS = {
    'GEMINI': ('main_gemini', 'remaining_gemini'),
    'OPENAI': ('main_gpt_baselines', 'main_gpt_matched', 'remaining_openai'),
}
RETRY_DIR = out / 'generation_retries'


def inventory():
    records = []
    for provider, folders in PRIMARY_FOLDERS.items():
        for folder in folders:
            for path in sorted((out / folder).glob('S*.json')):
                row = read(path)
                if row['status'] not in ('COMPLETED', 'FAILED', 'CANCELLED'):
                    continue
                requested = row['request']['count']
                returned = len(row.get('result') or []) if row['status'] == 'COMPLETED' else 0
                if returned >= requested:
                    continue
                retry_path = RETRY_DIR / provider.lower() / path.name
                retry = read(retry_path) if retry_path.exists() else {}
                records.append(dict(
                    source=row['source'], method=row.get('method') or row['request']['contextMode'],
                    provider=provider, model=row['model'], replicate=row['replicate'],
                    originalFile=f'{folder}/{path.name}', originalJobId=row.get('jobId'),
                    originalStatus=row['status'], errorCode=row.get('errorCode'),
                    requested=requested, returned=returned, missing=requested-returned,
                    retryStatus=retry.get('status', 'NOT_SUBMITTED'),
                    retryJobId=retry.get('jobId'), retryErrorCode=retry.get('errorCode'),
                    retryReturned=len(retry.get('result') or []) if retry.get('status') == 'COMPLETED' else 0,
                ))
    save(out / 'missing_questions_ledger.json', dict(
        updatedAt=datetime.now(timezone.utc).isoformat(),
        affectedCells=len(records), missingQuestions=sum(row['missing'] for row in records),
        rows=records,
    ))
    return records


def primary_is_running(pid):
    # Match both PID and script to avoid waiting on a reused Windows PID.
    command = (
        f"Get-CimInstance Win32_Process -Filter 'ProcessId={pid}' | "
        "Where-Object {$_.CommandLine -match 'continue_final_matrix[.]py'} | "
        "Select-Object -ExpandProperty ProcessId"
    )
    result = subprocess.check_output(
        ['powershell.exe', '-NoProfile', '-Command', command], text=True,
    )
    return bool(result.strip())


def retry(records):
    if not records:
        return
    budget = read(out / 'final_budget_projection.json')['combinedOpenAiProjection']
    if 2 * budget['projectedUsd'] > budget['approvedCapUsd']:
        raise RuntimeError('Allowing a second attempt for every cell exceeds the study cap')
    admin, lecturer = Client('SYSADMIN'), Client('C130124')
    initial_provider = admin.api('admin/ai-settings')['provider']
    try:
        for provider in PRIMARY_FOLDERS:
            selected = [record for record in records if record['provider'] == provider]
            if not selected or (out/'STOP_MAIN').exists():
                continue
            if active(admin):
                raise RuntimeError('Production queue has active jobs before retry')
            change(provider)
            if check() != 'WORKING':
                print(provider, 'CONNECTION_CHECK_FAILED', flush=True)
                continue
            folder = RETRY_DIR / provider.lower()
            folder.mkdir(parents=True, exist_ok=True)
            for record in selected:
                if (out/'STOP_MAIN').exists():
                    return
                original = out / record['originalFile']
                path = folder / original.name
                verify(admin, provider)
                if path.exists():
                    row = read(path)
                    if row['status'] in ('PENDING', 'PROCESSING', 'RUNNING'):
                        collect(lecturer, path, row)
                    elif row['status'] == 'QUOTA_WAIT' and submit(lecturer, path, row):
                        collect(lecturer, path, row)
                    elif row['status'] == 'DISPATCHING':
                        print(provider, path.stem, 'SUBMISSION_REQUIRES_RECONCILIATION', flush=True)
                else:
                    original_row = read(original)
                    row = {key: value for key, value in original_row.items()
                           if key in ('source', 'sourceSha256', 'method', 'replicate', 'model',
                                      'provider', 'request', 'contextTokens', 'contextSha256',
                                      'passages', 'modelRevision')}
                    row.update(method=record['method'], attempt=2, originalJobId=record['originalJobId'])
                    if submit(lecturer, path, row):
                        collect(lecturer, path, row)
                inventory()
    finally:
        if not active(admin):
            change(initial_provider)
            check()
        inventory()


if __name__ == '__main__':
    records = inventory()
    print('RECORDED', len(records), sum(row['missing'] for row in records), flush=True)
    if '--inventory' not in sys.argv:
        main_pid = int((out/'final_automation.pid').read_text().strip())
        while primary_is_running(main_pid):
            if (out/'STOP_MAIN').exists():
                sys.exit(0)
            time.sleep(60)
            inventory()
        retry(inventory())
