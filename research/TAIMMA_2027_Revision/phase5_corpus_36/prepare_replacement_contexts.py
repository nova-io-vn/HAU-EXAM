"""Build and audit the five retrieval contexts for the three replacement tasks."""
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from phase5_corpus_36_pilot import out, read, save
from phase5_matched_context_pilot import METHODS, prepare


def main():
    tasks = read(out / 'replacement_tasks_pending.json')
    target = out / 'next_matched_contexts'
    prepare(tasks, target=target)

    rows = []
    for task in tasks:
        source = task['source']
        for method in METHODS:
            path = target / f"S{source['source']:02d}_{method}.json"
            item = read(path)
            if item.get('sourceSha256') != source['sha256']:
                raise RuntimeError(f'Source hash mismatch: {path.name}')
            if not 0 < item.get('contextTokens', 0) <= 256:
                raise RuntimeError(f'Context token budget violation: {path.name}')
            if not item.get('context') or not item.get('passages'):
                raise RuntimeError(f'Empty retrieval context: {path.name}')
            rows.append(dict(
                source=source['source'], method=method,
                sourceSha256=item['sourceSha256'],
                contextSha256=item['contextSha256'],
                contextTokens=item['contextTokens'], passages=item['passages'],
                modelRevision=item['modelRevision'], status=item['status']))

    audit = dict(
        sources=len(tasks), methods=list(METHODS), contexts=len(rows),
        tokenizer='o200k_base', budgetTokens=256,
        vietnameseWordSegmentation='underthesea word_tokenize(format=text)',
        denseEncoder='BAAI/bge-m3; locally cached revision recorded per context',
        chunking='physical page window ±2 around the task reference; 85-word stride, 100-word chunk',
        selectedPassagesPerMethod='up to 2',
        status='PREPARED_AND_HASH_VERIFIED', rows=rows)
    save(out / 'replacement_retrieval_audit.json', audit)
    print('PREPARED', len(rows), 'contexts for', len(tasks), 'replacement sources', flush=True)


if __name__ == '__main__':
    main()
