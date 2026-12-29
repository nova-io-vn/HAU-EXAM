"""Resume unsubmitted cells and record recovery attempts without overwriting the study."""
from datetime import datetime, timezone

from continue_final_matrix import (
    Client, MODELS, active, change, check, collect, credentials, out, read,
    run_provider, save, submit, verify,
)
from retry_missing_questions import PRIMARY_FOLDERS

RECOVERY = out / 'generation_recovery'
FINAL_RETRY = out / 'generation_final_retry'
STATUS = out / 'gemini_key_resume_status.json'


def achieved(row):
    return len(row.get('result') or []) if row.get('status') == 'COMPLETED' else 0


def ledger(provider):
    rows = {}
    for name in PRIMARY_FOLDERS[provider]:
        for path in sorted((out / name).glob('S*.json')):
            row = read(path)
            method = row.get('method') or row['request']['contextMode']
            key = (row['source'], method, row['replicate'])
            if key in rows:
                raise RuntimeError('Duplicate cell in the primary ledger')
            previous = [row]
            for folder in (out/'generation_retries', RECOVERY, FINAL_RETRY):
                attempt = folder / provider.lower() / path.name
                if attempt.exists():
                    previous.append(read(attempt))
            rows[key] = (path, previous)
    return rows


def needs_recovery(provider):
    for path, attempts in ledger(provider).values():
        original = attempts[0]
        if original['status'] not in ('COMPLETED', 'FAILED', 'CANCELLED'):
            continue
        if any(achieved(attempt) >= original['request']['count'] for attempt in attempts):
            continue
        yield path, attempts


def snapshot(stage, **context):
    models = {}
    for provider in MODELS:
        methods = {}
        for (_, method, _), (_, attempts) in ledger(provider).items():
            count = methods.setdefault(method, dict(submitted=0, complete=0, returned=0))
            requested = attempts[0]['request']['count']
            usable = min(requested, max(map(achieved, attempts)))
            count['submitted'] += int(bool(attempts[0].get('jobId')))
            count['complete'] += int(usable == requested)
            count['returned'] += usable
        models[provider] = methods
    result = dict(stage=stage, updatedAt=datetime.now(timezone.utc).isoformat(),
                  conditions=models, **context)
    save(STATUS, result)
    print(stage, context, flush=True)


def recover(admin, lecturer, provider, original_path, attempts, *, destination=RECOVERY):
    verify(admin, provider)
    folder = destination / provider.lower()
    folder.mkdir(parents=True, exist_ok=True)
    target = folder / original_path.name
    if target.exists():
        row = read(target)
        if row['status'] in ('PENDING', 'PROCESSING', 'RUNNING'):
            collect(lecturer, target, row)
        elif row['status'] == 'QUOTA_WAIT' and submit(lecturer, target, row):
            collect(lecturer, target, row)
        elif row['status'] == 'DISPATCHING':
            raise RuntimeError('An earlier submission requires reconciliation')
        return row
    original = attempts[0]
    row = {key: value for key, value in original.items() if key in {
        'source', 'sourceSha256', 'method', 'replicate', 'model', 'provider',
        'request', 'contextTokens', 'contextSha256', 'passages', 'modelRevision',
    }}
    row.update(originalJobId=original['jobId'], attempt=len(attempts)+1)
    if submit(lecturer, target, row):
        collect(lecturer, target, row)
    snapshot('RECOVERY_ATTEMPT_RECORDED', provider=provider, cell=target.stem,
             result=row.get('status'), errorCode=row.get('errorCode'))
    return row


def main():
    budget = read(out/'final_budget_projection.json')['combinedOpenAiProjection']
    if (2 * budget['projectedUsd'] + 0.1) > budget['approvedCapUsd']:
        raise RuntimeError('OpenAI recovery allowance exceeds the authorized cap')
    admin, lecturer = Client('SYSADMIN'), Client('C130124')
    if (out/'STOP_MAIN').exists() or active(admin):
        raise RuntimeError('Production AI queue must be idle before resuming')
    gpt = list(needs_recovery('OPENAI'))
    if gpt:
        change('OPENAI')
        for path, rows in gpt:
            recover(admin, lecturer, 'OPENAI', path, rows)
    credentials()
    if (out/'STOP_MAIN').exists() or active(admin):
        raise RuntimeError('Production AI queue must be idle before switching provider')
    try:
        change('GEMINI', replace_key=True)
        if check() != 'WORKING':
            raise RuntimeError('Production Gemini connection check failed')
        snapshot('GEMINI_CONNECTION_VERIFIED')
        if not run_provider(admin, lecturer, 'GEMINI'):
            snapshot('PAUSED')
            return
        consecutive_failures = 0
        for path, rows in list(needs_recovery('GEMINI')):
            if (out/'STOP_MAIN').exists():
                snapshot('PAUSED')
                return
            row = recover(admin, lecturer, 'GEMINI', path, rows)
            if row.get('errorCode') in ('PROVIDER_FAILURE', 'PROVIDER_RATE_LIMIT', 'AI_RATE_LIMIT'):
                consecutive_failures += 1
                if consecutive_failures >= 2:
                    raise RuntimeError('Gemini provider failed twice in a row during recovery')
            else:
                consecutive_failures = 0
    finally:
        if not active(admin):
            change('OPENAI')
            check()
    missing = {provider: sum(3 - min(3, max(map(achieved, attempts)))
                                 for _, attempts in ledger(provider).values())
               + 3 * (864 - len(ledger(provider))) for provider in MODELS}
    snapshot('COMPLETE' if not any(missing.values()) else 'REMAINING_GAPS',
             missingQuestions=missing)


if __name__ == '__main__':
    try:
        main()
    except Exception as error:
        # Avoid printing provider request URLs or credential material.
        snapshot('STOPPED', errorType=type(error).__name__,
                 errorCode=getattr(error, 'code', None),
                 reason=str(error) if type(error) is RuntimeError else None)
        raise SystemExit(1)
