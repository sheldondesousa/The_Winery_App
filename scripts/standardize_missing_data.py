"""Mark unavailable factual values as Unknown in production assets; retain structural arrays."""
from pathlib import Path
import collections
import csv
import json
import sqlite3

BASE = Path(__file__).resolve().parents[1] / 'app/src/main/assets'
changes = collections.Counter()
def clean(value, field):
    if value is None or isinstance(value, str) and (not value.strip() or value.strip() == '-'):
        changes[field] += 1
        return 'Unknown'
    if isinstance(value, dict):
        return {key: clean(item, key) for key, item in value.items()}
    if isinstance(value, list):
        # Empty child/record arrays describe the shape of a tree / absence of rows, not empty cells.
        if not value and field in ('flavor_notes', 'sources'):
            changes[field] += 1
            return ['Unknown']
        return [clean(item, field) for item in value]
    return value
for name in ['grape_profile_kaggle_extracted.json', 'knowledge/grape_profile_internal.jsonl', 'knowledge/french_wine_production.json']:
    path = BASE / name
    lines = path.suffix == '.jsonl'
    data = [json.loads(line) for line in path.read_text().splitlines() if line.strip()] if lines else json.loads(path.read_text())
    data = clean(data, '')
    if name.endswith('french_wine_production.json'):
        for grape in data['grapes']:
            grape['records_status'] = 'Available' if grape['records'] else 'Unknown'
    path.write_text(('\n'.join(json.dumps(row, ensure_ascii=False) for row in data) + '\n') if lines else json.dumps(data, ensure_ascii=False, indent=2) + '\n')
path = BASE / 'knowledge/wineries_directory.csv'
with path.open(newline='') as stream:
    reader = csv.DictReader(stream)
    headers = reader.fieldnames
    data = [clean(row, '') for row in reader]
with path.open('w', newline='') as stream:
    writer = csv.DictWriter(stream, fieldnames=headers, lineterminator="\n")
    writer.writeheader()
    writer.writerows(data)
with sqlite3.connect(BASE / 'wine_reviews.db') as db:
    for table, in db.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='wine_reviews'"):
        for column in db.execute(f'PRAGMA table_info({table})').fetchall():
            name = column[1]
            # Numeric columns are facts, not string placeholders; this asset has no missing numeric cells.
            if 'TEXT' not in column[2].upper():
                assert db.execute(f'SELECT COUNT(*) FROM {table} WHERE "{name}" IS NULL').fetchone()[0] == 0
                continue
            count = db.execute(f'''UPDATE {table} SET "{name}"='Unknown' WHERE "{name}" IS NULL OR TRIM("{name}") IN ('', '-')''').rowcount
            changes['wine_reviews.' + name] += count
print(json.dumps({key: value for key, value in changes.items() if value}, indent=2))
