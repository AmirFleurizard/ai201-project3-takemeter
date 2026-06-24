# TakeMeter — planning.md

---

## Community

**Chosen community:** r/JujutsuKaisen — the primary Reddit community for the manga and anime series Jujutsu Kaisen.

**Why this community:** r/JujutsuKaisen has an active, text-heavy community with a wide range of discourse quality. Posts range from detailed power-scaling breakdowns with manga citations to one-line character slander to pure meme content. This variance makes it a strong fit for a classification task — the distinctions between post types are real and recognizable to community members, not invented for the sake of the project. The community is large enough to collect 200+ public posts and comments without exhausting recent content.

**Why these distinctions matter:** Regular participants in r/JujutsuKaisen actively distinguish between substantive discussion and low-effort hot takes. The community has an ongoing culture of calling out "fraud takes" — bold claims with no backing — versus genuinely argued positions. This social context makes the label taxonomy grounded in real community norms rather than externally imposed categories.

---

## Label Taxonomy

### `analysis`
**Definition:** A post that makes a structured argument about the story, characters, fights, or power scaling using specific evidence from the manga or anime. The reasoning is explicit — the post doesn't just state a conclusion, it shows why using at least one specific, verifiable reference (a chapter, scene, named technique, or demonstrated feat).

**Example 1:**
"Sukuna's technique requires him to have a host with exceptional cursed energy reserves — that's why he needed Yuji specifically. Any other vessel would've degraded within days based on what we saw in chapter 8."

**Example 2:**
"People are sleeping on Yuta post-timeskip. His output during the Sendai colony arc was consistently above what we saw from Gojo against Jogo — the feats are just less flashy."

---

### `hot_take`
**Definition:** A bold, confident opinion about characters, story quality, or power rankings stated without supporting argument or specific evidence. The post asserts a claim — often provocative — but does not reason through it. Character "fraud" accusations and ranking opinions with no textual grounding fall here.

**Example 1:**
"Gojo is the most overrated character in the series. The story got boring the second he became relevant."

**Example 2:**
"Nobara is a fraud and her fans are delusional. She contributed nothing to the actual plot."

---

### `reaction`
**Definition:** An immediate emotional response, hype post, meme, or fan art with little to no argumentative content. The post is expressing a feeling or sharing content rather than making a claim or argument. Includes image posts, short emotional responses to recent chapters or episodes, and meme formats.

**Example 1:**
"BRO THAT CHAPTER ENDING 😭😭 I AM NOT OKAY"

**Example 2:**
*[fan art of Sukuna with caption "my edit 🖤"]*

---

## Hard Edge Cases

### Edge case 1: Vague comparative opinions
**Post:** "Yuta is clearly stronger than Yuji at this point — his cursed energy output is just on another level."

**Why it's ambiguous:** This makes a comparative claim (analysis territory) but provides no specific evidence — no chapter, no scene, no named feat.

**Decision rule:** If a post provides at least one specific, verifiable piece of evidence from the manga or anime (a chapter number, a named technique, a specific scene or fight), label it `analysis`. If the reasoning is vague, general, or purely comparative with no textual grounding, label it `hot_take`. The post above → `hot_take`.

### Edge case 2: Memes with argumentative captions
**Post:** *[meme image]* + long caption arguing why a character is underrated with specific chapter references.

**Why it's ambiguous:** The image is reaction-style but the caption is analytical.

**Decision rule:** If the primary content is an image or meme format and the text adds no independent argument that could stand alone without the image, label it `reaction`. If the caption contains a complete, standalone analytical argument with evidence, label it `analysis` regardless of the image.

### Edge case 3: Hot takes that cite one piece of evidence
**Post:** "Nanami is overrated — he literally got one-shot by Mahito. One fight and he's done."

**Why it's ambiguous:** There's a cited event (the Mahito fight) but the reasoning is still thin and the framing is accusatory.

**Decision rule:** A single cherry-picked event used to support a pre-formed conclusion is still `hot_take`. `Analysis` requires the evidence to genuinely support the argument, not just decorate it. If removing the evidence wouldn't weaken the claim much, it's `hot_take`.

---

## Data Collection Plan

**Source:** r/JujutsuKaisen — posts and top-level comments from recent threads, discussion threads, and chapter reaction threads.

**Target distribution:**
- `analysis`: ~70 examples (35%)
- `hot_take`: ~80 examples (40%)
- `reaction`: ~60 examples (30% — slightly lower since many reaction posts are image-only and hard to use as text examples)

**Collection method:** Manual copy-paste into a CSV file with columns: `text`, `label`, `notes`. Image-only posts will be included as short text descriptions of the image content if no caption is present (e.g., "fan art post, no text caption").

**If a label is underrepresented:** If any label falls below 20% of the dataset after 200 examples, I will collect additional targeted examples for that label before annotating the full set. For `analysis` specifically, I will search pinned discussion threads and chapter breakdowns where longer-form posts are more common.

**CSV format:**
text,label,notes

"Sukuna's technique requires...",analysis,""

"Gojo is overrated...",hot_take,""

"BRO THAT ENDING 😭",reaction,""


---

## Evaluation Metrics

**Primary metric: per-class F1 score**
Accuracy alone is insufficient here because the dataset may have moderate class imbalance (hot_take likely dominates). A model that predicts `hot_take` for everything could achieve decent accuracy while being useless. F1 balances precision and recall for each class and reveals whether the model actually learned each boundary.

**Secondary metrics:**
- **Overall accuracy** — for direct baseline comparison
- **Confusion matrix** — to identify which specific label pairs the model confuses (e.g., does it conflate `hot_take` and `analysis`? Does it struggle with `reaction`?)
- **Per-class precision and recall** — to distinguish between a conservative model (high precision, low recall) and an over-eager one (high recall, low precision)

**Why F1 over accuracy:** If `hot_take` accounts for 40% of the test set, a model that always predicts `hot_take` achieves 40% accuracy — which sounds okay but is completely useless. F1 penalizes this behavior by requiring both precision and recall to be high.

---

## Definition of Success

**Minimum threshold for "good enough":**
- Fine-tuned model overall accuracy ≥ 65% on the test set
- Per-class F1 ≥ 0.55 for all three labels (no label completely ignored)
- Fine-tuned model meaningfully outperforms the zero-shot baseline (at least +10 percentage points on overall accuracy)

**What would make this genuinely useful:**
- Per-class F1 ≥ 0.70 for all three labels
- Confusion matrix showing no single off-diagonal cell dominates (no single pair of labels accounts for more than 40% of all errors)

**Why these thresholds:** A 3-class classifier guessing randomly achieves ~33% accuracy. The zero-shot baseline on subjective community-specific content is likely 50–60%. A fine-tuned model at 65%+ with balanced F1 scores demonstrates that training on labeled community data meaningfully improves performance on a task a general LLM handles imperfectly.

---

## AI Tool Plan

### Label stress-testing (before annotation)
I will give Claude my three label definitions and edge case decision rules and ask it to generate 10 posts that sit at the boundary between `hot_take` and `analysis` — the hardest pair to distinguish. If it produces posts I can't classify cleanly using my decision rules, I will tighten the definitions before annotating 200 examples. This is the most important pre-annotation check.

### Annotation assistance (during data collection)
I will use Groq's llama-3.3-70b-versatile to pre-label batches of 20–30 examples at a time by providing my label definitions and asking it to assign one label per post. I will review and correct every pre-assigned label myself — I will not accept AI labels without reading each post. I will track which examples were pre-labeled in the `notes` column of my CSV so I can disclose this in my AI usage section.

### Failure analysis (after fine-tuning)
After collecting my wrong predictions from the notebook, I will paste them into Claude and ask it to identify common patterns — are errors concentrated in short posts? Posts with sarcasm? A specific label pair? I will then re-read those examples myself to verify or correct whatever patterns the AI identifies before including them in my evaluation report.

---

## Architecture / Workflow
Community Choice (r/JujutsuKaisen)

│

▼

Label Design (analysis / hot_take / reaction)

│

▼

Data Collection (200+ posts/comments → CSV)

│

▼

Annotation (label each example, document hard cases)

│

├──────────────────────────────────┐

▼                                  ▼

Zero-Shot Baseline                  Fine-Tuning Pipeline

(Groq llama-3.3-70b)               (distilbert-base-uncased)

(Section 5 of notebook)            (Sections 3-4 of notebook)

│                                  │

└──────────────┬───────────────────┘

▼

Evaluation Report

(accuracy, F1, confusion matrix,

wrong prediction analysis,

baseline vs. fine-tuned comparison)

