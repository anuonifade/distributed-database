"""Replay the same queries against two three-site placements and a central oracle."""
from collections import Counter

def compare_layouts(db, regions):
    buckets = ('h0', 'h1', 'h2')
    for index, site in enumerate(buckets):
        db.execute(f'CREATE TABLE IF NOT EXISTS {site}.orders (id INTEGER PRIMARY KEY, province TEXT, cents INTEGER NOT NULL, customer_id INTEGER NOT NULL)')
        db.execute(f'DELETE FROM {site}.orders')
        db.execute(f'INSERT INTO {site}.orders SELECT * FROM main.orders WHERE customer_id % 3 = ?', (index,))
    rows = Counter(db.execute('SELECT * FROM main.orders'))
    for sites in (regions, buckets):
        assert Counter(row for site in sites for row in db.execute(f'SELECT * FROM {site}.orders')) == rows

    regional = [('province', province) for province in ('AB','BC','ON',None,'QC','AB','BC','AB')]
    customers = [('customer_id', customer) for customer in (1,2,3,4,5,96,97,999)]
    workloads = {
        'regional operations': regional + customers[:1] + [('global', None)],
        'customer service': regional[:1] + customers + [('global', None)],
        'mixed operations': regional[:4] + customers[:4] + [('global', None)] * 2,
    }
    for name, requests in workloads.items():
        visits = Counter()
        for column, value in requests:
            where = '' if column == 'global' else f' WHERE {column} IS ?'
            args = () if column == 'global' else (value,)
            def read(sites):
                count = cents = 0
                for site in sites:
                    part = db.execute(f'SELECT COUNT(*), COALESCE(SUM(cents),0) FROM {site}.orders' + where, args).fetchone()
                    count += part[0]
                    cents += part[1]
                return count, cents
            province_sites, customer_sites = regions, buckets
            if column == 'province':
                province_sites = ({'AB':'ab','BC':'bc'}.get(value, 'other'),)
            elif column == 'customer_id':
                customer_sites = (buckets[value % 3],)
            expected = read(('main',))
            for layout, sites in [('province', province_sites), ('customer', customer_sites), ('broadcast', regions)]:
                actual = read(sites)
                if actual != expected:
                    raise ValueError(f'{layout}: {column}={value!r}: {actual} differs from {expected}')
                visits[layout] += len(sites)
        print(f'{name}: province={visits["province"]}, customer={visits["customer"]}, broadcast={visits["broadcast"]}; counts and cents verified')
