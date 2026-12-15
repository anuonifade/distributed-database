# Regional order fragmentation (CSCI 7785, Option 2)

Requires Python 3 with the standard sqlite3 module. From this directory run:

    python3 demo.py

The script reads seed_orders.sql and rebuilds only the demo orders tables in data/orders.sqlite3 (source), data/ab.sqlite3, data/bc.sqlite3 and data/other.sqlite3. These files persist after exit. Rerunning replaces the demo rows in one transaction. Use the command above with assertions enabled. No server or dependencies are required.

The recursive SQL query generates 100 batches of the paper’s ten-order fixture with unique IDs. Each batch has four AB, four BC, one ON and one NULL. To inspect the saved source with the optional SQLite CLI, run:

    sqlite3 data/orders.sqlite3 "SELECT COALESCE(province,'unknown'), COUNT(*), SUM(cents) FROM orders GROUP BY province;"

The regional mix contains four Alberta requests, four British Columbia requests and two global requests. The reporting mix contains one of each regional request and eight global requests. The baseline visits all three sites for every request, applying the same predicate. A site visit counts a logical query destination. The main table is the correctness oracle.

Presentation walkthrough: explain why province matches a regional SUM query; predict how many rows the initial design omits; run the script; compare the two workloads; explain why file access on one machine cannot establish a network speedup. To explore workload sensitivity, change the two request lists using AB, BC or ALL and rerun.

Submission: add the second student's details and personalize the reflection. Place these files in the group's GitHub repository, verify access, and include that repository URL with your submission.

## Compare two partition keys
The same run also builds data/customer_0.sqlite3 through data/customer_2.sqlite3. The SQL seed cycles through 97 customer IDs. Customer placement uses customer_id % 3; province placement retains the three original predicates. compare_layouts.py runs three ten-request traces against both layouts and an executed broadcast. For every query, both the order count and total cents must equal the central reference. The source is excluded from the visit metric. Run without Python's -O flag to enable reconstruction checks.

For the presentation, begin with the two-site failure, then predict which layout wins when customer service takes over. Change one customer request to a province request in the mixed trace and rerun: province placement saves two visits while customer placement adds two. Restore the original trace to reproduce results.txt.
