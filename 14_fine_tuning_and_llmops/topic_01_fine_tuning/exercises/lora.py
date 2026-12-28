# Topic 1 - Exercise 2: LoRA, by hand and with a library
#
# 1. lora.py: your own LoRA layer around nn.Linear, with merge. Tests: unchanged at the start, the base receives no gradient,
#    merged gives the same output as unmerged.
# 2. train.py: SFT with TRL and PEFT, with the data from exercise 1. All settings as arguments. Model commit fixed.
# 3. Before the training, print one example exactly as the model sees it, and count how many are cut off.
# 4. compare.py on the same test cases: small model with a prompt, small model with LoRA, one large model through the API with a prompt.
#    Accuracy with uncertainty, share of valid JSON, seconds, costs per 1,000 cases.
# 5. Three runs with only one difference each: r = 4 or 32, only attention or all-linear, 200 or all examples.
# 6. 20 general questions before and after. Has something got worse?

# Write your code below
