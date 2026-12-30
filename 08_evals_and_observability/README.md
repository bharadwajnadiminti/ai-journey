# Evals and observability

**Subject 8 of 17** · [All subjects](../README.md)

Proves that an AI feature works, and shows when it stops working.

## Topics

| Topic | Sub-topics | Exercises |
|---|---|---|
| [1. Measuring quality](#topic-1-measuring-quality) | 1 to 4 | [5 exercises](topic_01_measuring_quality/exercises/tasks.md) |
| [2. Evaluating RAG and agents](#topic-2-evaluating-rag-and-agents) | 5 to 6 | [5 exercises](topic_02_evaluating_systems/exercises/tasks.md) |
| [3. Evals in production](#topic-3-evals-in-production) | 7 to 9 | [5 exercises](topic_03_evals_in_production/exercises/tasks.md) |

## Topic 1: Measuring quality

| Sub-topic | What's inside | First round |
|---|---|---|
| [1. Why evals, and error analysis](topic_01_measuring_quality/01_why_evals.md) | Reading outputs, naming error types, turning them into tests | core |
| [2. Building evaluation datasets](topic_01_measuring_quality/02_eval_datasets.md) | Where cases come from, labels, splits, versions, synthetic cases | core |
| [3. Metrics and the statistics you need](topic_01_measuring_quality/03_metrics_and_statistics.md) | Precision, recall, F1, averages and percentiles, confidence intervals, sample size | core |
| [4. LLM as a judge](topic_01_measuring_quality/04_llm_as_judge.md) | Rubrics, comparing pairs, bias, checking the judge against people | core |

**Exercises:** [tasks for Measuring quality](topic_01_measuring_quality/exercises/tasks.md)

## Topic 2: Evaluating RAG and agents

| Sub-topic | What's inside | First round |
|---|---|---|
| [5. Evaluating RAG](topic_02_evaluating_systems/05_rag_evaluation.md) | Recall@k, MRR, faithfulness, hallucinations, Ragas | core |
| [6. Evaluating agents](topic_02_evaluating_systems/06_agent_evaluation.md) | Result and steps, tool choice, several runs, cost per solved task | later |

**Exercises:** [tasks for Evaluating RAG and agents](topic_02_evaluating_systems/exercises/tasks.md)

## Topic 3: Evals in production

| Sub-topic | What's inside | First round |
|---|---|---|
| [7. Evals in CI](topic_03_evals_in_production/07_evals_in_ci.md) | Thresholds, prompt changes as pull requests, keeping it fast and cheap | later |
| [8. Tracing and monitoring](topic_03_evals_in_production/08_tracing_and_monitoring.md) | Traces and spans, Langfuse, LangSmith, OpenTelemetry, what to alert on | core |
| [9. A/B tests and user feedback](topic_03_evals_in_production/09_ab_tests_and_feedback.md) | Choosing a metric, sample size, reading the result, feedback as data | later |

**Exercises:** [tasks for Evals in production](topic_03_evals_in_production/exercises/tasks.md)
