#!/usr/bin/env python3
"""Extract numeric activity records only; never export prompts or identifiers in clear text."""
import argparse
import datetime as dt
import hashlib
import json
from pathlib import Path
import subprocess
from collections import defaultdict


def records():
    home = Path.home()
    root = home / '.gemini/antigravity-cli/brain'
    for folder in {p.parent for p in root.rglob('transcript.jsonl')} | {p.parent for p in root.rglob('transcript_full.jsonl')}:
        full = folder / 'transcript_full.jsonl'
        file = full if full.exists() else folder / 'transcript.jsonl'
        for row in read_lines(file):
            if row.get('type') != 'PLANNER_RESPONSE' or 'input_tokens' not in row:
                continue
            yield make_record('Antigravity', f"{folder.parent.parent.name}:{row.get('step_index')}:{row.get('created_at')}", row.get('created_at'), row.get('model'), row.get('input_tokens'), row.get('output_tokens'), row.get('cache_read_tokens'), 0)
    for file in (home / '.commandcode/projects').rglob('*.jsonl'):
        for row in read_lines(file):
            usage = row.get('usage')
            if row.get('type') != 'message' or not isinstance(usage, dict) or not row.get('id'):
                continue
            yield make_record('Command Code', str(row['id']), row.get('timestamp'), row.get('model'), usage.get('inputTokens'), usage.get('outputTokens'), usage.get('cacheReadTokens'), usage.get('cacheWriteTokens'))


def read_lines(file):
    with file.open(encoding='utf-8', errors='replace') as stream:
        for line in stream:
            try:
                row = json.loads(line)
            except ValueError:
                continue
            if isinstance(row, dict):
                yield row


def make_record(tool, identity, timestamp, model, input_tokens, output, cache_read, cache_write):
    try:
        day = dt.datetime.fromisoformat(timestamp.replace('Z', '+00:00')).astimezone(dt.timezone.utc).date().isoformat()
    except (AttributeError, ValueError):
        return None
    if not isinstance(model, str):
        model = 'Unknown'
    if not all(c.isalnum() or c in '-:/._ ' for c in model) or len(model) > 100:
        model = 'Other'
    def count(value):
        return value if isinstance(value, int) and not isinstance(value, bool) and value >= 0 else 0
    return {'key': hashlib.sha256(f'{tool}:{identity}'.encode()).hexdigest(), 'tool':tool,'day':day,'model':model,'input':count(input_tokens),'output':count(output),'cache_read':count(cache_read),'cache_write':count(cache_write)}


def aggregate(items):
    groups = defaultdict(lambda: dict(calls=0,input=0,output=0,cache_read=0,cache_write=0))
    seen = set()
    for row in items:
        if row is None or row['key'] in seen:
            continue
        seen.add(row['key'])
        group = groups[(row['day'],row['tool'],row['model'])]
        group['calls'] += 1
        for field in ('input','output','cache_read','cache_write'):
            group[field] += row[field]
    return [dict(day=day,tool=tool,model=model,**values) for (day,tool,model),values in sorted(groups.items())]


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--records', action='store_true', help='Internal deduplication records, never publish')
    parser.add_argument('--remote', help='Herdr machine alias')
    args = parser.parse_args()
    items = list(records())
    if args.records:
        print(json.dumps([row for row in items if row]))
        return
    if args.remote:
        result = subprocess.run(['hc','exec','--on',args.remote,'-i','python3','-','--records'],input=Path(__file__).read_text(),capture_output=True,text=True,check=True)
        items.extend(json.loads(result.stdout))
    data = {'generated_at':dt.datetime.now(dt.timezone.utc).isoformat(),'sources':['desktop'] + ([args.remote] if args.remote else []),'daily':aggregate(items)}
    print(json.dumps(data,indent=2))

if __name__ == '__main__':
    main()
