# Adaptive RAG efficiency lab · v0.1.0

An offline retrieval experiment inspired by AMIE and RadCopilot. The fixed baseline ranks runbook snippets by lexical overlap. The adaptive variant bypasses ranking when it finds a single known runbook ID. Both use the same synthetic corpus, queries, relevance labels, and abstention rules.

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

For a stronger follow-up experiment, freeze the routing rule before evaluating a separate held-out corpus. Include multi-document questions, unknown identifiers, paraphrases and distractors. Report exact-set accuracy, abstention errors and context size independently from machine-dependent timing. No LLM answer-quality or token-cost claim is supported by this retrieval-only fixture.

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
