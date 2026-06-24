import csv
from collections import Counter

VALID_LABELS = {"analysis", "hot_take", "reaction"}

errors = []
labels = []

with open("dataset.csv", newline="", encoding="utf-8") as f:
    reader = csv.DictReader(f)
    for i, row in enumerate(reader, start=2):  # start=2 because row 1 is header
        text = row.get("text", "").strip()
        label = row.get("label", "").strip().lower()

        if not text:
            errors.append(f"Row {i}: empty text")
        if label not in VALID_LABELS:
            errors.append(f"Row {i}: invalid label '{label}' (text: {text[:50]}...)")
        else:
            labels.append(label)

print(f"Total valid rows: {len(labels)}")
print(f"Distribution: {Counter(labels)}")
print(f"\nErrors found: {len(errors)}")
for e in errors:
    print(f"  {e}")