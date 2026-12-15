# Adaptive RAG efficiency lab

An offline retrieval experiment inspired by AMIE and RadCopilot. The fixed baseline ranks runbook snippets by lexical overlap. The adaptive variant bypasses ranking when it finds a single known runbook ID. Both use the same synthetic corpus, queries, relevance labels, and abstention rules.

## Support desk challenge

Can a shortcut keep all the evidence for a question that spans two procedures? The [original retrieval rules](https://github.com/r-aaron-graham/adaptive-rag-efficiency-lab/blob/c33b13fd84a51f275185024abd68f1116fa0190c/benchmark.py) were fixed before this second experiment. The [new corpus](challenge-v1.json) has eight fictional procedures and 18 labeled queries. It shares no documents or queries with the original runbooks.

Run `python challenge.py` with Python 3.11 or later. [Inspect all retrieved IDs and labels](results-challenge-v1.json) or run `python -m unittest -v` to verify the report.

| Strategy | Exact citation sets | Mixed requests | Correct abstentions | Missed answerable queries¹ | Mean words retrieved |
| --- | ---: | ---: | ---: | ---: | ---: |
| Fixed ranking | 14/18 | 4/4 | 4/4 | 2/14 | 12.50 |
| ID shortcut | 13/18 | 2/4 | 4/4 | 2/14 | 10.50 |
| Guarded shortcut | 15/18 | 4/4 | 4/4 | 2/14 | 11.83 |

¹ A miss here means retrieval returned nothing for an answerable query. Exact sets also penalize extra or missing citations. The denominator of 18 includes the four queries that should return nothing.

- **Dropped evidence.** For `s01 and missed installation`, the shortcut stops at the order procedure. The guard falls back to ranking and retrieves both the order and dispatch procedures.
- **Extra evidence.** For `s07 returned modem serial number`, fixed ranking also returns the lost-modem procedure. The guard keeps only the referenced procedure.
- **Unresolved errors.** All three strategies miss both paraphrases, including `customer billed twice for one purchase`. The guarded strategy also returns an extra procedure for `lost modem serial number`.

The guard wins by one exact set over fixed ranking on this small, hand-authored challenge. A next experiment would compare a semantic retriever on new paraphrases and track unwanted results on unsupported requests. These measurements cover retrieval alone. They cannot establish answer quality or production savings.

[Original experiment](#guarded-shortcut-experiment) · [Applied AI portfolio](https://github.com/r-aaron-graham/AI-ML-Portfolio)

## Retrieval architecture

```mermaid
flowchart TD
    Q[Synthetic query] --> F[Fixed lexical ranking]
    Q --> A{Exactly one known ID?}
    A -->|No| R[Rank corpus]
    A -->|Yes| S[Original shortcut]
    A -->|Yes| G{All non-stop-word terms covered?}
    G -->|Yes| T[Guarded shortcut]
    G -->|No| R
    F --> V[Compare citations and abstentions]
    S --> V
    T --> V
    R --> V
    V --> M[Context words and latency]
```

### Engineering interpretation

The experiment tests a routing trade-off: bypassing retrieval work may sacrifice evidence completeness. The guarded variant restores the observed baseline citation accuracy on the existing fixture, but also restores its mean context size. This is not evidence of a net cost or latency improvement.

The separate support desk challenge above checks the frozen rules against different documents. Once published, both datasets serve as regression fixtures.

## Try the benchmark

Python 3.11 or later. No third-party dependencies or credentials.

```bash
git clone https://github.com/r-aaron-graham/adaptive-rag-efficiency-lab.git
cd adaptive-rag-efficiency-lab
python -m unittest -q
python benchmark.py
```

See [results-v1.json](results-v1.json) for exact citation sets, abstentions, retrieved context size, and p50/p95 retrieval latency across repeated runs. Word count is a proxy for input size. This build measures retrieval only and uses no model tokenizer or generation provider.

The single-ID shortcut can lose relevant context when the query also asks about a second runbook. The dataset includes this case explicitly. With six synthetic documents, timings describe this local run and can vary with hardware and process load.

## Guarded shortcut experiment

The guarded variant takes the single-ID shortcut only when the referenced
document also contains every non-stop-word query term. Otherwise it uses the
fixed ranking. For `r04 restore drills`, this fallback retrieves both labeled
documents (`r03` and `r04`).

| Strategy | Exact citation sets | Correct abstentions | Mean context words |
| --- | ---: | ---: | ---: |
| Fixed | 10/10 | 2/2 | 10.9 |
| Adaptive | 9/10 | 2/2 | 9.9 |
| Guarded adaptive | 10/10 | 2/2 | 10.9 |

[Raw results](results-guarded-v1.json) include per-query evidence and timings.
This is a regression check on the existing synthetic cases. It does not
establish that the guard generalizes or improves latency.

## Reproduce a retrieval failure

Look for `r04 restore drills` in the benchmark output. The original shortcut
returns `r04` alone. The guarded route falls back to ranking and returns both
expected references. The original shortcut saves one context word per query
on average in this fixture. The guarded route matches the fixed baseline's
context size.

Have a query that exposes another routing failure? [Open an issue](https://github.com/r-aaron-graham/adaptive-rag-efficiency-lab/issues/new) with a synthetic query, expected source IDs, and the actual IDs returned. [Follow the author](https://github.com/r-aaron-graham) for related AI engineering projects.

## Deployment verification

```sh
docker build -t reviewer-smoke .
docker run --rm reviewer-smoke
```

The expected result is a JSON benchmark report containing fixed, adaptive, and guarded adaptive strategies. The benchmark uses synthetic inputs. Latency varies by machine and is excluded from the container acceptance check.

The benchmark regression test compares all deterministic fields, including per-query citations and abstentions, with the checked-in report. Timing is machine-dependent and excluded from the comparison.
