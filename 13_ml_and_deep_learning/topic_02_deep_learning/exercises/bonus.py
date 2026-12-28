# Topic 2 - Bonus: Out of memory
#
# 1. A free GPU, for example in Colab or Kaggle. A model that needs a little more memory than there is.
# 2. Measure the memory: only the model, after forward, after backward, after the first step. What takes up how much?
# 3. Five measures one at a time: smaller batch, accumulation, bf16 or fp16, gradient checkpointing, freezing layers.
#    Memory and seconds per step each time.
# 4. Prove with a test that accumulation gives the same gradients as the large batch.
# 5. In bonus.md: a formula with which you can estimate the need for a model with 8 billion parameters.

# Write your code below
