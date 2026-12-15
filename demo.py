"""Run a self-contained horizontal fragmentation experiment."""
import sqlite3
from compare_layouts import compare_layouts
from collections import Counter
from contextlib import closing
from pathlib import Path

ROOT = Path(__file__).resolve().parent
RULES = {'ab': "province = 'AB'", 'bc': "province = 'BC'",
         'other': "province IS NULL OR province NOT IN ('AB','BC')"}
SCHEMA = '(id INTEGER PRIMARY KEY, province TEXT, cents INTEGER NOT NULL)'

def run(db, folder):
    for site in RULES:
        db.execute(f'ATTACH DATABASE ? AS {site}', (str(folder / (site + '.sqlite3')),))

    for bucket in range(3):
        db.execute(f'ATTACH DATABASE ? AS h{bucket}', (str(folder / f'customer_{bucket}.sqlite3'),))

    db.execute('BEGIN IMMEDIATE')
    for site in ['main', *RULES]:
        db.execute(f'CREATE TABLE IF NOT EXISTS {site}.orders ' + SCHEMA)
        columns = db.execute(f'PRAGMA {site}.table_info(orders)').fetchall()
        if 'customer_id' not in [column[1] for column in columns]:
            db.execute(f'ALTER TABLE {site}.orders ADD COLUMN customer_id INTEGER NOT NULL DEFAULT 0')
        db.execute(f'DELETE FROM {site}.orders')
    db.execute((ROOT / 'seed_orders.sql').read_text(encoding='utf-8'))
    original = Counter(db.execute('SELECT * FROM main.orders'))
    assert len(original) == 1000
    for site, rule in RULES.items():
        db.execute(f'INSERT INTO {site}.orders SELECT * FROM main.orders WHERE ' + rule)

    def collect(sites):
        return Counter(row for site in sites for row in db.execute(f'SELECT * FROM {site}.orders'))
    initial = collect(['ab','bc'])
    missing = original - initial
    print(f'Two-site proposal misses {sum(missing.values())} orders; first two IDs: '
          f'{sorted(row[0] for row in missing)[:2]}')
    assert collect(RULES) == original
    print(f'Corrected reconstruction: {len(original)}/{len(original)} rows, exact values and multiplicities')
    for site, rule in RULES.items():
        assert collect([site]) == Counter(db.execute('SELECT * FROM main.orders WHERE '+rule))
    for name, requests in [('regional mix',['AB']*4+['BC']*4+['ALL']*2),
                           ('reporting mix',['AB','BC']+['ALL']*8)]:
        visits = 0
        for region in requests:
            if region == 'ALL':
                routed = list(RULES)
                where, args = '', ()
            else:
                routed = [region.lower()]
                where, args = ' WHERE province = ?', (region,)
            def amount(site):
                return db.execute(f'SELECT COALESCE(SUM(cents),0) FROM {site}.orders'+where,args).fetchone()[0]
            assert sum(amount(site) for site in routed) == amount('main')
            visits += len(routed)
        print(f'{name}: {visits} routed site visits vs {len(requests)*len(RULES)} broadcast; all totals match')

    compare_layouts(db, tuple(RULES))

if __name__ == '__main__':
    folder = ROOT / 'data'
    folder.mkdir(exist_ok=True)
    with closing(sqlite3.connect(folder / 'orders.sqlite3')) as db, db:
        run(db, folder)
