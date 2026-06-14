# Graph Report - heartbeat  (2026-06-14)

## Corpus Check
- 8 files · ~1,315 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 71 nodes · 78 edges · 17 communities (10 shown, 7 thin omitted)
- Extraction: 97% EXTRACTED · 3% INFERRED · 0% AMBIGUOUS · INFERRED: 2 edges (avg confidence: 0.8)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `d550c087`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- [[_COMMUNITY_Community 0|Community 0]]
- [[_COMMUNITY_Community 1|Community 1]]
- [[_COMMUNITY_Community 2|Community 2]]
- [[_COMMUNITY_Community 3|Community 3]]
- [[_COMMUNITY_Community 4|Community 4]]
- [[_COMMUNITY_Community 5|Community 5]]
- [[_COMMUNITY_Community 6|Community 6]]
- [[_COMMUNITY_Community 7|Community 7]]
- [[_COMMUNITY_Community 8|Community 8]]
- [[_COMMUNITY_Community 9|Community 9]]
- [[_COMMUNITY_Community 10|Community 10]]
- [[_COMMUNITY_Community 14|Community 14]]
- [[_COMMUNITY_Community 15|Community 15]]
- [[_COMMUNITY_Community 16|Community 16]]

## God Nodes (most connected - your core abstractions)
1. `_TrackingLoop` - 12 edges
2. `aethon-heartbeat` - 8 edges
3. `HeartbeatLoop` - 7 edges
4. `_ErrorLoop` - 5 edges
5. `HeartbeatResult` - 5 edges
6. `Changelog` - 5 edges
7. `[1.0.2] - 2026-04-16` - 3 edges
8. `[1.0.1] - 2026-04-10` - 3 edges
9. `API` - 3 edges
10. `test_run_once_acts_on_undone_items()` - 2 edges

## Surprising Connections (you probably didn't know these)
- `test_heartbeat_result_defaults()` --calls--> `HeartbeatResult`  [INFERRED]
  tests/unit/test_heartbeat_loop.py → src/aethon/heartbeat/loop.py
- `test_heartbeat_result_fields()` --calls--> `HeartbeatResult`  [INFERRED]
  tests/unit/test_heartbeat_loop.py → src/aethon/heartbeat/loop.py

## Communities (17 total, 7 thin omitted)

### Community 0 - "Community 0"
Cohesion: 0.15
Nodes (12): aethon-heartbeat, API, code:python (from aethon.heartbeat import HeartbeatLoop, HeartbeatResult), code:mermaid (graph TD), Configuration, Dependency graph, Error handling, HeartbeatLoop methods (+4 more)

### Community 1 - "Community 1"
Cohesion: 0.17
Nodes (11): [1.0.0] - 2026-03-15, [1.0.1] - 2026-04-10, [1.0.2] - 2026-04-16, [1.0.3] - 2026-05-10, Added, Changed, Changed, Changed (+3 more)

### Community 3 - "Community 3"
Cohesion: 0.38
Nodes (4): fetch_items(), is_done(), Execute one full reconciliation cycle., take_action()

### Community 4 - "Community 4"
Cohesion: 0.4
Nodes (4): test_run_once_acts_on_undone_items(), test_run_once_all_done_is_noop(), test_run_once_empty_items(), test_run_once_sync_returns_result()

### Community 5 - "Community 5"
Cohesion: 0.4
Nodes (4): ABC, HeartbeatLoop, Periodic state reconciler for any stateful REST workflow (ADR-033).      Polls a, Called when take_action raises. Override for structured logging.

### Community 6 - "Community 6"
Cohesion: 0.5
Nodes (3): _ErrorLoop, Loop whose take_action always raises., test_run_once_error_counted_not_raised()

### Community 8 - "Community 8"
Cohesion: 0.5
Nodes (4): HeartbeatResult, Structured result from one heartbeat cycle.     schema: aethon/infra/schemas/hea, test_heartbeat_result_defaults(), test_heartbeat_result_fields()

## Knowledge Gaps
- **27 isolated node(s):** `HeartbeatLoop that tracks every call for assertion.`, `Loop whose take_action always raises.`, `An error on one item must not block processing of subsequent items.`, `HeartbeatLoop must import cleanly with zero third-party packages.`, `Structured result from one heartbeat cycle.     schema: aethon/infra/schemas/hea` (+22 more)
  These have ≤1 connection - possible missing edges or undocumented components.
- **7 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `HeartbeatResult` connect `Community 8` to `Community 3`?**
  _High betweenness centrality (0.162) - this node is a cross-community bridge._
- **Why does `_TrackingLoop` connect `Community 2` to `Community 4`, `Community 6`?**
  _High betweenness centrality (0.092) - this node is a cross-community bridge._
- **Why does `test_heartbeat_result_defaults()` connect `Community 8` to `Community 4`?**
  _High betweenness centrality (0.075) - this node is a cross-community bridge._
- **Are the 2 inferred relationships involving `HeartbeatResult` (e.g. with `test_heartbeat_result_defaults()` and `test_heartbeat_result_fields()`) actually correct?**
  _`HeartbeatResult` has 2 INFERRED edges - model-reasoned connections that need verification._
- **What connects `HeartbeatLoop that tracks every call for assertion.`, `Loop whose take_action always raises.`, `An error on one item must not block processing of subsequent items.` to the rest of the system?**
  _27 weakly-connected nodes found - possible documentation gaps or missing edges._