# Quality plan

An ISO/IEC 25010-aligned quality assessment for the Dead Catalogue (phase 1). It is not a certification. Each row has a requirement that can be tested, how it is measured, and the backlog item that produces the evidence. Status says whether evidence exists today.

**Source of the characteristic names.** ISO/IEC 25010:2023 lists nine product quality characteristics: functional suitability, performance efficiency, compatibility, interaction capability, reliability, security, maintainability, flexibility and safety. The standard's text is paywalled and this environment could not reach a public summary, so the names and sub-characteristics below are from the maintainer's recollection of the 2023 revision (it renamed portability to flexibility and added interaction capability and safety). Check them against a public source before anyone cites this document as aligned (W-0030 does this at the end of phase 1).

Status values: `evidenced` (a test or report exists), `planned` (an item will produce it), `n/a`.

| Characteristic | Requirement | Measure | Evidence item | Status |
|---|---|---|---|---|
| Functional suitability: completeness | Every show in scope (1965 to 1995) that a retained source lists has an event; shows missing from a source are reported | Per-source enumeration compared with an independent inventory; discrepancy report | W-0028 | planned |
| Functional suitability: correctness | A conflict is logged whenever two sources give different values, and no value is overwritten | Offline tests on fixtures with known disagreements; precedence results match the table | W-0007, W-0021 | partly evidenced (conflict derivation, `tests/test_db.py`) |
| Functional suitability: appropriateness | Phase-1 outputs answer the verification queries (play counts, affinity, anti-affinity per decade) | Queries run on the loaded database with saved output | W-0027 | planned |
| Performance efficiency: time behaviour | Full load, export and each verification query finish within thresholds set in W-0026 on the CI runner | Seeded synthetic database at expected scale, timings recorded | W-0026 | planned |
| Performance efficiency: resource utilisation and capacity | Database and exports stay under the size limits set in W-0026; fetching respects the 1.5 second floor and server limits | Size and request-count measurements; fetch tests | W-0026, W-0018 | fetch evidenced; size planned |
| Compatibility: interoperability | CSV and JSON exports have documented, stable columns and ordering | Schema description in README or `docs/`; a test fails on an unannounced column change | W-0020 | planned |
| Compatibility: co-existence | A run does not harm the sources it reads | Fetch tests for robots.txt, rate-limit headers, backoff and circuit breaker | W-0018 | evidenced (`tests/test_fetch.py`) |
| Interaction capability | A new contributor can run the pipeline from the README, and the CLI reports errors with the cause | README walkthrough tried from a clean devcontainer; CLI error tests | W-0003, W-0023 | planned |
| Reliability: faultlessness | Re-running a job on the same inputs gives byte-identical rows and exports | Idempotency tests, including the export round trip (ADR-0011) | W-0002 (done), W-0022 | evidenced for stage 0; planned for the real pipeline |
| Reliability: fault tolerance and recoverability | A failed or cancelled run leaves stored state intact, and an interrupted load can continue | Failure-injection tests; batch checkpoint tests | W-0024, W-0033 | partly evidenced: batches resume from the last finished month; failure injection not yet tested |
| Reliability: availability of data | A failed or cancelled run is visible and resumable | Run log, run ledger and resumable batches (ADR-0023) | W-0023, W-0024 | partly evidenced: each run publishes what finished, even on failure (ADR-0023) |
| Security: confidentiality | Secrets come only from environment secrets; no credential appears in logs, fixtures, cache metadata or exports; the fetch client redacts credential query parameters from URLs | `tests/test_fetch.py` redaction tests; secret scan in CI | W-0023, W-0056 | partly evidenced |
| Security: integrity and resistance | Workflows have least-privilege tokens; the populate run commits only `data/` onto the branch it was started from and no workflow pushes to `main` on its own (ADR-0023); dependencies are minimal and pinned | Workflow review; lock file; dependency audit | W-0003 | planned |
| Maintainability: modularity, analysability, modifiability | One module per concern, one fetch path, decisions in ADRs, lint and type checks pass | `make check`, `make typecheck`, `tests/test_fetch.py::test_only_the_fetcher_uses_httpx_get` | all | evidenced |
| Maintainability: testability | Tests run offline on saved fixtures and finish in under a minute | `make test` in CI with no network | all | evidenced |
| Flexibility: adaptability | Adding a source or a band is a configuration change plus, for a source, one parser module | A test adds a fake act by YAML only | W-0021, W-0029 | planned |
| Flexibility: installability and replaceability | The project builds from a clean devcontainer and CI on Python 3.12 | Devcontainer build; CI | W-0003 | CI evidenced; devcontainer unverified |
| Safety | No harm to people or property arises from this software | Not applicable: it reads public web pages and writes local files | | n/a |

## Open gaps

- Devcontainer build and `sync-skills` are unverified (W-0003).
- No requirement yet covers log retention or alerting; W-0023 and W-0024 own them.
- Thresholds in the performance rows are set in W-0026; until then they are not testable.
