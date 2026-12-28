# Topic 2 - Exercise 2: A server under load
#
# 1. simulate.py: requests arrive at random times, with random input and output lengths. A server with N places and limited cache memory.
#    Two strategies: static and continuous.
# 2. Output: throughput, TTFT at p50 and p95, ITL, average use of the places.
# 3. Tests: no request is lost, the cache limit is never exceeded, continuous is never slower than static in throughput.
# 4. Raise the arrival rate step by step. At which point does the p95 of the TTFT tip over? Draw it as a text diagram.
# 5. load_test.py with httpx and asyncio against any server with the OpenAI interface (vLLM, Ollama, llama.cpp), streaming, with 1, 4, 16 users.
# 6. Work out: how many conversations fit onto a card with 24 GB, for a model of your choice, with 4,000 and 32,000 tokens?

# Write your code below
