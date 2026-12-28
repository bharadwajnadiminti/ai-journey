# Topic 2 - Bonus: GitOps in miniature
#
# 1. A YAML file in a Git repository describes which containers should run: name, image, number, variables.
# 2. Your program compares it every 10 seconds with docker ps, and corrects the difference.
# 3. Containers get a hash of their description as a label, so that you recognise changes.
# 4. Update one after the other, and only continue when the new one is healthy. Otherwise, stop and report.
# 5. Kill containers at random. Does everything come back?
# 6. In bonus.md: what's missing compared with Kubernetes? Name at least eight things.

# Write your code below
