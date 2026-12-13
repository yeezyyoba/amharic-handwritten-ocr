"""Character coverage and writer-split check for the Fidel and AHL-D 29K labels.

Produces the counts in Table 2.2 of Chapter 2 and checks whether the official
Fidel test file and the official AHL-D 29K splits share writers with training
(Sections 2.5.2 and 2.5.3). Only the label text and writer
columns are read, not the images.

Usage:
    python ml/src/char_coverage.py
"""

import collections
import unicodedata

import pandas as pd
from datasets import load_dataset
from huggingface_hub import hf_hub_download


def char_class(ch):
    o = ord(ch)
    if ch.isspace():
        return "space"
    if 0x1369 <= o <= 0x137C:
        return "ethiopic numeral"
    if 0x1360 <= o <= 0x1368:
        return "ethiopic punctuation"
    if 0x1200 <= o <= 0x135A:
        return "ethiopic syllable"
    if ch.isdigit():
        return "latin digit"
    if o == 0xFEFF:
        return "byte-order mark"
    return "other symbol"


def is_labialized(ch):
    """Syllables whose Unicode name ends in a -WA/-WI/-WAA/-WEE/-WE form (e.g. LWA, QWAA)."""
    name = unicodedata.name(ch, "").replace("ETHIOPIC SYLLABLE ", "")
    if not name or name.startswith(("W", "GLOTTAL", "PHARYNGEAL")):
        return False
    return name.endswith(("WA", "WI", "WAA", "WEE", "WE"))


# The 34 base consonants used for Amharic; their seven orders give the 238 core syllables.
BASES = "ሀለሐመሠረሰሸቀበቨተቸኀነኘአከኸወዐዘዠየደጀገጠጨጰጸፀፈፐ"
CORE = {chr(ord(b) + k) for b in BASES for k in range(7)}


def report(name, texts):
    counts = collections.Counter(ch for t in texts for ch in t)
    by_class = collections.defaultdict(dict)
    for ch, n in counts.items():
        by_class[char_class(ch)][ch] = n
    print(f"\n=== {name}: {len(texts)} lines, {len(counts)} distinct characters")
    for cls, chars in sorted(by_class.items()):
        print(f"{cls:22s} distinct {len(chars):4d}  occurrences {sum(chars.values()):9,d}")
    lab = {c: n for c, n in by_class["ethiopic syllable"].items() if is_labialized(c)}
    print(f"{'labialized (subset)':22s} distinct {len(lab):4d}  occurrences {sum(lab.values()):9,d}")
    present = CORE & set(counts)
    print(f"core syllables present: {len(present)} of {len(CORE)}; missing: {''.join(sorted(CORE - present))}")
    lengths = [len(t.strip()) for t in texts]
    print(f"longest line {max(lengths)}, mean {sum(lengths) / len(lengths):.1f}, "
          f"lines > 100 chars {sum(l > 100 for l in lengths)}")
    print(f"lines with double spaces {sum('  ' in t for t in texts)}, "
          f"with line breaks {sum(chr(10) in t for t in texts)}, "
          f"with byte-order marks {sum(chr(0xFEFF) in t for t in texts)}")
    return set(by_class["ethiopic syllable"])


def main():
    # Fidel: same filter as ml/src/data_prep.py (training label file, handwritten, non-empty text)
    path = hf_hub_download("upanzi/fidel-dataset", "train_labels.csv", repo_type="dataset")
    df = pd.read_csv(path)
    df["line_text"] = df["line_text"].fillna("").astype(str)
    fidel = df[(df["type"] == "handwritten") & (df["line_text"].str.strip() != "")]
    fidel_syl = report("Fidel handwritten (training file)", fidel["line_text"].tolist())

    # Fidel test file: line count and writer overlap with the training file
    tpath = hf_hub_download("upanzi/fidel-dataset", "test_labels.csv", repo_type="dataset")
    tdf = pd.read_csv(tpath)
    tdf["line_text"] = tdf["line_text"].fillna("").astype(str)
    ftest = tdf[(tdf["type"] == "handwritten") & (tdf["line_text"].str.strip() != "")]
    train_w = set(fidel["writer"].dropna().astype(str))
    test_w = set(ftest["writer"].dropna().astype(str))
    shared = train_w & test_w
    print(f"\n=== Fidel test file: {len(ftest)} handwritten lines, {len(test_w)} writers")
    print(f"training-file writers: {len(train_w)}; writers in both files: {len(shared)}")
    print(f"test lines written by writers also in training: "
          f"{ftest['writer'].astype(str).isin(shared).sum()}")
    print(f"handwritten lines with no writer number: training {fidel['writer'].isna().sum()}, "
          f"test {ftest['writer'].isna().sum()}")

    # AHL-D 29K: text and writer columns of all three official splits
    ahld = load_dataset("misiker/AHLD-29k", columns=["text", "writer_id"])
    texts = [t for split in ahld.values() for t in split["text"]]
    ahld_syl = report("AHL-D 29K (all splits)", texts)

    print(f"\nSyllables only in AHL-D 29K: {len(ahld_syl - fidel_syl)}; "
          f"only in Fidel: {len(fidel_syl - ahld_syl)}")

    writers = {name: set(split["writer_id"]) for name, split in ahld.items()}
    print("\nAHL-D 29K writers per split:", {k: len(v) for k, v in writers.items()})
    for a in writers:
        for b in writers:
            if a < b:
                print(f"writers shared by {a} and {b}: {len(writers[a] & writers[b])}")


if __name__ == "__main__":
    main()
