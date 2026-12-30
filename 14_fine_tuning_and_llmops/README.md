# Fine-tuning and LLMOps

**Subject 14 of 17** · [All subjects](../README.md)

Builds directly on transformers and evals.

## Topics

| Topic | Sub-topics | Exercises |
|---|---|---|
| [1. Fine-tuning](#topic-1-fine-tuning) | 1 to 4 | [5 exercises](topic_01_fine_tuning/exercises/tasks.md) |
| [2. LLMOps](#topic-2-llmops) | 5 to 7 | [5 exercises](topic_02_llmops/exercises/tasks.md) |

## Topic 1: Fine-tuning

| Sub-topic | What's inside | First round |
|---|---|---|
| [1. Fine-tuning, RAG or a better prompt](topic_01_fine_tuning/01_when_to_fine_tune.md) | How to decide, costs, what fine-tuning can and can't do | core |
| [2. Preparing training data](topic_01_fine_tuning/02_training_data.md) | Format, quality, size, splits, synthetic data, rights | later |
| [3. LoRA and QLoRA](topic_01_fine_tuning/03_lora_and_qlora.md) | How LoRA works, settings, a training run with PEFT and TRL | later |
| [4. Preference tuning and distillation](topic_01_fine_tuning/04_alignment_and_distillation.md) | SFT, RLHF, DPO, GRPO, teaching a small model | later |

**Exercises:** [tasks for Fine-tuning](topic_01_fine_tuning/exercises/tasks.md)

## Topic 2: LLMOps

| Sub-topic | What's inside | First round |
|---|---|---|
| [5. Quantization](topic_02_llmops/05_quantization.md) | Numbers with fewer bits, memory, quality, formats | later |
| [6. Serving models with vLLM](topic_02_llmops/06_serving_with_vllm.md) | Continuous batching, KV cache, throughput and latency, sizing a GPU | later |
| [7. The LLMOps lifecycle](topic_02_llmops/07_llmops_lifecycle.md) | Versions of prompts, data and models, registry, release, drift | later |

**Exercises:** [tasks for LLMOps](topic_02_llmops/exercises/tasks.md)
