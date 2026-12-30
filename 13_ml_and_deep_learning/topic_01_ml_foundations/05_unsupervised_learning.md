# 5: Clustering and dimension reduction

**[Topic 1: Machine learning foundations](../README.md#topic-1-machine-learning-foundations)** · **Sub-topic 5 of 11** · [All topics](../README.md) · [Exercises for Topic 1](exercises/tasks.md) · [For later](../../START_HERE.md#the-core-notes)

**Previous:** [4: Metrics and validation](04_ml_metrics.md) · **Next:** [6: Neural networks](../topic_02_deep_learning/06_neural_networks.md)

---

## Overview

Often there are no labels: 8,000 support tickets, and nobody knows what the big topics are. **Unsupervised learning** finds structure in data without the right answer being given. In this sub-topic, you group texts with embeddings, reduce dimensions, and learn to mistrust the results in a healthy way.

**After this sub-topic you can**

- use k-means and explain how it works
- choose between k-means, DBSCAN and HDBSCAN
- reduce dimensions with PCA, and say what's lost
- group tickets by topic and have the groups named by an LLM
- check whether the groups mean anything

**Why an AI Engineer needs it:** "What are our users really asking?" is the first question in every AI project. Grouping embeddings answers it in one afternoon. You find topics for your eval dataset, gaps in the documents, and duplicates.

## 1. k-means

You say how many groups there should be, for example 3. Then:

```mermaid
flowchart LR
    A["Place k centres"] --> B["Each point goes to<br/>the nearest centre"]
    B --> C["Each centre moves to the<br/>mean of its points"]
    C -->|"something changed"| B
    C -->|"nothing changed"| D["done"]
```

**How to read this diagram**

k-means divides points into k groups, and nobody has said beforehand which ones. Read it from left to right.

1. **Place k centres** somewhere, for example 3.
2. **Each point goes to its nearest centre.** That gives you three groups.
3. **Each centre moves to the middle** of its group.
4. **Has something changed?** Because the centres have moved, a different one may now be nearer for some points. So back to step 2.
5. **If nothing changes any more,** it's done.

Usually, 10 to 20 rounds are enough.

There are two weak points: you have to say yourself how many groups there are, and the result depends on where the centres begin. That's why the library tries several beginnings by itself and takes the best.

```python
import numpy as np

def kmeans(X, k, rng, rounds=50):
    centres = X[rng.choice(len(X), k, replace=False)]
    for i in range(rounds):
        groups = np.linalg.norm(X[:, None] - centres[None], axis=2).argmin(1)
        new = np.array([X[groups == g].mean(0) if (groups == g).any() else centres[g] for g in range(k)])
        if np.allclose(new, centres):
            break
        centres = new
    return groups, centres, i

rng = np.random.default_rng(1)
X = np.vstack([rng.normal(c, 0.6, (100, 2)) for c in ((0, 0), (5, 0), (2, 4))])
groups, centres, rounds = kmeans(X, 3, rng)
print("rounds", rounds, "| centres", sorted(centres.round(1).tolist()), "| sizes", np.bincount(groups))
```

```text
rounds 4 | centres [[-0.0, -0.0], [2.0, 4.0], [4.9, 0.0]] | sizes [100 100 100]
```

k-means finds the centres that we put into the data. Its weaknesses:

- You have to know the number of groups beforehand.
- It assumes that groups are round and about the same size.
- Every point belongs to a group, even complete outliers.
- The result depends on the start. `sklearn` tries several and takes the best.
- Features with large numbers dominate. So scale.

## 2. How many groups?

The **silhouette value** compares: how close is a point to its own group, how close to the next one? From -1 to 1, higher is better.

```python
from sklearn.cluster import KMeans
from sklearn.metrics import silhouette_score

for k in (2, 3, 4, 6):
    labels = KMeans(k, n_init=10, random_state=0).fit_predict(X)
    print(k, round(silhouette_score(X, labels), 3))
```

```text
2 0.553
3 0.777
4 0.621
6 0.317
```

Three is the best here. With real data, the curve is rarely so clear. Then the use decides: "How many topics can the team work with?" 12 are more helpful than 140, even if 140 has the better value.

## 3. Density instead of centre: DBSCAN and HDBSCAN

**DBSCAN** says: a group is an area in which many points are close together. Points on their own are **noise** and belong to nothing (label -1):

```python
from sklearn.cluster import DBSCAN, HDBSCAN
from sklearn.datasets import make_moons

moons, real = make_moons(400, noise=0.06, random_state=0)
moons = np.vstack([moons, [[3, 3], [-3, -2], [3, -3]]])                   # three outliers
from sklearn.metrics import adjusted_rand_score
for name, m in (("k-means", KMeans(2, n_init=10, random_state=0)), ("DBSCAN", DBSCAN(eps=0.2)), ("HDBSCAN", HDBSCAN(min_cluster_size=20))):
    labels = m.fit_predict(moons)
    print(f"{name:8} agreement {adjusted_rand_score(real, labels[:400]):.2f}  outliers {labels[400:].tolist()}")
```

```text
k-means  agreement 0.25  outliers [0, 1, 0]
DBSCAN   agreement 1.00  outliers [-1, -1, -1]
HDBSCAN  agreement 0.99  outliers [-1, -1, -1]
```

The data are two crescents that interlock. k-means cuts them through the middle, because it only knows round groups. The others follow the shape and recognise the outliers.

| | k-means | DBSCAN | HDBSCAN |
|---|---|---|---|
| Number of groups | You choose | Found | Found |
| Shape | Round | Any | Any |
| Outliers | No | Yes | Yes |
| Difficult setting | k | `eps`, a distance | Only the smallest group size |
| For text topics | Good for a first look | Seldom | Often the best choice |

```text
k-means: which centre is nearest?          DBSCAN: who has close neighbours?

   a a a a | b b                              a a a a a a
  a        |    b                            a           a
  a    b b | b  b   b                        a    b      a    b
       b   |        b                             b           b
        b  | b b b b                               b b b b b b      x  <- alone: noise, label -1

cuts straight through both shapes          follows the shapes
```

**How to read this diagram**

The same points are divided in two ways. There are two shapes that lie inside each other, like two half moons.

1. **On the left, k-means:** it only asks which centre is nearer. The result is always a straight border. It cuts through both shapes, and points that belong together are separated.
2. **On the right, DBSCAN:** it asks who has close neighbours. From one point, it goes on to the next, as long as they're close enough. So it follows the shape, however crooked it is.
3. **The `x` on the right** has no neighbours. DBSCAN doesn't force it into a group but calls it noise, with the label -1.

You don't have to give the number of groups either. Instead, you say what "close" means. For user questions, the noise is often interesting: these are the unusual ones that nobody has thought of.

## 4. Reducing dimensions: PCA

Embeddings have hundreds of dimensions. In them, distances become less meaningful, and nobody can draw them. **PCA** looks for the directions in which the data vary most, and only keeps those:

```python
from sklearn.decomposition import PCA

rng = np.random.default_rng(2)
hidden = rng.normal(size=(500, 5))                                        # really only 5 independent things
wide = hidden @ rng.normal(size=(5, 100)) + rng.normal(0, 0.3, (500, 100))   # visible as 100 columns
pca = PCA(20).fit(wide)
print("explained by the first 1, 3, 5, 10:", pca.explained_variance_ratio_.cumsum()[[0, 2, 4, 9]].round(3))
```

```text
explained by the first 1, 3, 5, 10: [0.29  0.73  0.984 0.986]
```

Five directions explain nearly everything, although there are 100 columns. Uses: less memory for vectors, quicker computing, less noise before grouping.

For **drawing** in two dimensions, there are **UMAP** and **t-SNE**. They show groups beautifully, but beware: the distance **between** groups and their size mean hardly anything. So use the picture to look and not as proof.

```text
two columns that say nearly the same        one new direction is enough

  |            . .                                       . .
  |         . . .                                     . . .   /
  |       . . .                                     . . . /        direction 1: a lot of variation, keep it
  |     . . .                                     . ./.
  |   . .                                        / .               direction 2, across: hardly any, leave it out
  +----------------
```

**How to read this diagram**

Each dot is a row with two columns, for example the length of a text in characters and in tokens. The two say nearly the same thing.

1. **On the left:** the dots lie along a slanting line. If you know one value, you nearly know the other as well.
2. **On the right:** PCA lays a new direction along this line. This is direction 1, and nearly all of the differences lie in it.
3. **Direction 2 runs across it.** There, the dots hardly differ, so you can leave it out.

Two columns become one, and hardly anything is lost.

With embeddings, it's the same on a larger scale: from 1,000 numbers, you often only need 250. That saves memory and makes the search faster. How much is lost, you have to measure with your own test questions.

## 5. Grouping support tickets

The complete recipe: embeddings, reduce, group, name, check. Here with TF-IDF and SVD instead of an embedding model, so that it runs without a key:

```python
from sklearn.decomposition import TruncatedSVD
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import Normalizer

rng = np.random.default_rng(3)
PARTS = {
    "invoice": ("invoice amount wrong", "charged twice", "refund for invoice", "payment failed card", "invoice address change"),
    "login": ("cannot log in", "password reset mail missing", "login code not arriving", "account locked after login", "two factor login broken"),
    "export": ("export csv empty", "export pdf broken", "download report export", "export takes too long", "scheduled export missing"),
}
FILLER = ("please help", "since yesterday", "urgent", "thank you", "on my laptop", "for our team", "again")
tickets, truth = [], []
for topic, parts in PARTS.items():
    for _ in range(80):
        tickets.append(" ".join([*rng.choice(parts, 2, replace=False), rng.choice(FILLER)])); truth.append(topic)

tfidf = TfidfVectorizer()
space = make_pipeline(TruncatedSVD(10, random_state=0), Normalizer())
points = space.fit_transform(tfidf.fit_transform(tickets))
labels = KMeans(3, n_init=10, random_state=0).fit_predict(points)
print("agreement with the real topics:", round(adjusted_rand_score(truth, labels), 2))
words = np.array(tfidf.get_feature_names_out())
for g in range(3):
    mean = np.asarray(tfidf.transform([t for t, l in zip(tickets, labels) if l == g]).mean(0)).ravel()
    centre_first = np.argsort(np.linalg.norm(points - points[labels == g].mean(0), axis=1))[:2]
    print(g, (labels == g).sum(), words[mean.argsort()[::-1][:4]].tolist(), "| example:", tickets[centre_first[0]])
```

```text
agreement with the real topics: 1.0
0 80 ['login', 'cannot', 'log', 'in'] | example: account locked after login login code not arriving urgent
1 80 ['export', 'pdf', 'scheduled', 'too'] | example: export csv empty download report export urgent
2 80 ['invoice', 'payment', 'failed', 'card'] | example: invoice amount wrong charged twice urgent
```

In reality, you give an LLM ten typical examples per group (those near the centre, plus a few from the edge) and ask for a name and a description of one sentence:

```python
def naming_prompt(examples: list[str], other_topics: list[str]) -> str:
    return ("These support tickets were grouped automatically. Give the group a name of at most 4 words and one sentence of description. "
            "If they don't belong together, answer 'mixed'.\n"
            f"Names already used: {', '.join(other_topics) or 'none'}\n\n" + "\n".join(f"- {e}" for e in examples))

print(naming_prompt(["export csv empty urgent", "export pdf broken again"], ["Login problems"])[:120], "...")
```

"Mixed" is an important exit: without it, the model invents a nice name for any random pile. The library **BERTopic** bundles this whole recipe.

## 6. Is it right?

Grouping **always** returns groups, even in pure noise:

```python
noise = np.random.default_rng(0).random((500, 2))
print("silhouette in pure noise:", round(silhouette_score(noise, KMeans(5, n_init=10, random_state=0).fit_predict(noise)), 2))
# silhouette in pure noise: 0.39
```

So check it:

1. **Read.** 20 random examples per group. Would you put them together?
2. **Repeat.** Another start or 80% of the data: do the same groups appear?
3. **Compare** with something that you know: product, language, channel. Embeddings like to group by **language** or length instead of by topic.
4. **Use.** Does anyone decide something differently because of the groups?

If you need the same categories every month, grouping isn't the right tool. Use it **once** to find the categories, fix them, and then train a classifier with them ([2](02_linear_models.md#6-a-text-classifier-in-twenty-lines)). Otherwise, "group 3" is something else each month.

## 7. Recognising outliers

The reverse question: what doesn't fit anywhere? Useful for unusual requests, broken sensors, strange logins. `IsolationForest` separates points with random cuts. Those that are alone after a few cuts are unusual:

```python
from sklearn.ensemble import IsolationForest

rng = np.random.default_rng(4)
normal = np.c_[rng.normal(800, 200, 990), rng.normal(5, 1.5, 990)]        # tokens and tool calls per run
strange = np.c_[rng.normal(9000, 500, 10), rng.normal(45, 3, 10)]
values = np.vstack([normal, strange])
flagged = IsolationForest(contamination=0.01, random_state=0).fit_predict(values) == -1
print("flagged:", flagged.sum(), "of them really strange:", flagged[990:].sum())
```

```text
flagged: 10 of them really strange: 10
```

For your agents, that means: runs that use an unusual number of tokens and tools should be looked at by somebody.

## How an AI Engineer uses this

Your assistant has been live for a month: 12,000 questions. Management asks: "What do people use it for?"

You take the stored embeddings of the questions, reduce them with UMAP to 10 dimensions, group with HDBSCAN (smallest group 40), and have the 31 groups named by a small LLM. Costs: 12 cents. Then you read 20 examples per group. That takes two hours, and it's the most valuable part.

What comes out of it:

- **Largest group, 14%:** "What's the canteen serving?" Nobody had expected that. You connect the menu.
- **A group with 9% thumbs down:** questions about the new travel policy. The document was missing in the index.
- **Two groups with the same meaning:** Hindi and English. The embeddings grouped by language.
- **18% noise:** individual questions that fit nowhere. That's normal.

From each group, you take 5 questions for the eval dataset. For the first time, it looks like reality, and not like what you'd imagined.

## Common mistakes

- Believing the groups without reading the examples.
- k-means without scaling.
- Interpreting distances in a t-SNE or UMAP picture.
- Grouping anew each month and comparing the numbers.
- Reducing to two dimensions and then grouping there.
- Groups by language or length, taken for topics.

## Interview questions with answers

**Question 1: You have 10,000 customer messages without labels. How do you find the topics?**

**Answer:** I compute embeddings, reduce them to about 10 dimensions, and group with HDBSCAN, because it finds the number itself and allows noise. An LLM suggests names from typical examples, with the option "mixed". Then I read samples from each group, merge or split, and check whether they were formed by language or length instead of by topic. If the categories are to be used permanently, I fix them and train a classifier, so that the numbers stay comparable.

**Why it matters:** A frequent practical question. Reading and the last step distinguish you.

**Real example:** The largest topic was one that nobody had on the list. It became the most used function.

**Follow-up:** How do you know that the groups are good? **Answer:** They're stable if I repeat it, people sort random examples in the same way, and somebody can act on them.

---

**Question 2: What does PCA do, and what for?**

**Answer:** It finds new axes along which the data vary most, sorted by importance, and leaves out the unimportant ones. That saves memory, speeds up and removes noise, for example before grouping or with vectors in a database. The price: some information is lost, and the new axes no longer have an obvious meaning. I look at how much variation is kept, and check with the actual task whether it suffers.

**Why it matters:** A basic term that also explains why shortened embeddings work.

**Real example:** From 1,536 to 256 dimensions, Hit@5 fell from 0.91 to 0.90, and the index became six times smaller.

**Follow-up:** What are Matryoshka embeddings? **Answer:** Models that are trained in such a way that the first dimensions already contain the most important things. You can simply cut them off, without PCA.

### More questions, short answers

1. **When does k-means fail?** With long or interlocking shapes, very different sizes, outliers.
2. **What does -1 mean with DBSCAN?** Noise, belongs to no group.
3. **What does the silhouette measure?** Closeness to one's own group compared with the next one.
4. **Can one measure distances in a UMAP picture?** Hardly. It's for looking at.

## Quick revision

- k-means: k given, round, everything belongs to something.
- HDBSCAN: finds the number, allows noise.
- Recipe: embed, reduce, group, name, **read**.
- Groups always appear, even in noise.
- Permanent categories: afterwards a classifier.

## Quick self-check

1. Your groups are "short questions" and "long questions". What went wrong?
2. Why does the LLM get the option "mixed"?
3. Marketing would like the numbers for the same topics every month. Your suggestion?

<details>
<summary>Answers</summary>

1. The vectors reflect length more than content. Normalise, clean, or take another embedding model.
2. Otherwise, it would invent a name for groups that don't belong together.
3. Group once, fix the topics, and then assign with a classifier.

</details>

## Resources

- [scikit-learn: clustering](https://scikit-learn.org/stable/modules/clustering.html): all methods with a comparison picture
- [BERTopic](https://maartengr.github.io/BERTopic/): the ready-made recipe for topics
- [How to use t-SNE effectively](https://distill.pub/2016/misread-tsne/): why the pictures can deceive

---

**Practise:** [the exercises for Topic 1](exercises/tasks.md) cover all the sub-topics of Machine learning foundations.

**Previous:** [4: Metrics and validation](04_ml_metrics.md) · **Next:** [6: Neural networks](../topic_02_deep_learning/06_neural_networks.md)

*Last checked: December 2026 · [What was tested](../../START_HERE.md#what-was-tested-and-what-wasnt) · [Report a mistake](https://github.com/bharadwajnadiminti/ai-journey/issues/new?title=Mistake%20in%2013_ml_and_deep_learning/topic_01_ml_foundations/05_unsupervised_learning.md)*
