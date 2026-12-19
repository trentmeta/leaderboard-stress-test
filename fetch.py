"""Fetch only pinned public per-instance artifacts and construct a complete panel."""
import argparse
from concurrent.futures import ThreadPoolExecutor
import json
from pathlib import Path
import re
from urllib.request import Request, urlopen

def strict_object(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f'duplicate JSON field: {key}')
        result[key] = value
    return result

def load_submission(url, tasks):
    with urlopen(Request(url, headers={'User-Agent': 'leaderboard-stress-test/0.1'}), timeout=45) as response:
        records = json.load(response, object_pairs_hook=strict_object)
    if not isinstance(records, dict) or len(records) != tasks:
        raise ValueError(f'unexpected task count: {url}')
    if not all(isinstance(v, dict) and type(v.get('resolved')) is bool for v in records.values()):
        raise ValueError(f'missing or non-boolean score: {url}')
    return records

def main():
    manifest = json.loads(Path(__file__).with_name('sources.json').read_text())
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('panel', choices=tuple(manifest['panels']))
    p.add_argument('output', type=Path)
    args = p.parse_args()
    panel = manifest['panels'][args.panel]
    entries = panel['entries']
    base = f"https://raw.githubusercontent.com/{manifest['repo']}/{manifest['commit']}/evaluation/{args.panel}"
    urls = [f'{base}/{slug}/per_instance_details.json' for slug in entries.values()]
    with ThreadPoolExecutor(max_workers=4) as pool:
        runs = list(pool.map(lambda url: load_submission(url, panel['tasks']), urls))
    tasks = set(runs[0])
    if any(set(run) != tasks for run in runs[1:]):
        raise ValueError('task IDs differ; refusing to compare incomplete panels')
    rows = []
    for id in sorted(tasks):
        match = re.fullmatch(r'(.+__.+)-\d+', id)
        if match is None:
            raise ValueError(f'unknown task ID format: {id}')
        rows.append(dict(id=id, group=match[1], outcomes={m: r[id]['resolved'] for m,r in zip(entries,runs)}))
    args.output.write_text(json.dumps(dict(models=list(entries), instances=rows), sort_keys=True)+'\n')

if __name__ == '__main__':
    main()
