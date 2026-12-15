# AI usage evidence
Tool: ChatGPT (Codex). The following are worked prompt/output pairs prepared by the assistant for this project. They document the alternatives implemented in demo.py. They are not quotations from separate student chat sessions.

## Prompt 1
A bookstore often totals orders for Alberta and British Columbia. Given orders(id, province, cents), propose a simple horizontal split that targets these two regional queries. Show the predicates.

## AI output 1
Use an Alberta fragment selected by WHERE province = 'AB' and a British Columbia fragment selected by WHERE province = 'BC'. For an Alberta total, sum cents on the Alberta fragment. Use the analogous rule for British Columbia.

## Evaluation
Both predicates work for their named region. As a complete partition this is incomplete. On each repeated ten-order pattern the Ontario and NULL records disappear, for 200 missing records out of 1,000.

## Prompt 2
The same table also has Ontario orders and orders whose shipping province is NULL. Revise the design to preserve every row. Give a reconstruction test and route regional and global totals.

## AI output 2
Keep the two named fragments. Add a residual fragment with WHERE province IS NULL OR province NOT IN ('AB','BC'). Reconstruct using UNION ALL across the three fragments and compare every row with the source, including multiplicities. Route AB and BC requests to the corresponding site. For the global total, add all three local sums.

## Evaluation
The implementation collects the three result streams in a Python Counter, equivalent to retaining duplicates with UNION ALL and counting multiplicities. Reconstruction passed, each fragment matched its reference predicate, and all 20 aggregate results matched. Actual stdout is in results.txt. This test uses clean province codes; applications accepting mixed spellings would need an input policy.

## Extension: worked design prompt
How should we evaluate province placement if the same bookstore frequently looks up all orders for one customer? Use the same dataset and number of sites.

## Proposed output and evaluation
Compare against three buckets keyed by customer_id modulo three. Replay identical traces and verify counts and monetary totals against the central orders table. The customer-heavy trace took 14 customer-layout visits versus 28 province-layout visits. Reversing the workload reversed the winner; an even mix tied at 22. The comparison assumes direct routing on the partition key and no secondary routing directory.
