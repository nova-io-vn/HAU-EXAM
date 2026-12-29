"""Resume the research matrix through the existing production API."""
from datetime import datetime, timezone
from pathlib import Path
import sys
import time

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from phase5_corpus_36_pilot import out, read, save
from phase5_finish_production import active
from phase5_gemini_first import credentials
from phase5_run_remaining import Client, MODELS, TERMINAL, prepare_run
from switch import change, check

STATUS = out / 'final_automation_status.json'


def progress(**details):
    save(STATUS, dict(updatedAt=datetime.now(timezone.utc).isoformat(), **details))
    print(details, flush=True)


def verify(admin, provider):
    settings = admin.api('admin/ai-settings')
    if (settings['provider'], settings['model'], settings['status']) != (
        provider, MODELS[provider], 'WORKING'
    ):
        raise RuntimeError('Production AI settings do not match the experiment')


def collect(lecturer, path, row):
    for _ in range(40):
        response = lecturer.api('ai/jobs/' + row['jobId'])
        state = response['summary']['status']
        if state in TERMINAL:
            row.update(status=state, result=response.get('result'),
                       generationTrace=response.get('generationTrace'),
                       errorCode=response.get('errorCode'), actualModel=response.get('model'))
            save(path, row)
            print(path.stem, state, len(row.get('result') or []), row.get('errorCode'), flush=True)
            if state == 'COMPLETED' and response.get('model') != row['model']:
                raise RuntimeError('Model mismatch in a completed job')
            return
        time.sleep(12)
    raise RuntimeError('Job remains pending and can be reconciled using its saved ID')


def submit(lecturer, path, row):
    for _ in range(61):
        if (out/'STOP_MAIN').exists():
            return False
        row.update(status='DISPATCHING', submittedAt=datetime.now(timezone.utc).isoformat())
        save(path, row)
        try:
            accepted = lecturer.api('ai/generate/questions', row['request'])
        except RuntimeError as error:
            code = error.args[0][0]
            row.update(status='QUOTA_WAIT' if code == 429 else 'REJECTED', httpStatus=code)
            save(path, row)
            if code != 429:
                raise RuntimeError(f'Generation submission returned HTTP {code}') from None
            progress(stage='WAITING_FOR_QUOTA', provider=row['provider'], cell=path.stem)
            time.sleep(60)
            continue
        row.update(status='PENDING', jobId=accepted['jobId'])
        save(path, row)
        return True
    raise RuntimeError('Existing quota did not reopen within one hour')


def run_provider(admin, lecturer, provider):
    folder = out / ('remaining_' + provider.lower())
    # Collect acknowledged jobs before planning. An interrupted submission without a
    # job ID needs manual reconciliation because it may have reached the server.
    quota_waits = []
    for path in sorted(folder.glob('S*.json')):
        row = read(path)
        if row['status'] in ('PENDING', 'PROCESSING', 'RUNNING'):
            collect(lecturer, path, row)
        elif row['status'] == 'QUOTA_WAIT':
            quota_waits.append((path, row))
        elif row['status'] in ('DISPATCHING', 'REJECTED'):
            raise RuntimeError(f'Unresolved submission {path.stem}')
    blocks = prepare_run(provider, final_design=True)
    if quota_waits:
        blocks.insert(0, quota_waits)
    progress(stage='RUNNING', provider=provider, remaining=sum(map(len, blocks)))
    consecutive_provider_failures = 0
    for block in blocks:
        for path, row in block:
            verify(admin, provider)
            if not submit(lecturer, path, row):
                return False
            collect(lecturer, path, row)
            if row['status'] == 'COMPLETED' or row.get('errorCode') == 'INVALID_AI_OUTPUT':
                consecutive_provider_failures = 0
            elif row.get('errorCode') in ('PROVIDER_FAILURE', 'PROVIDER_RATE_LIMIT', 'AI_RATE_LIMIT'):
                consecutive_provider_failures += 1
                if consecutive_provider_failures >= 2:
                    raise RuntimeError('Repeated provider failures recorded in the ledger')
                time.sleep(60)
            else:
                raise RuntimeError(f"Unexpected terminal outcome for {path.stem}: {row['errorCode']}")
    return True


def main():
    budget = read(out/'final_budget_projection.json')['combinedOpenAiProjection']
    if budget['projectedUsd'] > budget['approvedCapUsd']:
        raise RuntimeError('Projected study cost exceeds the authorized cap')
    plans = {provider: sum(map(len, prepare_run(provider, final_design=True))) for provider in MODELS}
    if '--plan' in sys.argv:
        print(plans)
        return
    credentials()
    admin, lecturer = Client('SYSADMIN'), Client('C130124')
    results = {}
    for provider in ('GEMINI', 'OPENAI'):
        if (out/'STOP_MAIN').exists():
            progress(stage='PAUSED', providers=results)
            return
        if active(admin):
            raise RuntimeError('Production AI queue has active jobs before provider selection')
        try:
            change(provider)
            if check() != 'WORKING':
                raise RuntimeError(f'{provider} connection check failed')
            if not run_provider(admin, lecturer, provider):
                progress(stage='PAUSED', provider=provider, providers=results)
                return
            results[provider] = 'ALL_PLANNED_CELLS_ATTEMPTED'
        except RuntimeError as error:
            results[provider] = str(error)
            progress(stage='PROVIDER_STOPPED', provider=provider, providers=results)
            if provider != 'GEMINI':
                return
    progress(stage='FINISHED', providers=results)


if __name__ == '__main__':
    try:
        main()
    except Exception as error:
        progress(stage='STOPPED', errorType=type(error).__name__, detail=str(error))
        raise
