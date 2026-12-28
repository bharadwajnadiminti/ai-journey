# Topic 2 - Exercise 1: Quantization, measured
#
# 1. quantize and dequantize with any number of bits, symmetrically, per matrix, per row or per group.
# 2. Tests: 8 bits have an error under 2% on bell-shaped weights, an outlier only harms its own group.
# 3. Take the weights of a small model from the Hub. Error for each layer with 8, 4 and 3 bits. Which layers are sensitive?
# 4. Put the quantized weights back into the model and measure the perplexity on 50 texts: 16, 8, 4, 3 bits, per matrix and per group of 32.
# 5. measure.py: the same questions to a 4-bit and an 8-bit version, locally with Ollama or llama.cpp.
#    Memory, tokens per second and accuracy with 50 questions of your own.

# Write your code below
