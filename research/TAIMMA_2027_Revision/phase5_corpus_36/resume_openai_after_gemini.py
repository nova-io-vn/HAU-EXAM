"""Resume the pre-registered GPT block after Gemini returned a provider failure."""
from datetime import datetime, timezone
import sys

sys.path.insert(0, str(__import__('pathlib').Path(__file__).resolve().parents[1]))

from phase5_corpus_36_pilot import out, read, save
from phase5_run_remaining import execute
from phase5_reconcile_main import inspect
from phase5_finish_production import active
from phase5_research_client import Client


def progress(stage, **details):
    save(out / 'automation_status.json', dict(
        stage=stage,
        providerOrder=['GEMINI', 'OPENAI'],
        updatedAt=datetime.now(timezone.utc).isoformat(),
        **details,
    ))
    print(stage, details, flush=True)


def count_openai_cells():
    folders = ('main_gpt_baselines', 'main_gpt_matched', 'remaining_openai')
    return sum(len(list((out / folder).glob('S*.json'))) for folder in folders)


def run():
    admin = Client('SYSADMIN')
    cfg = admin.api('admin/ai-settings')
    if (cfg.get('provider'), cfg.get('model'), cfg.get('status')) != (
            'OPENAI', 'gpt-4.1-mini', 'WORKING'):
        raise RuntimeError('Production is not on the verified GPT configuration')
    if active(admin):
        raise RuntimeError('Production still has active AI jobs; refusing provider overlap')

    expected = read(out / 'gpt_budget_projection.json')['openAiJobs']
    existing = count_openai_cells()
    if existing > expected:
        raise RuntimeError(f'Found {existing} GPT cells, above planned {expected}')
    missing = expected - existing
    progress('OPENAI_RUNNING_AFTER_GEMINI_PROVIDER_FAILURE',
             cellsAlreadyRecorded=existing, targetCells=expected,
             remainingCells=missing, geminiProviderFailureRetained=True)
    if missing:
        execute('OPENAI', missing)
    aggregate = inspect()
    rows = [read(p) for folder in ('main_gpt_baselines', 'main_gpt_matched', 'remaining_openai')
            for p in (out / folder).glob('S*.json')]
    status_counts = {}
    for row in rows:
        status_counts[row['status']] = status_counts.get(row['status'], 0) + 1
    returned = sum(len(row.get('result') or []) for row in rows)
    progress('OPENAI_BLOCK_FINISHED', cells=len(rows), expectedCells=expected,
             statuses=status_counts, returnedQuestions=returned,
             reconciled=bool(aggregate))


if __name__ == '__main__':
    try:
        run()
    except Exception as error:
        progress('STOPPED', reason=f'{type(error).__name__}: {error}')
        raise
