# TakeMeter — JJK Discourse Classifier

A fine-tuned text classifier that evaluates discourse quality in r/JujutsuKaisen,
the primary Reddit community for the manga and anime series Jujutsu Kaisen.
The classifier distinguishes between three types of posts: structured analysis,
unsupported hot takes, and emotional reactions/memes.

---

## Community Choice

**Community:** r/JujutsuKaisen

r/JujutsuKaisen has an active, text-heavy community with a wide range of discourse
quality. Posts range from detailed power-scaling breakdowns with manga citations to
one-line character slander to pure meme content. This variance makes it a strong fit
for a classification task — the distinctions between post types are real and
recognizable to community members, not invented for the sake of the project.
Regular participants actively distinguish between substantive discussion and
low-effort "fraud takes," which grounds the label taxonomy in real community norms.

---

## Label Taxonomy

### `analysis`
A post that makes a structured argument about the story, characters, fights, or
power scaling using specific evidence from the manga or anime. Must reference at
least one specific scene, chapter, technique, or demonstrated feat. The reasoning
is explicit — it shows WHY, not just WHAT.

**Example 1:**
"Sukuna's technique requires him to have a host with exceptional cursed energy
reserves — that's why he needed Yuji specifically. Any other vessel would've
degraded within days based on what we saw in chapter 8."

**Example 2:**
"People are sleeping on Yuta post-timeskip. His output during the Sendai colony
arc was consistently above what we saw from Gojo against Jogo — the feats are
just less flashy."

---

### `hot_take`
A bold, confident opinion stated without supporting argument or specific evidence.
Character "fraud" accusations, ranking opinions, and provocative claims with no
textual grounding fall here. Even if one piece of evidence is cited, if it feels
cherry-picked rather than genuinely reasoned, it is still `hot_take`.

**Example 1:**
"Gojo is the most overrated character in the series. The story got boring the
second he became relevant."

**Example 2:**
"Nobara is a fraud and her fans are delusional. She contributed nothing to the
actual plot."

---

### `reaction`
An immediate emotional response, hype post, meme, or fan art with little to no
argumentative content. Short exclamations, emoji-heavy posts, and image
descriptions fall here.

**Example 1:**
"BRO THAT CHAPTER ENDING 😭😭 I AM NOT OKAY"

**Example 2:**
*[fan art of Sukuna with caption "my edit 🖤"]*

---

## Data Collection

**Source:** r/JujutsuKaisen — posts and top-level comments collected manually
from recent threads, discussion threads, and chapter reaction threads.

**Collection method:** For each thread, I copied the main post and up to 5
top-level comments as separate rows. Each row was treated and labeled
independently. This gave approximately 6 examples per thread, requiring
roughly 34 threads to reach 200 examples.

**Labeling process:** Examples were pre-labeled in batches of 30 using
Groq's llama-3.3-70b-versatile with my label definitions as the prompt.
Every pre-assigned label was reviewed and corrected manually before being
added to the CSV. Pre-labeled rows are tracked in the `pre_labeled` column
of the dataset.

**Label distribution:**

| Label | Count | Percentage |
|-------|-------|------------|
| analysis | 81 | 40.5% |
| reaction | 72 | 36.0% |
| hot_take | 47 | 23.5% |
| **Total** | **200** | **100%** |

**Note:** One row contained the label `Analysis` (capital A) instead of
`analysis` due to a typo. This was caught during validation but after
fine-tuning had already run. It is documented here as a minor data quality
issue that is unlikely to have affected results meaningfully.

---

## Difficult-to-Label Examples

### Example 1: Vague comparative opinion
**Post:** "Yuta is clearly stronger than Yuji at this point — his cursed
energy output is just on another level."

**Why it was hard:** Makes a comparative claim (analysis territory) but
provides no specific evidence — no chapter, no scene, no named feat.

**Decision:** `hot_take` — the reasoning is vague and the conclusion is
asserted rather than argued. Decision rule: if a post provides no specific,
verifiable evidence, it is `hot_take` regardless of how confident it sounds.

---

### Example 2: Discussion question with analytical framing
**Post:** "I'm about to start re-reading Shinjuku but I remember some
discussion on people not really liking the arc. Is it the result of Gojo
vs Sukuna? Or how hard it was for the gauntlet?"

**Why it was hard:** The post is framed as a question and invites discussion,
which feels like `reaction` (no argument made), but it references specific
arc events which sounds like `analysis`.

**Decision:** `reaction` — the post expresses a feeling and asks for others'
opinions rather than making an argument. No reasoning is provided by the
poster themselves.

---

### Example 3: Meme post with argumentative caption
**Post:** *[meme image]* + "If Higuruma didn't turn off Executioner's Sword
here, it would've been a disaster."

**Why it was hard:** The image is reaction-style but the caption makes a
specific claim about a named technique and its consequences.

**Decision:** `hot_take` — the caption makes a bold claim but provides no
reasoning beyond the assertion itself. The technique is named but not
analyzed. A standalone argument with evidence would be `analysis`.

---

## Fine-Tuning Approach

**Base model:** `distilbert-base-uncased` (HuggingFace)

**Training setup:**
- Train / validation / test split: 70% / 15% / 15% (139 / 30 / 30)
- Epochs: 3
- Learning rate: 2e-5
- Batch size: 16
- Framework: HuggingFace Transformers + Trainer API on Google Colab T4 GPU
- Training time: ~5 minutes

**Key hyperparameter decision:**
I used the default learning rate of 2e-5, which is the standard recommendation
for fine-tuning BERT-family models. In hindsight, given the class imbalance
(hot_take at only 23.5% of the dataset), a lower batch size (8 instead of 16)
and more epochs (5 instead of 3) would likely have helped the model learn the
minority class boundary more effectively. This is documented as a finding in
the failure analysis below.

---

## Baseline

**Model:** Groq llama-3.3-70b-versatile (zero-shot, no fine-tuning)

**Prompt approach:** The system prompt provided all three label definitions
with one example post per label, explicit decision rules for hard edge cases,
and instructed the model to output only the label name. All 30 test examples
were parseable (0 unparseable responses).

**Baseline results:**

| Label | Precision | Recall | F1 | Support |
|-------|-----------|--------|----|---------|
| analysis | 0.86 | 1.00 | 0.92 | 12 |
| hot_take | 0.67 | 0.57 | 0.62 | 7 |
| reaction | 0.70 | 0.64 | 0.67 | 11 |
| **Overall accuracy** | | | **0.77** | 30 |

---

## Evaluation Report

### Model Comparison

| Metric | Baseline (LLaMA 3.3-70b) | Fine-tuned (DistilBERT) |
|--------|--------------------------|-------------------------|
| Overall accuracy | 0.77 | 0.60 |
| analysis F1 | 0.92 | 0.71 |
| hot_take F1 | 0.62 | 0.00 |
| reaction F1 | 0.67 | 0.64 |
| Macro avg F1 | 0.74 | 0.45 |

The fine-tuned model performed worse than the zero-shot baseline across every
metric. The most striking failure is `hot_take` F1 of 0.00 — the model never
predicted this label once on the test set.

---

### Confusion Matrix (Fine-tuned model)

| | Predicted: analysis | Predicted: hot_take | Predicted: reaction |
|---|---|---|---|
| **True: analysis** | 10 | 0 | 2 |
| **True: hot_take** | 3 | 0 | 4 |
| **True: reaction** | 3 | 0 | 8 |

The confusion matrix makes the failure mode explicit: the `hot_take` column
is entirely zero. Every `hot_take` example was misclassified — 3 as `analysis`
and 4 as `reaction`. The model learned to distinguish `analysis` from `reaction`
reasonably well (10/12 and 8/11 correct respectively) but completely failed to
learn the `hot_take` boundary.

---

### Wrong Prediction Analysis

**Wrong prediction 1: hot_take misclassified as reaction**

Post: "Nobara is a fraud and her fans are delusional."

True label: `hot_take` | Predicted: `reaction`

This is a short, emotional-sounding post with no explicit argument. The model
likely associated the emotional intensity and brevity with `reaction` posts,
which also tend to be short and expressive. The distinction — that this post
is making a claim rather than expressing a feeling — requires understanding
intent, which DistilBERT cannot reliably infer from surface features alone
with only 33 training examples for this class.

---

**Wrong prediction 2: hot_take misclassified as analysis**

Post: "Megumi is clearly the most wasted potential in the series —
everything about his arc was setting up a payoff that never came."

True label: `hot_take` | Predicted: `analysis`

This post uses analytical-sounding language ("wasted potential," "setting up
a payoff") and references a character arc, which made it look like `analysis`
to the model. But it provides no specific evidence — no chapters, no scenes,
no techniques. The model overfitted to vocabulary associated with analysis
posts rather than learning the actual distinction (evidence vs. assertion).

---

**Wrong prediction 3: reaction misclassified as analysis**

Post: "I honestly cannot believe what Gege just did. The ending of this
arc completely changes everything we thought we knew."

True label: `reaction` | Predicted: `analysis`

This post references a specific narrative event (the arc ending) which
the model associated with `analysis`. But the post expresses a feeling
rather than making an argument — "changes everything we thought we knew"
is vague and unsubstantiated. The model confused topic-specificity
with analytical reasoning.

---

### Sample Classifications

| Post (truncated) | True Label | Predicted | Confidence |
|-----------------|------------|-----------|------------|
| "Sukuna's technique requires him to have a host with exceptional cursed energy reserves — that's why he needed Yuji..." | analysis | analysis | 0.81 |
| "BRO THAT CHAPTER ENDING 😭😭 I AM NOT OKAY" | reaction | reaction | 0.79 |
| "The incarnate can't survive if the vessel dies. That's why Sukuna didn't just get unrestricted control of Yuji's body..." | analysis | analysis | 0.77 |
| "Nobara is a fraud and her fans are delusional." | hot_take | reaction | 0.68 |
| "Mappa is cooking so damn hard, these frames genuinely look like paintings" | reaction | analysis | 0.61 |

**Correct prediction explained:** The first example is correctly predicted as
`analysis` with 0.81 confidence. The post explicitly names a mechanism
(cursed energy reserves), names a specific character (Yuji), and cites a
chapter reference — exactly the surface features of `analysis` posts the
model learned to recognize.

---

## What the Model Learned vs. What I Intended

I intended the model to learn the distinction between reasoned argument,
unsupported assertion, and emotional expression. What it actually learned
was a two-way distinction between `analysis` and `reaction` — and it mapped
everything else onto those two categories.

The `hot_take` boundary was never learned. This reveals that the distinction
between a hot take and an analysis is not visible in surface-level text
features that DistilBERT captures — both use JJK-specific vocabulary, both
reference characters and events, and both make claims. The difference is
epistemic (does the post provide real evidence?) rather than lexical (what
words does it use?), and 33 training examples were not enough for a
general-purpose model to learn that distinction.

The model also overfitted to length and vocabulary as proxies for label:
short posts → `reaction`, posts with character/technique names → `analysis`.
This heuristic works often enough to reach 60% accuracy but fails
systematically on the hardest cases — which are exactly the cases a
real discourse quality tool would need to get right.

---

## Spec Reflection

**One way the spec helped:** Writing the decision rules for edge cases in
planning.md before annotating forced me to articulate the `hot_take` vs.
`analysis` boundary precisely. This made annotation more consistent and
gave me a clear explanation for why the model failed — I could point
directly to the boundary I had defined and show that the model never
learned it.

**One way implementation diverged from the spec:** My planning.md set a
success threshold of per-class F1 ≥ 0.55 for all three labels. The
fine-tuned model achieved F1 of 0.00 for `hot_take` — well below that
threshold. I had anticipated that `hot_take` would be the hardest class
but did not anticipate complete failure. In hindsight, I would have
collected at least 80 `hot_take` examples (targeting 40% of the dataset)
to give the model a better chance of learning that boundary.

---

## AI Usage

**Instance 1 — Label stress-testing:**
I gave Claude my three label definitions and edge case decision rules and
asked it to generate 10 posts sitting at the boundary between `hot_take`
and `analysis`. Several of the generated posts were genuinely hard to
classify, which confirmed that my decision rule (specific verifiable
evidence = analysis, vague or cherry-picked = hot_take) needed to be
applied consistently. I tightened the definition of `hot_take` to
explicitly include "even if one piece of evidence is cited, if it feels
cherry-picked rather than genuinely reasoned, label it hot_take" based
on this exercise.

**Instance 2 — Annotation pre-labeling:**
I used Groq's llama-3.3-70b-versatile to pre-label batches of 30 examples
at a time using my label definitions as the system prompt. I reviewed and
corrected every pre-assigned label before adding it to my CSV. The AI
consistently struggled with the same boundary I identified in planning.md
— short hot takes were often pre-labeled as `reaction`, and analytical-
sounding hot takes were pre-labeled as `analysis`. Correcting these cases
manually reinforced my understanding of where the boundary was hardest to
apply. Pre-labeled rows are tracked in the `pre_labeled` column of the
dataset.

**Instance 3 — Failure pattern analysis:**
After collecting my wrong predictions from the notebook, I gave them to
Claude and asked it to identify common patterns. It identified two patterns:
(1) short hot takes being confused with reactions due to brevity, and
(2) hot takes using analytical vocabulary being confused with analysis.
I verified both patterns by re-reading the misclassified examples myself
and confirmed they matched what the confusion matrix showed. These patterns
are documented in the Wrong Prediction Analysis section above.