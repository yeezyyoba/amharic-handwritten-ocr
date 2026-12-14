"""
htr_common.py - shared code for the CoSc4511 technical report:
"A Comparative Evaluation of CRNN+CTC and Transformer-Based (TrOCR) Models
for Handwritten Amharic Text Recognition".

EVERY RUN CONFIGURATION USES THE SAME COPY OF THIS FILE. Do not edit it per run:
the data splits, vocabulary, preprocessing, augmentation and metrics must be
identical for all four run configurations, otherwise the results cannot be combined.

Run configurations (also in TEAM below):
    fidel_s42   -> Fidel handwritten, seed 42   (+ merge of all results)
    fidel_s123  -> Fidel handwritten, seed 123  (+ low-data and decoding ablations on Fidel)
    ahld_s42    -> AHL-D 29K,         seed 42   (+ exploratory data analysis of both datasets)
    ahld_s123   -> AHL-D 29K,         seed 123  (+ low-data and decoding ablations on AHL-D)
"""

import os, sys, io, re, json, math, time, glob, shutil, zipfile, hashlib, random
import unicodedata, subprocess, warnings
from collections import Counter

import numpy as np
import pandas as pd
from PIL import Image, ImageFilter, ImageOps, ImageEnhance

VERSION = "1.0"

# ----------------------------------------------------------------------------
# Team / project constants
# ----------------------------------------------------------------------------
TEAM = {
    "fidel_s42":  {"dataset": "fidel", "seed": 42,  "extra": "merge"},
    "fidel_s123": {"dataset": "fidel", "seed": 123, "extra": "ablation"},
    "ahld_s42":   {"dataset": "ahld",  "seed": 42,  "extra": "eda"},
    "ahld_s123":  {"dataset": "ahld",  "seed": 123, "extra": "ablation"},
}
OTHER = {"fidel": "ahld", "ahld": "fidel"}
DATASET_NAMES = {"fidel": "Fidel (handwritten)", "ahld": "AHL-D 29K"}
FIDEL_REPO = "upanzi/fidel-dataset"
AHLD_REPO = "misiker/AHLD-29k"
TROCR_BASE = "microsoft/trocr-small-handwritten"

SPLIT_SALT = "cosc4511-amharic-htr-2026"   # fixed: makes splits identical for everybody
FIDEL_VAL_FRACTION = 0.12                  # writers moved from Fidel train -> val
AHLD_SPLIT = (0.80, 0.10, 0.10)            # used only if AHL-D has no official splits

BASE_HEIGHT = 128          # shared preprocessing: every line is stored at height 128
BASE_MAX_WIDTH = 2048
MAX_LABEL_CHARS = 256

# One equal, documented training budget for BOTH models (Section 4.7 of the report)
CRNN_CFG = dict(height=64, max_width=1600, batch_size=32, lr=1e-3, weight_decay=1e-4,
                max_epochs=50, patience=6, warmup_steps=500, hidden=256, lstm_layers=2,
                dropout=0.2, budget_hours=3.0, num_workers=2, augment=True)
TROCR_CFG = dict(wide_size=(128, 1024), square_size=(384, 384), batch_size=16, grad_accum=2,
                 encoder_lr=5e-5, decoder_lr=1e-4, weight_decay=1e-2, max_epochs=20, patience=4,
                 warmup_steps=1000, val_subset=800, budget_hours=3.0, num_workers=2,
                 augment=True, max_new_tokens=MAX_LABEL_CHARS + 2)

# Colours used in every figure (validated categorical palette, fixed order)
COLORS = {"crnn": "#257de0", "trocr": "#f47230", "fidel": "#00b894", "ahld": "#f2a600",
          "sub": "#6a4ce2", "del": "#ee7fac", "ins": "#008a17", "grey": "#9a9a9a"}
MODEL_LABEL = {"crnn": "CRNN+CTC", "trocr": "TrOCR"}

FAKE = os.environ.get("HTR_FAKE_DATA") == "1"   # local testing only


# ----------------------------------------------------------------------------
# Environment, Drive and folders
# ----------------------------------------------------------------------------
def in_colab():
    try:
        import google.colab  # noqa: F401
        return True
    except ImportError:
        return False


def mount_drive():
    """Mount Google Drive at /content/drive (Colab asks you to sign in)."""
    if os.environ.get("HTR_LOCAL_ROOT"):
        return os.environ["HTR_LOCAL_ROOT"]
    if in_colab():
        from google.colab import drive
        if not os.path.isdir("/content/drive/MyDrive"):
            drive.mount("/content/drive")
        return "/content/drive/MyDrive"
    raise RuntimeError("Not in Colab. Set HTR_LOCAL_ROOT to run locally.")


class Paths:
    """All folders of one person.  Everything lives in My Drive/AmharicHTR_<Name>/"""

    def __init__(self, person):
        if person not in TEAM:
            raise ValueError(f"PERSON must be one of {list(TEAM)} (got {person!r})")
        self.person = person
        self.drive = mount_drive()
        self.root = os.path.join(self.drive, f"AmharicHTR_{person}")
        self.code = os.path.join(self.root, "code")
        self.cache = os.path.join(self.root, "cache")            # NOT submitted (big, rebuildable)
        self.splits = os.path.join(self.root, "splits")
        self.checkpoints = os.path.join(self.root, "checkpoints")  # last.pt NOT submitted, best.pt is
        self.results = os.path.join(self.root, "results")
        self.figures = os.path.join(self.root, "figures")
        self.logs = os.path.join(self.root, "logs")
        self.received = os.path.join(self.root, "received")      # merge pack only
        self.final = os.path.join(self.root, "final")            # merge pack only
        self.local = os.environ.get("HTR_LOCAL_WORK", "/content/htr_work")
        self.dataset = TEAM[person]["dataset"]
        self.other = OTHER[self.dataset]
        self.seed = TEAM[person]["seed"]
        self.extra = TEAM[person]["extra"]

    def makedirs(self):
        for d in [self.cache, self.splits, self.checkpoints, self.results, self.figures,
                  self.logs, self.local]:
            os.makedirs(d, exist_ok=True)
        if self.extra == "merge":
            os.makedirs(self.received, exist_ok=True)
            os.makedirs(self.final, exist_ok=True)

    def fig(self, name):
        return os.path.join(self.figures, f"{self.person}_{name}.png")


def setup(person, quiet=False):
    """Call at the top of every notebook. Mounts Drive, checks the folder, seeds, reports GPU."""
    P = Paths(person)
    if not os.path.isfile(os.path.join(P.code, "htr_common.py")):
        raise FileNotFoundError(
            f"Could not find {P.code}/htr_common.py.\n"
            f"Upload the whole folder 'AmharicHTR_{person}' (from your zip) to the TOP of My Drive.")
    P.makedirs()
    set_seed(P.seed)
    if not quiet:
        print(f"Run config  : {person}")
        print(f"Dataset     : {DATASET_NAMES[P.dataset]}   (cross-dataset test on {DATASET_NAMES[P.other]})")
        print(f"Seed        : {P.seed}")
        print(f"Drive folder: {P.root}")
        print(f"GPU         : {gpu_name()}")
        print(f"htr_common  : v{VERSION}")
    return P


def gpu_name():
    try:
        import torch
        if torch.cuda.is_available():
            return torch.cuda.get_device_name(0)
    except Exception:
        pass
    return "NONE (Runtime > Change runtime type > T4 GPU)"


def require_gpu():
    import torch
    if not torch.cuda.is_available() and not FAKE:
        raise RuntimeError("No GPU. In Colab: Runtime > Change runtime type > T4 GPU, then run again.")


def set_seed(seed):
    random.seed(seed)
    np.random.seed(seed)
    try:
        import torch
        torch.manual_seed(seed)
        torch.cuda.manual_seed_all(seed)
    except Exception:
        pass


def hf_token():
    """Optional Hugging Face token from Colab secrets (key name HF_TOKEN)."""
    tok = os.environ.get("HF_TOKEN")
    if tok:
        return tok
    if in_colab():
        try:
            from google.colab import userdata
            return userdata.get("HF_TOKEN")
        except Exception:
            return None
    return None


def save_json(obj, path):
    tmp = path + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(obj, f, ensure_ascii=False, indent=2, default=_json_default)
    os.replace(tmp, path)


def _json_default(o):
    if isinstance(o, (np.integer,)):
        return int(o)
    if isinstance(o, (np.floating,)):
        return float(o)
    return str(o)


def load_json(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


# ----------------------------------------------------------------------------
# Amharic font for matplotlib (otherwise Fidel characters show as boxes)
# ----------------------------------------------------------------------------
_FONT_READY = None


def setup_plotting():
    """Installs an Ethiopic font (Abyssinica SIL / Noto) and sets a clean matplotlib style."""
    global _FONT_READY
    import matplotlib
    import matplotlib.pyplot as plt
    from matplotlib import font_manager
    if _FONT_READY is None:
        cands = _find_ethiopic_fonts()
        if not cands and in_colab():
            subprocess.run("apt-get -qq install -y fonts-sil-abyssinica fonts-noto-core > /dev/null 2>&1",
                           shell=True)
            cands = _find_ethiopic_fonts()
        _FONT_READY = []
        for path in cands:
            try:
                font_manager.fontManager.addfont(path)
                _FONT_READY.append(font_manager.FontProperties(fname=path).get_name())
            except Exception:
                pass
        if not _FONT_READY:
            print("WARNING: no Ethiopic font found - Amharic text in figures may show as boxes.")
    plt.rcParams.update({
        "font.family": ["DejaVu Sans"] + _FONT_READY,
        "figure.dpi": 110, "savefig.dpi": 200, "savefig.bbox": "tight",
        "axes.spines.top": False, "axes.spines.right": False,
        "axes.edgecolor": "#888888", "axes.labelcolor": "#333333",
        "xtick.color": "#555555", "ytick.color": "#555555",
        "axes.grid": True, "grid.color": "#e6e6e6", "grid.linewidth": 0.8,
        "axes.titleweight": "bold", "axes.titlesize": 11, "legend.frameon": False,
        "lines.linewidth": 2, "font.size": 10, "axes.labelsize": 10, "axes.titlesize": 12,
        "legend.fontsize": 9, "figure.facecolor": "white", "axes.facecolor": "white",
        "axes.axisbelow": True, "axes.titlepad": 10,
    })
    return plt


def _find_ethiopic_fonts():
    pats = ["/usr/share/fonts/**/Abyssinica*.ttf", "/usr/share/fonts/**/NotoSansEthiopic*.ttf",
            "/usr/share/fonts/**/NotoSerifEthiopic*.ttf"]
    out = []
    for p in pats:
        out += glob.glob(p, recursive=True)
    return out[:2]


def savefig(fig, path, show=True):
    fig.savefig(path)
    print("saved figure ->", path)
    if show:
        import matplotlib.pyplot as plt
        plt.show()
    else:
        import matplotlib.pyplot as plt
        plt.close(fig)


# ----------------------------------------------------------------------------
# Text: normalisation, vocabulary, Fidel structure
# ----------------------------------------------------------------------------
_ZW = dict.fromkeys(map(ord, "​‌‍﻿­"), None)


def normalize_text(s):
    """Same text normalisation for both models: Unicode NFC, remove zero-width chars,
    collapse whitespace. Homophone characters are NOT merged here (see homophone_normalize)."""
    if s is None or (isinstance(s, float) and math.isnan(s)):
        return ""
    s = unicodedata.normalize("NFC", str(s)).translate(_ZW)
    return re.sub(r"\s+", " ", s).strip()


# Homophone families (same sound, different letter). Each row has 8 code points (7 orders + labialised).
_HOMOPHONE_ROWS = {0x1210: 0x1200, 0x1280: 0x1200, 0x1220: 0x1230, 0x12D0: 0x12A0, 0x1340: 0x1338}


def homophone_normalize(s):
    """Map homophone letters to one representative (ሐ,ኀ->ሀ  ሠ->ሰ  ዐ->አ  ፀ->ጸ). Used ONLY as an
    extra evaluation view, never for training."""
    out = []
    for ch in s:
        cp = ord(ch)
        base = cp - (cp - 0x1200) % 8 if 0x1200 <= cp < 0x1380 else None
        if base in _HOMOPHONE_ROWS:
            out.append(chr(_HOMOPHONE_ROWS[base] + (cp - base)))
        else:
            out.append(ch)
    return "".join(out)


def is_fidel(ch):
    return 0x1200 <= ord(ch) < 0x1380 and ord(ch) < 0x1360


def fidel_family(ch):
    """Consonant family (row of the Fidel table) of an Ethiopic syllable, else None."""
    cp = ord(ch)
    return (cp - 0x1200) // 8 if 0x1200 <= cp < 0x1360 else None


def fidel_order(ch):
    """Vowel order 1..8 (1=ä, 2=u, 3=i, 4=a, 5=e, 6=ə/none, 7=o, 8=wa) of a syllable, else None."""
    cp = ord(ch)
    return (cp - 0x1200) % 8 + 1 if 0x1200 <= cp < 0x1360 else None


def substitution_type(ref_ch, hyp_ch):
    """Classify a substituted character - the Amharic-specific part of the error analysis."""
    if homophone_normalize(ref_ch) == homophone_normalize(hyp_ch):
        return "homophone letter"
    fr, fh = fidel_family(ref_ch), fidel_family(hyp_ch)
    if fr is not None and fh is not None:
        if fr == fh:
            return "same consonant, wrong vowel order"
        if fidel_order(ref_ch) == fidel_order(hyp_ch):
            return "same vowel order, wrong consonant"
        return "different consonant and order"
    if ref_ch == " " or hyp_ch == " ":
        return "space"
    return "punctuation / digit / other"


class Charset:
    """Fixed character vocabulary shared by both models. It is built from Unicode ranges,
    not from data, so it is identical for everybody and covers both datasets."""

    def __init__(self):
        cps = list(range(0x1200, 0x1380)) + list(range(0x1380, 0x13A0)) + list(range(0x2D80, 0x2DE0))
        chars = [chr(c) for c in cps] + [chr(c) for c in range(0x20, 0x7F)] + list("«»“”‘’–—…")
        seen, self.chars = set(), []
        for c in chars:
            if c not in seen:
                seen.add(c)
                self.chars.append(c)
        # CTC ids: 0 = blank, 1 = <unk>, 2.. = characters
        self.ctc_index = {c: i + 2 for i, c in enumerate(self.chars)}
        self.ctc_size = len(self.chars) + 2
        # TrOCR ids (kept compatible with the original TrOCR special ids): 0=<s> 1=<pad> 2=</s> 3=<unk>
        self.BOS, self.PAD, self.EOS, self.UNK = 0, 1, 2, 3
        self.s2s_index = {c: i + 4 for i, c in enumerate(self.chars)}
        self.s2s_size = len(self.chars) + 4

    def encode_ctc(self, text):
        return [self.ctc_index.get(c, 1) for c in text]

    def decode_ctc_greedy(self, ids):
        out, prev = [], 0
        for i in ids:
            if i != prev and i != 0:
                out.append(self.chars[i - 2] if i >= 2 else "�")
            prev = i
        return "".join(out)

    def encode_s2s(self, text):
        return [self.s2s_index.get(c, self.UNK) for c in text] + [self.EOS]

    def decode_s2s(self, ids):
        out = []
        for i in ids:
            i = int(i)
            if i == self.EOS:
                break
            if i in (self.BOS, self.PAD):
                continue
            out.append(self.chars[i - 4] if i >= 4 else "�")
        return "".join(out)

    def oov(self, text):
        return [c for c in text if c not in self.ctc_index]


CHARSET = Charset()


# ----------------------------------------------------------------------------
# Metrics (CER / WER based on edit distance)
# ----------------------------------------------------------------------------
try:
    from rapidfuzz.distance import Levenshtein as _Lev
except Exception:  # pragma: no cover
    _Lev = None


def edit_distance(a, b):
    if _Lev is not None:
        return _Lev.distance(a, b)
    a, b = list(a), list(b)
    prev = list(range(len(b) + 1))
    for i, x in enumerate(a, 1):
        cur = [i]
        for j, y in enumerate(b, 1):
            cur.append(min(prev[j] + 1, cur[j - 1] + 1, prev[j - 1] + (x != y)))
        prev = cur
    return prev[-1]


def editops(ref, hyp):
    """List of (op, ref_char, hyp_char) with op in {'sub','del','ins'}."""
    if _Lev is not None:
        out = []
        for op in _Lev.editops(ref, hyp):
            if op.tag == "replace":
                out.append(("sub", ref[op.src_pos], hyp[op.dest_pos]))
            elif op.tag == "delete":
                out.append(("del", ref[op.src_pos], ""))
            elif op.tag == "insert":
                out.append(("ins", "", hyp[op.dest_pos]))
        return out
    # simple DP backtrace fallback
    n, m = len(ref), len(hyp)
    D = np.zeros((n + 1, m + 1), dtype=np.int32)
    D[:, 0] = np.arange(n + 1)
    D[0, :] = np.arange(m + 1)
    for i in range(1, n + 1):
        for j in range(1, m + 1):
            D[i, j] = min(D[i - 1, j] + 1, D[i, j - 1] + 1, D[i - 1, j - 1] + (ref[i - 1] != hyp[j - 1]))
    i, j, out = n, m, []
    while i > 0 or j > 0:
        if i > 0 and j > 0 and D[i, j] == D[i - 1, j - 1] + (ref[i - 1] != hyp[j - 1]):
            if ref[i - 1] != hyp[j - 1]:
                out.append(("sub", ref[i - 1], hyp[j - 1]))
            i, j = i - 1, j - 1
        elif i > 0 and D[i, j] == D[i - 1, j] + 1:
            out.append(("del", ref[i - 1], ""))
            i -= 1
        else:
            out.append(("ins", "", hyp[j - 1]))
            j -= 1
    return out[::-1]


def score_lines(refs, hyps):
    """Per-line table + corpus-level (micro) CER/WER.
    CER = (S+D+I) / N_ref_chars, WER = word-level edit distance / N_ref_words."""
    rows = []
    for r, h in zip(refs, hyps):
        ce = edit_distance(r, h)
        rw, hw = r.split(), h.split()
        we = edit_distance(rw, hw)
        rh, hh = homophone_normalize(r), homophone_normalize(h)
        rows.append(dict(ref=r, hyp=h, char_err=ce, ref_chars=len(r), word_err=we, ref_words=len(rw),
                         char_err_homo=edit_distance(rh, hh),
                         cer=ce / max(1, len(r)), wer=we / max(1, len(rw))))
    df = pd.DataFrame(rows)
    tot = dict(
        n=len(df),
        cer=df.char_err.sum() / max(1, df.ref_chars.sum()),
        wer=df.word_err.sum() / max(1, df.ref_words.sum()),
        cer_macro=df.cer.mean(), wer_macro=df.wer.mean(),
        cer_homophone_norm=df.char_err_homo.sum() / max(1, df.ref_chars.sum()),
        line_accuracy=float((df.char_err == 0).mean()),
    )
    return df, tot


def error_breakdown(refs, hyps):
    subs, dels, ins, subtype = Counter(), Counter(), Counter(), Counter()
    for r, h in zip(refs, hyps):
        for op, a, b in editops(r, h):
            if op == "sub":
                subs[(a, b)] += 1
                subtype[substitution_type(a, b)] += 1
            elif op == "del":
                dels[a] += 1
            else:
                ins[b] += 1
    return dict(sub=sum(subs.values()), dele=sum(dels.values()), ins=sum(ins.values()),
                sub_pairs=subs, deleted=dels, inserted=ins, sub_types=subtype)


# ----------------------------------------------------------------------------
# Shared image preprocessing (identical for both models)
# ----------------------------------------------------------------------------
def to_gray(img):
    if img.mode in ("RGBA", "LA") or (img.mode == "P" and "transparency" in img.info):
        img = img.convert("RGBA")
        bg = Image.new("RGBA", img.size, (255, 255, 255, 255))
        img = Image.alpha_composite(bg, img)
    return img.convert("L")


def preprocess_base(img):
    """grayscale -> dark-on-light -> autocontrast -> crop to ink -> height 128 (aspect kept).
    Returns (PIL image, original width, original height)."""
    img = to_gray(img)
    ow, oh = img.size
    a = np.asarray(img)
    if a.mean() < 110:                       # light text on dark background
        img = ImageOps.invert(img)
        a = np.asarray(img)
    img = ImageOps.autocontrast(img, cutoff=1)
    a = np.asarray(img)
    thr = int(np.clip(np.median(a) - 50, 60, 215))
    ink = a < thr
    rows = np.where(ink.sum(1) >= max(2, 0.002 * a.shape[1]))[0]
    cols = np.where(ink.sum(0) >= 2)[0]
    if len(rows) > 2 and len(cols) > 2 and (cols[-1] - cols[0]) > 0.05 * a.shape[1]:
        m = 8
        y0, y1 = max(0, rows[0] - m), min(a.shape[0], rows[-1] + m + 1)
        x0, x1 = max(0, cols[0] - m), min(a.shape[1], cols[-1] + m + 1)
        img = img.crop((x0, y0, x1, y1))
    w, h = img.size
    nw = max(32, int(round(w * BASE_HEIGHT / max(1, h))))
    nw = min(nw, BASE_MAX_WIDTH)
    img = img.resize((nw, BASE_HEIGHT), Image.BILINEAR)
    return img, ow, oh


def augment(img, rng):
    """Light handwriting augmentation, applied identically for both models (train only)."""
    w, h = img.size
    if rng.random() < 0.5:                      # slant / shear
        s = rng.uniform(-0.3, 0.3)
        nw = int(w + abs(s) * h)
        c = -s * h if s > 0 else 0
        img = img.transform((nw, h), Image.AFFINE, (1, s, c, 0, 1, 0), Image.BILINEAR, fillcolor=255)
    if rng.random() < 0.4:                      # small rotation
        img = img.rotate(rng.uniform(-1.5, 1.5), Image.BILINEAR, expand=True, fillcolor=255)
    if rng.random() < 0.4:                      # width scaling
        f = rng.uniform(0.8, 1.2)
        img = img.resize((max(32, int(img.size[0] * f)), img.size[1]), Image.BILINEAR)
    r = rng.random()
    if r < 0.15:
        img = img.filter(ImageFilter.MinFilter(3))   # thicker pen
    elif r < 0.30:
        img = img.filter(ImageFilter.MaxFilter(3))   # thinner pen
    if rng.random() < 0.25:
        img = img.filter(ImageFilter.GaussianBlur(rng.uniform(0.3, 1.0)))
    if rng.random() < 0.3:
        img = ImageEnhance.Contrast(img).enhance(rng.uniform(0.6, 1.4))
    if img.size[1] != BASE_HEIGHT:
        nw = max(32, int(img.size[0] * BASE_HEIGHT / img.size[1]))
        img = img.resize((min(nw, BASE_MAX_WIDTH), BASE_HEIGHT), Image.BILINEAR)
    return img


# ----------------------------------------------------------------------------
# Deterministic writer-disjoint splits
# ----------------------------------------------------------------------------
def _hash01(key):
    return int(hashlib.sha1((SPLIT_SALT + "|" + str(key)).encode("utf-8")).hexdigest()[:13], 16) / 16 ** 13


def _valid_writer(v):
    if v is None:
        return False
    if isinstance(v, float) and math.isnan(v):
        return False
    return str(v).strip().lower() not in ("", "nan", "none", "-1", "null")


def fingerprint(manifest):
    s = manifest.sort_values("id")
    blob = "\n".join(s["id"] + "|" + s["split"] + "|" + s["text"])
    return hashlib.sha256(blob.encode("utf-8")).hexdigest()[:16]


# ----------------------------------------------------------------------------
# Dataset download + preparation (cached on Drive)
# ----------------------------------------------------------------------------
def _pick_col(df, names, contains=()):
    low = {c.lower(): c for c in df.columns}
    for n in names:
        if n in low:
            return low[n]
    for c in df.columns:
        if any(k in c.lower() for k in contains):
            return c
    return None


def _read_label_file(path):
    """Read a CSV / JSON / JSONL label file into a DataFrame with standard columns
    filename, text, type, writer (whatever is available)."""
    low = path.lower()
    df = None
    try:
        if low.endswith((".csv", ".tsv")):
            df = pd.read_csv(path, sep="\t" if low.endswith(".tsv") else ",", dtype=str, keep_default_na=False)
        elif low.endswith(".jsonl"):
            df = pd.read_json(path, lines=True, dtype=False)
        elif low.endswith(".json"):
            with open(path, encoding="utf-8") as f:
                obj = json.load(f)
            if isinstance(obj, dict) and obj and all(isinstance(v, str) for v in list(obj.values())[:50]):
                df = pd.DataFrame({"filename": list(obj.keys()), "text": list(obj.values())})
            elif isinstance(obj, list):
                df = pd.DataFrame(obj)
            elif isinstance(obj, dict):
                for k in ("data", "annotations", "labels", "items", "records"):
                    if isinstance(obj.get(k), list):
                        df = pd.DataFrame(obj[k])
                        break
    except Exception as e:
        print(f"   (could not read {os.path.basename(path)}: {e})")
        return None
    if df is None or len(df) == 0:
        return None
    fcol = _pick_col(df, ["image_filename", "filename", "file_name", "image", "image_path", "path", "file"],
                     ("file", "image", "path"))
    tcol = _pick_col(df, ["line_text", "text", "label", "transcription", "ground_truth", "gt", "sentence"],
                     ("text", "label", "transcri"))
    if fcol is None or tcol is None or fcol == tcol:
        return None
    out = pd.DataFrame({"filename": df[fcol].astype(str), "text": df[tcol].astype(str)})
    ty = _pick_col(df, ["type", "source", "source_type", "modality"], ("type",))
    wr = _pick_col(df, ["writer", "writer_id", "writer_number", "author"], ("writer",))
    sp = _pick_col(df, ["split"], ())
    out["type"] = df[ty].astype(str) if ty else ""
    out["writer"] = df[wr].astype(str) if wr else ""
    out["split_col"] = df[sp].astype(str) if sp else ""
    return out


_ZIP_HANDLES = {}


def _zip_open(path):
    z = _ZIP_HANDLES.get((os.getpid(), path))
    if z is None:
        z = zipfile.ZipFile(path)
        _ZIP_HANDLES[(os.getpid(), path)] = z
    return z


def _process_zip_item(args):
    key, zpath, member = args
    try:
        with _zip_open(zpath).open(member) as f:
            img = Image.open(io.BytesIO(f.read()))
            img.load()
        base, ow, oh = preprocess_base(img)
        buf = io.BytesIO()
        base.save(buf, format="PNG", optimize=False)
        return key, buf.getvalue(), ow, oh, None
    except Exception as e:
        return key, None, 0, 0, str(e)


def _process_pil(key, img):
    try:
        if not isinstance(img, Image.Image):
            if isinstance(img, dict) and img.get("bytes") is not None:
                img = Image.open(io.BytesIO(img["bytes"]))
            elif isinstance(img, dict) and img.get("path"):
                img = Image.open(img["path"])
            else:
                img = Image.open(io.BytesIO(img))
        base, ow, oh = preprocess_base(img)
        buf = io.BytesIO()
        base.save(buf, format="PNG")
        return key, buf.getvalue(), ow, oh, None
    except Exception as e:
        return key, None, 0, 0, str(e)


def _hf_download_dir(name):
    d = os.path.join(os.environ.get("HTR_LOCAL_WORK", "/content/htr_work"), "hf_" + name)
    os.makedirs(d, exist_ok=True)
    return d


def _fidel_rows(need_train):
    """Download Fidel label files + image zips; return (rows DataFrame, info dict).
    rows has: src_split, filename, text, type, writer, zip_path, member."""
    if FAKE:
        from _fake_data import fake_fidel_repo
        files, fetch, revision = fake_fidel_repo()
    else:
        from huggingface_hub import HfApi, hf_hub_download
        tok = hf_token()
        api = HfApi()
        info = api.dataset_info(FIDEL_REPO, token=tok)
        revision = info.sha
        files = [s.rfilename for s in info.siblings]
        ddir = _hf_download_dir("fidel")

        def fetch(fn):
            return hf_hub_download(FIDEL_REPO, fn, repo_type="dataset", revision=revision,
                                   local_dir=ddir, token=tok)
    print(f"Fidel repo files ({len(files)}):", files if len(files) < 40 else files[:40] + ["..."])

    label_files = [f for f in files if f.lower().endswith((".csv", ".tsv", ".json", ".jsonl"))
                   and "metadata" not in f.lower() and "croissant" not in f.lower()]
    zips = [f for f in files if f.lower().endswith(".zip")]
    if not zips:
        raise RuntimeError("No .zip archives found in the Fidel repo - the repo layout changed. "
                           "Send the printed file list to the project coordinator.")

    def split_of(fn):
        b = fn.lower()
        return "test" if "test" in b else ("train" if "train" in b else None)

    # ---- labels
    tables = []
    for lf in label_files:
        sp = split_of(lf)
        if sp is None or (sp == "train" and not need_train):
            continue
        df = _read_label_file(fetch(lf))
        if df is None:
            continue
        df["src_split"] = sp
        df["_score"] = (df["type"] != "").astype(int) + (df["writer"] != "").astype(int)
        tables.append((sp, lf, df))
        print(f"   labels: {lf}  rows={len(df)}  has_type={bool((df['type'] != '').any())} "
              f"has_writer={bool((df['writer'] != '').any())}")
    rows = []
    for sp in ["train", "test"] if need_train else ["test"]:
        cands = [t for t in tables if t[0] == sp]
        if not cands:
            raise RuntimeError(f"No label file found for the Fidel {sp} split.")
        best = max(cands, key=lambda t: (t[2]["_score"].iloc[0], len(t[2])))
        print(f"   using {best[1]} for {sp}")
        rows.append(best[2])
    lab = pd.concat(rows, ignore_index=True)

    # ---- keep handwritten only
    if (lab["type"] != "").any():
        print("   type values:", dict(Counter(lab["type"].str.lower())))
        lab = lab[lab["type"].str.lower().str.contains("hand")].copy()
    else:
        warnings.warn("Fidel labels have no 'type' column - keeping all rows.")
    print(f"   handwritten rows: {len(lab)}")

    # ---- images: download needed zips, index members
    index = {}
    for zf in zips:
        sp = split_of(zf)
        if sp is None or (sp == "train" and not need_train):
            continue
        print(f"   downloading {zf} (can take several minutes) ...")
        zp = fetch(zf)
        with zipfile.ZipFile(zp) as z:
            for m in z.namelist():
                if m.lower().endswith((".png", ".jpg", ".jpeg", ".tif", ".tiff", ".bmp")):
                    index.setdefault((sp, os.path.basename(m)), []).append((zp, m))
                    index.setdefault((sp, m), []).append((zp, m))
    zip_path, member, ambiguous, missing = [], [], 0, 0
    for sp, fn in zip(lab["src_split"], lab["filename"]):
        c = index.get((sp, fn)) or index.get((sp, os.path.basename(fn))) or []
        if len(c) > 1:
            ambiguous += 1
            hand = [x for x in c if "hand" in x[1].lower()]
            c = hand or c
        if c:
            zip_path.append(c[0][0])
            member.append(c[0][1])
        else:
            missing += 1
            zip_path.append(None)
            member.append(None)
    lab["zip_path"], lab["member"] = zip_path, member
    print(f"   matched images: {lab['member'].notna().sum()}  missing: {missing}  ambiguous names: {ambiguous}")
    lab = lab[lab["member"].notna()].copy()
    return lab, dict(repo=FIDEL_REPO, revision=revision, ambiguous=ambiguous, missing=missing)


def _ahld_rows():
    """Load AHL-D 29K with the `datasets` library. Returns (rows DataFrame, image getter, info)."""
    if FAKE:
        from _fake_data import fake_ahld_dataset
        dd, revision = fake_ahld_dataset()
    else:
        from datasets import load_dataset
        from huggingface_hub import HfApi
        tok = hf_token()
        revision = HfApi().dataset_info(AHLD_REPO, token=tok).sha
        dd = load_dataset(AHLD_REPO, revision=revision, token=tok)
    print("AHL-D splits:", {k: len(v) for k, v in dd.items()})
    first = dd[list(dd.keys())[0]]
    feats = first.features
    print("AHL-D columns:", {k: str(v)[:60] for k, v in feats.items()})
    img_col = None
    for k, v in feats.items():
        if type(v).__name__ == "Image":
            img_col = k
    if img_col is None:
        img_col = _pick_col(pd.DataFrame(columns=list(feats)), ["image", "img"], ("image",))
    cols = pd.DataFrame(columns=list(feats))
    txt_col = _pick_col(cols, ["text", "line_text", "label", "transcription", "ground_truth", "gt", "sentence"],
                        ("text", "label", "transcri"))
    wr_col = _pick_col(cols, ["writer", "writer_id", "author", "writer_number"], ("writer",))
    id_col = _pick_col(cols, ["id", "image_id", "filename", "file_name", "image_filename"], ("file",))
    if txt_col is None or img_col is None:
        raise RuntimeError(f"Cannot find image/text columns in AHL-D: {list(feats)}")
    print(f"   image column={img_col}  text column={txt_col}  writer column={wr_col}  id column={id_col}")
    rows = []
    for sp, ds in dd.items():
        meta = ds.remove_columns([img_col])
        md = meta.to_pandas()
        for i in range(len(md)):
            rid = str(md[id_col].iloc[i]) if id_col and id_col != img_col else f"{i:06d}"
            rows.append(dict(src_split=sp, idx=i, filename=rid, text=str(md[txt_col].iloc[i]),
                             writer=str(md[wr_col].iloc[i]) if wr_col else ""))
    lab = pd.DataFrame(rows)

    def getter(sp, i):
        return dd[sp][int(i)][img_col]
    return lab, getter, dict(repo=AHLD_REPO, revision=revision, columns=list(feats),
                             text_col=txt_col, writer_col=wr_col)


def _assign_splits_fidel(lab):
    split = []
    for sp, wr, fn in zip(lab["src_split"], lab["writer"], lab["filename"]):
        if sp == "test":
            split.append("test")
            continue
        group = f"w:{wr}" if _valid_writer(wr) else f"f:{fn}"
        split.append("val" if _hash01("fidel-val|" + group) < FIDEL_VAL_FRACTION else "train")
    return split, "official test split; validation = 12% of training WRITERS (writer-disjoint)"


def _assign_splits_ahld(lab):
    names = set(s.lower() for s in lab["src_split"].unique())
    has_test = any(n in names for n in ("test",))
    has_val = any(n in names for n in ("validation", "val", "valid", "dev"))
    writer_ok = lab["writer"].map(_valid_writer).mean() > 0.9
    out = []
    if has_test:
        for sp, wr, fn in zip(lab["src_split"], lab["writer"], lab["filename"]):
            s = sp.lower()
            if s == "test":
                out.append("test")
            elif s in ("validation", "val", "valid", "dev"):
                out.append("val")
            elif has_val:
                out.append("train")
            else:
                g = f"w:{wr}" if writer_ok else f"f:{sp}:{fn}"
                out.append("val" if _hash01("ahld-val|" + g) < 0.1 else "train")
        how = "official AHL-D splits" + ("" if has_val else "; validation carved from train")
    else:
        for sp, wr, fn in zip(lab["src_split"], lab["writer"], lab["filename"]):
            g = f"w:{wr}" if writer_ok else f"f:{sp}:{fn}"
            u = _hash01("ahld|" + g)
            out.append("train" if u < AHLD_SPLIT[0] else ("val" if u < AHLD_SPLIT[0] + AHLD_SPLIT[1] else "test"))
        how = ("80/10/10 split by WRITER (writer-disjoint)" if writer_ok else
               "80/10/10 split by LINE (no writer ids in AHL-D - writers may overlap; report as limitation)")
    return out, how


def _cache_names(dataset, splits):
    tag = "all" if set(splits) >= {"train", "val", "test"} else "+".join(sorted(splits))
    return f"{dataset}_{tag}.zip", f"{dataset}_{tag}_manifest.csv"


def prepare_dataset(P, dataset, splits=("train", "val", "test"), force=False):
    """Make sure the preprocessed dataset is available locally. First time: download from
    Hugging Face, preprocess, and save a cache zip + manifest in your Drive (cache/ and splits/).
    Later sessions: copy the cache from Drive (fast). Returns (manifest DataFrame, local zip path)."""
    splits = tuple(sorted(set(splits)))
    # an "all" cache can serve any request
    for cand in [_cache_names(dataset, ("train", "val", "test")), _cache_names(dataset, splits)]:
        zname, mname = cand
        dz, dm = os.path.join(P.cache, zname), os.path.join(P.splits, mname)
        if not force and os.path.exists(dz) and os.path.exists(dm):
            lz = os.path.join(P.local, zname)
            if not os.path.exists(lz) or os.path.getsize(lz) != os.path.getsize(dz):
                print(f"Copying cached {zname} from Drive ...")
                shutil.copy(dz, lz + ".part")
                os.replace(lz + ".part", lz)
            man = pd.read_csv(dm, dtype={"writer": str}, keep_default_na=False)
            man = man[man["split"].isin(splits)].reset_index(drop=True)
            print(f"{DATASET_NAMES[dataset]}: {len(man)} lines ready "
                  f"{dict(Counter(man['split']))}  fingerprint={fingerprint(man)}")
            return man, lz
    return _build_dataset(P, dataset, splits)


def _build_dataset(P, dataset, splits):
    t0 = time.time()
    need_train = bool(set(splits) & {"train", "val"})
    print(f"Building {DATASET_NAMES[dataset]} cache for splits {splits} (first time only) ...")
    if dataset == "fidel":
        lab, info = _fidel_rows(need_train)
        lab["split"], how = _assign_splits_fidel(lab)
        getter = None
    else:
        lab, getter, info = _ahld_rows()
        lab["split"], how = _assign_splits_ahld(lab)
    info["split_method"] = how
    print("Split method:", how)
    lab["raw_text"] = lab["text"]
    lab["text"] = lab["text"].map(normalize_text)
    lab["id"] = [f"{dataset}_{s}_{re.sub(r'[^0-9A-Za-z_.-]+', '_', str(f))}"
                 for s, f in zip(lab["src_split"], lab["filename"])]
    dup = lab["id"].duplicated(keep=False)
    if dup.any():   # make ids unique deterministically
        lab.loc[dup, "id"] = lab.loc[dup, "id"] + "_" + lab.loc[dup].groupby("id").cumcount().astype(str)
    n0 = len(lab)
    lab = lab[(lab["text"].str.len() > 0) & (lab["text"].str.len() <= MAX_LABEL_CHARS)]
    dropped_text = n0 - len(lab)
    lab = lab[lab["split"].isin(splits)].reset_index(drop=True)
    print(f"Lines to process: {len(lab)} {dict(Counter(lab['split']))}")

    zname, mname = _cache_names(dataset, splits)
    lz = os.path.join(P.local, zname)
    results = {}
    if dataset == "fidel":
        tasks = list(zip(lab["id"], lab["zip_path"], lab["member"]))
        from concurrent.futures import ProcessPoolExecutor
        nproc = max(1, min(4, os.cpu_count() or 1))
        with ProcessPoolExecutor(nproc) as ex:
            for k, (key, png, ow, oh, err) in enumerate(ex.map(_process_zip_item, tasks, chunksize=64)):
                results[key] = (png, ow, oh, err)
                if k % 2000 == 0:
                    print(f"   processed {k}/{len(tasks)}  ({time.time() - t0:.0f}s)")
    else:
        for k, (key, sp, i) in enumerate(zip(lab["id"], lab["src_split"], lab["idx"])):
            results[key] = _process_pil(key, getter(sp, i))[1:]
            if k % 2000 == 0:
                print(f"   processed {k}/{len(lab)}  ({time.time() - t0:.0f}s)")
    bad = [k for k, v in results.items() if v[0] is None]
    if bad:
        print(f"   {len(bad)} images failed to decode, e.g. {results[bad[0]][3]}")
    lab = lab[~lab["id"].isin(bad)].reset_index(drop=True)
    with zipfile.ZipFile(lz + ".part", "w", compression=zipfile.ZIP_STORED) as z:
        ws, hs, ows, ohs = [], [], [], []
        for key in lab["id"]:
            png, ow, oh, _ = results[key]
            z.writestr(key + ".png", png)
            im = Image.open(io.BytesIO(png))
            ws.append(im.size[0]); hs.append(im.size[1]); ows.append(ow); ohs.append(oh)
    os.replace(lz + ".part", lz)
    lab["member"] = lab["id"] + ".png"
    lab["w"], lab["h"], lab["orig_w"], lab["orig_h"] = ws, hs, ows, ohs
    lab["n_chars"] = lab["text"].str.len()
    lab["n_words"] = lab["text"].str.split().map(len)
    lab["dataset"] = dataset
    man = lab[["id", "dataset", "split", "text", "raw_text", "writer", "member", "w", "h",
               "orig_w", "orig_h", "n_chars", "n_words", "src_split"]].copy()
    man["writer"] = man["writer"].astype(str)
    oov = Counter(c for t in man["text"] for c in CHARSET.oov(t))
    fp = fingerprint(man)
    man.to_csv(os.path.join(P.splits, mname), index=False)
    print("Saving cache to Drive (one time) ...")
    shutil.copy(lz, os.path.join(P.cache, zname + ".part"))
    os.replace(os.path.join(P.cache, zname + ".part"), os.path.join(P.cache, zname))
    report = dict(person=P.person, dataset=dataset, splits=list(splits), fingerprint=fp,
                  counts=dict(Counter(man["split"])),
                  writers={s: int(sum(1 for w in set(man.loc[man.split == s, "writer"]) if _valid_writer(w)))
                           for s in splits},
                  dropped_empty_or_too_long=int(dropped_text), failed_images=len(bad),
                  oov_chars=dict(oov.most_common(30)), source=info,
                  built_at=time.strftime("%Y-%m-%d %H:%M"), seconds=round(time.time() - t0))
    save_json(report, os.path.join(P.splits, mname.replace("_manifest.csv", "_prep_report.json")))
    print(f"Done in {time.time() - t0:.0f}s. {len(man)} lines {dict(Counter(man['split']))}  fingerprint={fp}")
    return man, lz


def load_base_image(zip_path, member):
    with _zip_open(zip_path).open(member) as f:
        img = Image.open(io.BytesIO(f.read()))
        img.load()
    return img.convert("L")


def subsample_train(man, frac):
    """Deterministic low-data subset: keep `frac` of the TRAIN WRITERS (or lines). val/test untouched."""
    if frac >= 1.0:
        return man
    tr = man[man.split == "train"]
    keys = [f"w:{w}" if _valid_writer(w) else f"f:{i}" for w, i in zip(tr["writer"], tr["id"])]
    keep = [(_hash01("frac|" + k) < frac) for k in keys]
    return pd.concat([tr[keep], man[man.split != "train"]], ignore_index=True)


# ----------------------------------------------------------------------------
# PyTorch datasets and loaders
# ----------------------------------------------------------------------------
def _torch():
    import torch
    return torch


def crnn_target_width(base_w, n_chars, cfg):
    w = int(round(base_w * cfg["height"] / BASE_HEIGHT))
    w = min(max(w, 16), cfg["max_width"])
    w = max(w, 8 * n_chars + 8)          # label-length limit: CTC needs >= 2L+1 frames (W/4)
    return int(math.ceil(w / 4) * 4)


class LineDataset:
    def __init__(self, man, zip_path, kind, cfg, train=False, seed=0, trocr_mode="wide", img_mean=0.5, img_std=0.5):
        self.man = man.reset_index(drop=True)
        self.zip_path, self.kind, self.cfg, self.train = zip_path, kind, cfg, train
        self.rng = random.Random(seed)
        self.trocr_mode, self.mean, self.std = trocr_mode, img_mean, img_std

    def __len__(self):
        return len(self.man)

    def widths(self):
        if self.kind == "crnn":
            return [crnn_target_width(w, n, self.cfg) for w, n in zip(self.man["w"], self.man["n_chars"])]
        return list(self.man["w"])

    def __getitem__(self, i):
        torch = _torch()
        row = self.man.iloc[i]
        img = load_base_image(self.zip_path, row["member"])
        if self.train and self.cfg.get("augment", True):
            img = augment(img, self.rng)
        text = row["text"]
        if self.kind == "crnn":
            H = self.cfg["height"]
            w = int(round(img.size[0] * H / img.size[1]))
            w = min(max(w, 16), self.cfg["max_width"])
            img = img.resize((w, H), Image.BILINEAR)
            a = 1.0 - np.asarray(img, dtype=np.float32) / 255.0       # ink = 1, paper = 0
            tw = max(crnn_target_width(row["w"], len(text), self.cfg), int(math.ceil(w / 4) * 4))
            if a.shape[1] < tw:
                a = np.pad(a, ((0, 0), (0, tw - a.shape[1])))
            return torch.from_numpy(a)[None], CHARSET.encode_ctc(text), text
        # TrOCR
        if self.trocr_mode == "wide":
            H, W = self.cfg["wide_size"]
            w = min(W, max(16, int(round(img.size[0] * H / img.size[1]))))
            img = img.resize((w, H), Image.BILINEAR)
            canvas = Image.new("L", (W, H), 255)
            canvas.paste(img, (0, 0))
            img = canvas
        else:
            H, W = self.cfg["square_size"]
            img = img.resize((W, H), Image.BILINEAR)
        a = np.asarray(img, dtype=np.float32) / 255.0
        a = (a - self.mean) / self.std
        x = torch.from_numpy(np.repeat(a[None], 3, axis=0))
        return x, CHARSET.encode_s2s(text), text


def collate_crnn(batch):
    torch = _torch()
    W = max(b[0].shape[-1] for b in batch)
    x = torch.zeros(len(batch), 1, batch[0][0].shape[1], W)
    for i, b in enumerate(batch):
        x[i, :, :, :b[0].shape[-1]] = b[0]
    tl = torch.tensor([len(b[1]) for b in batch], dtype=torch.long)
    tg = torch.tensor([t for b in batch for t in b[1]], dtype=torch.long)
    il = torch.tensor([b[0].shape[-1] // 4 for b in batch], dtype=torch.long)
    return x, tg, tl, il, [b[2] for b in batch]


def collate_trocr(batch):
    torch = _torch()
    x = torch.stack([b[0] for b in batch])
    L = max(len(b[1]) for b in batch)
    lab = torch.full((len(batch), L), -100, dtype=torch.long)
    for i, b in enumerate(batch):
        lab[i, :len(b[1])] = torch.tensor(b[1])
    return x, lab, [b[2] for b in batch]


class BucketBatchSampler:
    """Groups lines of similar width to reduce padding (CRNN)."""

    def __init__(self, widths, batch_size, shuffle, seed):
        self.widths, self.bs, self.shuffle = np.asarray(widths), batch_size, shuffle
        self.rng = np.random.RandomState(seed)

    def __iter__(self):
        idx = np.arange(len(self.widths))
        if self.shuffle:
            self.rng.shuffle(idx)
        chunk = self.bs * 50
        batches = []
        for s in range(0, len(idx), chunk):
            c = idx[s:s + chunk]
            c = c[np.argsort(self.widths[c], kind="stable")]
            batches += [c[j:j + self.bs].tolist() for j in range(0, len(c), self.bs)]
        if self.shuffle:
            self.rng.shuffle(batches)
        return iter(batches)

    def __len__(self):
        return sum(math.ceil(min(self.bs * 50, len(self.widths) - s) / self.bs)
                   for s in range(0, len(self.widths), self.bs * 50))


def make_loader(ds, kind, cfg, shuffle, seed=0, batch_size=None):
    torch = _torch()
    bs = batch_size or cfg["batch_size"]
    nw = 0 if FAKE else cfg.get("num_workers", 2)
    if kind == "crnn":
        sampler = BucketBatchSampler(ds.widths(), bs, shuffle, seed)
        return torch.utils.data.DataLoader(ds, batch_sampler=sampler, collate_fn=collate_crnn,
                                           num_workers=nw, pin_memory=True, persistent_workers=False)
    return torch.utils.data.DataLoader(ds, batch_size=bs, shuffle=shuffle, collate_fn=collate_trocr,
                                       num_workers=nw, pin_memory=True, drop_last=False,
                                       generator=torch.Generator().manual_seed(seed))


# ----------------------------------------------------------------------------
# Models
# ----------------------------------------------------------------------------
def build_crnn(cfg):
    import torch.nn as nn

    def cbr(i, o, k=3, p=1):
        return [nn.Conv2d(i, o, k, padding=p, bias=False), nn.BatchNorm2d(o), nn.ReLU(inplace=True)]

    class CRNN(nn.Module):
        """VGG-style CNN (H 64 -> 1, W -> W/4) + 2-layer BiLSTM + linear CTC head."""

        def __init__(self, n_classes, hidden, layers, dropout):
            super().__init__()
            self.cnn = nn.Sequential(
                *cbr(1, 64), nn.MaxPool2d(2, 2),                 # 32 x W/2
                *cbr(64, 128), nn.MaxPool2d(2, 2),               # 16 x W/4
                *cbr(128, 256), *cbr(256, 256), nn.MaxPool2d((2, 1), (2, 1)),   # 8
                *cbr(256, 512), *cbr(512, 512), nn.MaxPool2d((2, 1), (2, 1)),   # 4
                *cbr(512, 512, k=(4, 1), p=0),                   # 1 x W/4
            )
            self.rnn = nn.LSTM(512, hidden, num_layers=layers, bidirectional=True, batch_first=True,
                               dropout=dropout if layers > 1 else 0)
            self.drop = nn.Dropout(dropout)
            self.fc = nn.Linear(2 * hidden, n_classes)

        def forward(self, x):
            f = self.cnn(x).squeeze(2).permute(0, 2, 1)      # B, T, 512
            y, _ = self.rnn(f)
            return self.fc(self.drop(y))                       # B, T, C (logits)

    return CRNN(CHARSET.ctc_size, cfg["hidden"], cfg["lstm_layers"], cfg["dropout"])


def build_trocr(cfg, device):
    """Pretrained TrOCR-small (handwritten, English) adapted to Fidel:
    the subword tokenizer is replaced by the shared CHARACTER vocabulary; decoder embedding and
    output layers are re-initialised for the new vocabulary (documented adaptation, Section 4.6)."""
    import torch
    from transformers import VisionEncoderDecoderModel
    if FAKE:
        from transformers import (DeiTConfig, TrOCRConfig, VisionEncoderDecoderConfig)
        enc = DeiTConfig(image_size=384, patch_size=16, hidden_size=64, num_hidden_layers=2,
                         num_attention_heads=2, intermediate_size=128)
        dec = TrOCRConfig(vocab_size=CHARSET.s2s_size, d_model=64, decoder_layers=2, decoder_attention_heads=2,
                          decoder_ffn_dim=128, max_position_embeddings=512, pad_token_id=1, bos_token_id=0,
                          eos_token_id=2, decoder_start_token_id=0, cross_attention_hidden_size=64)
        model = VisionEncoderDecoderModel(VisionEncoderDecoderConfig.from_encoder_decoder_configs(enc, dec))
        mean, std = 0.5, 0.5
    else:
        model = VisionEncoderDecoderModel.from_pretrained(TROCR_BASE)
        mean, std = 0.5, 0.5
        try:
            from transformers import AutoImageProcessor
            proc = AutoImageProcessor.from_pretrained(TROCR_BASE)
            mean, std = float(np.mean(proc.image_mean)), float(np.mean(proc.image_std))
        except Exception:
            pass
    V = CHARSET.s2s_size
    model.decoder.resize_token_embeddings(V)
    std_init = getattr(model.decoder.config, "init_std", 0.02)
    with torch.no_grad():
        emb = model.decoder.get_input_embeddings()
        emb.weight.normal_(0.0, std_init)
        emb.padding_idx = CHARSET.PAD
        emb.weight[CHARSET.PAD].zero_()
        out = model.decoder.get_output_embeddings()
        if out is not None and out.weight.data_ptr() != emb.weight.data_ptr():
            out.weight.normal_(0.0, std_init)
            if getattr(out, "bias", None) is not None:
                out.bias.zero_()
    for c in (model.config, model.config.decoder, model.generation_config):
        for k, v in dict(decoder_start_token_id=CHARSET.BOS, bos_token_id=CHARSET.BOS,
                         eos_token_id=CHARSET.EOS, pad_token_id=CHARSET.PAD).items():
            try:
                setattr(c, k, v)
            except Exception:
                pass
    model.config.vocab_size = V
    model.config.decoder.vocab_size = V
    model.to(device)
    return model, mean, std


def trocr_check_wide(model, cfg, device):
    """Wide input (128x1024, aspect kept) needs interpolated position embeddings in the ViT/DeiT
    encoder. If this transformers version cannot do it, fall back to the standard 384x384."""
    import torch
    H, W = cfg["wide_size"]
    try:
        with torch.no_grad():
            px = torch.zeros(1, 3, H, W, device=device)
            enc = model.encoder(pixel_values=px, interpolate_pos_encoding=True)
            ps = model.config.encoder.patch_size
            assert enc.last_hidden_state.shape[1] >= (H // ps) * (W // ps)
            trocr_decode(model, px, "wide", max_new_tokens=3)
        return "wide"
    except Exception as e:
        print("Wide TrOCR input not supported here -> using 384x384. Reason:", repr(e)[:200])
        return "square"


def trocr_encode(model, px, mode):
    if mode == "wide":
        return model.encoder(pixel_values=px, interpolate_pos_encoding=True)
    return model.encoder(pixel_values=px)


def trocr_decode(model, px, mode, max_new_tokens=200, num_beams=1):
    """Decode a batch. Uses HF generate() on pre-computed encoder outputs (with KV-cache);
    falls back to a plain greedy loop if generate() fails on this transformers version."""
    import torch
    enc = trocr_encode(model, px, mode)
    try:
        ids = model.generate(encoder_outputs=enc, max_new_tokens=max_new_tokens, num_beams=num_beams,
                             decoder_start_token_id=CHARSET.BOS, eos_token_id=CHARSET.EOS,
                             pad_token_id=CHARSET.PAD, do_sample=False,
                             early_stopping=True if num_beams > 1 else False)
    except Exception as e:
        if num_beams > 1:
            raise
        if not getattr(trocr_decode, "_warned", False):
            print("generate() failed, using manual greedy decoding:", repr(e)[:150])
            trocr_decode._warned = True
        B = px.size(0)
        ids = torch.full((B, 1), CHARSET.BOS, dtype=torch.long, device=px.device)
        done = torch.zeros(B, dtype=torch.bool, device=px.device)
        for _ in range(max_new_tokens):
            logits = model(encoder_outputs=enc, decoder_input_ids=ids).logits[:, -1]
            nxt = logits.argmax(-1)
            nxt = torch.where(done, torch.full_like(nxt, CHARSET.PAD), nxt)
            ids = torch.cat([ids, nxt[:, None]], 1)
            done |= nxt == CHARSET.EOS
            if done.all():
                break
    return [CHARSET.decode_s2s(r[1:] if int(r[0]) == CHARSET.BOS else r) for r in ids.tolist()]


def ctc_beam_decode(logprobs, beam=8, topk=8):
    """Simple CTC prefix beam search (no language model) on one line. logprobs: T x C numpy."""
    beams = {(): (0.0, -np.inf)}            # prefix -> (log p_blank, log p_nonblank)
    lae = np.logaddexp
    for t in range(logprobs.shape[0]):
        row = logprobs[t]
        cand = np.argpartition(-row, topk)[:topk]
        nb = {}
        for prefix, (pb, pnb) in beams.items():
            tot = lae(pb, pnb)
            for c in cand:
                p = row[c]
                if c == 0:
                    b_, nb_ = nb.get(prefix, (-np.inf, -np.inf))
                    nb[prefix] = (lae(b_, tot + p), nb_)
                    continue
                last = prefix[-1] if prefix else None
                np_ = prefix + (int(c),)
                b_, nb_ = nb.get(np_, (-np.inf, -np.inf))
                if c == last:
                    nb[np_] = (b_, lae(nb_, pb + p))
                    b2, nb2 = nb.get(prefix, (-np.inf, -np.inf))
                    nb[prefix] = (b2, lae(nb2, pnb + p))
                else:
                    nb[np_] = (b_, lae(nb_, tot + p))
        beams = dict(sorted(nb.items(), key=lambda kv: -lae(*kv[1]))[:beam])
    best = max(beams.items(), key=lambda kv: lae(*kv[1]))[0]
    return "".join(CHARSET.chars[i - 2] if i >= 2 else "�" for i in best)


# ----------------------------------------------------------------------------
# Training (with automatic resume from Drive)
# ----------------------------------------------------------------------------
def run_name(kind, dataset, seed, frac=1.0):
    return f"{kind}_{dataset}_s{seed}" + ("" if frac >= 1.0 else f"_frac{int(round(frac * 100))}")


def _cosine(step, warmup, total):
    if step < warmup:
        return (step + 1) / warmup
    p = min(1.0, (step - warmup) / max(1, total - warmup))
    return 0.05 + 0.95 * 0.5 * (1 + math.cos(math.pi * p))


def _atomic_torch_save(obj, path):
    import torch
    torch.save(obj, path + ".part")
    os.replace(path + ".part", path)


def train(P, kind, dataset=None, seed=None, frac=1.0, cfg_override=None):
    """Train one run. Safe to re-run after a Colab disconnect: it resumes from
    checkpoints/<run>/last.pt. Stops at early stopping, max epochs, or the time budget."""
    import torch
    require_gpu()
    dataset = dataset or P.dataset
    seed = P.seed if seed is None else seed
    cfg = dict(CRNN_CFG if kind == "crnn" else TROCR_CFG)
    cfg.update(cfg_override or {})
    if FAKE:
        cfg.update(max_epochs=min(cfg["max_epochs"], 2), val_subset=8, batch_size=4, warmup_steps=2, grad_accum=1)
    name = run_name(kind, dataset, seed, frac)
    cdir = os.path.join(P.checkpoints, name)
    os.makedirs(cdir, exist_ok=True)
    done_path = os.path.join(cdir, "done.json")
    if os.path.exists(done_path):
        print(f"{name} already finished: {load_json(done_path)}")
        return name
    set_seed(seed)
    device = "cuda" if torch.cuda.is_available() else "cpu"
    man, zp = prepare_dataset(P, dataset, ("train", "val", "test"))
    man = subsample_train(man, frac)
    tr, va = man[man.split == "train"], man[man.split == "val"]
    if kind == "trocr" and cfg["val_subset"] and len(va) > cfg["val_subset"]:
        va = va.sample(cfg["val_subset"], random_state=0)      # fixed subset for speed
    print(f"Run {name}: train={len(tr)} val={len(va)}  device={device}")

    if kind == "crnn":
        model = build_crnn(cfg).to(device)
        mode, mean, std = None, 0.5, 0.5
        params = [{"params": model.parameters(), "lr": cfg["lr"]}]
    else:
        model, mean, std = build_trocr(cfg, device)
        mode = trocr_check_wide(model, cfg, device)
        enc_p = list(model.encoder.parameters())
        enc_ids = {id(p) for p in enc_p}
        dec_p = [p for p in model.parameters() if id(p) not in enc_ids]
        params = [{"params": enc_p, "lr": cfg["encoder_lr"]}, {"params": dec_p, "lr": cfg["decoder_lr"]}]
        print("TrOCR input mode:", mode, cfg["wide_size"] if mode == "wide" else cfg["square_size"])
    opt = torch.optim.AdamW(params, weight_decay=cfg["weight_decay"])
    base_lrs = [g["lr"] for g in opt.param_groups]
    use_amp = device == "cuda"
    scaler = torch.amp.GradScaler("cuda", enabled=use_amp)
    n_params = sum(p.numel() for p in model.parameters())
    print(f"Parameters: {n_params / 1e6:.2f} M")

    train_ds = LineDataset(tr, zp, kind, cfg, train=True, seed=seed, trocr_mode=mode, img_mean=mean, img_std=std)
    val_ds = LineDataset(va, zp, kind, cfg, train=False, trocr_mode=mode, img_mean=mean, img_std=std)
    accum = cfg.get("grad_accum", 1)
    steps_per_epoch = math.ceil(len(train_ds) / cfg["batch_size"] / accum)
    total_steps = steps_per_epoch * cfg["max_epochs"]

    state = dict(epoch=0, step=0, best_cer=1e9, bad_epochs=0, train_seconds=0.0, peak_mem_gb=0.0, history=[])
    last = os.path.join(cdir, "last.pt")
    if os.path.exists(last):
        ck = torch.load(last, map_location=device, weights_only=False)
        model.load_state_dict(ck["model"])
        opt.load_state_dict(ck["opt"])
        scaler.load_state_dict(ck["scaler"])
        state = ck["state"]
        print(f"RESUMING from epoch {state['epoch']} (best val CER {state['best_cer']:.4f}, "
              f"{state['train_seconds'] / 3600:.2f} h used of {cfg['budget_hours']} h)")
    ctc = torch.nn.CTCLoss(blank=0, zero_infinity=True)
    stop_reason = None
    while state["epoch"] < cfg["max_epochs"]:
        ep = state["epoch"] + 1
        t_ep = time.time()
        if device == "cuda":
            torch.cuda.reset_peak_memory_stats()
        model.train()
        loader = make_loader(train_ds, kind, cfg, shuffle=True, seed=seed * 1000 + ep)
        tot_loss, nb = 0.0, 0
        opt.zero_grad(set_to_none=True)
        for bi, batch in enumerate(loader):
            with torch.autocast(device_type="cuda", dtype=torch.float16, enabled=use_amp):
                if kind == "crnn":
                    x, tg, tl, il, _ = batch
                    logits = model(x.to(device, non_blocking=True))
                    lp = logits.float().log_softmax(2).permute(1, 0, 2)
                    il = torch.clamp(il, max=lp.shape[0])
                    loss = ctc(lp, tg, il, tl)
                else:
                    x, lab, _ = batch
                    x, lab = x.to(device, non_blocking=True), lab.to(device)
                    enc = trocr_encode(model, x, mode)
                    out = model(encoder_outputs=enc, labels=lab)
                    loss = out.loss
            scaler.scale(loss / accum).backward()
            if (bi + 1) % accum == 0 or bi + 1 == len(loader):
                f = _cosine(state["step"], cfg["warmup_steps"], total_steps)
                for g, b in zip(opt.param_groups, base_lrs):
                    g["lr"] = b * f
                scaler.unscale_(opt)
                torch.nn.utils.clip_grad_norm_(model.parameters(), 5.0)
                scaler.step(opt)
                scaler.update()
                opt.zero_grad(set_to_none=True)
                state["step"] += 1
            tot_loss += float(loss)
            nb += 1
            if bi % 200 == 0:
                print(f"  ep {ep} batch {bi}/{len(loader)} loss {float(loss):.4f}")
        val = evaluate_model(model, kind, val_ds, cfg, mode=mode, device=device)
        state["train_seconds"] += time.time() - t_ep
        if device == "cuda":
            state["peak_mem_gb"] = max(state["peak_mem_gb"], torch.cuda.max_memory_allocated() / 1e9)
        state["history"].append(dict(epoch=ep, train_loss=tot_loss / max(1, nb), val_cer=val["cer"],
                                     val_wer=val["wer"], lr=opt.param_groups[-1]["lr"],
                                     hours=state["train_seconds"] / 3600, epoch_minutes=(time.time() - t_ep) / 60))
        improved = val["cer"] < state["best_cer"] - 1e-5
        print(f"EPOCH {ep}: loss {tot_loss / max(1, nb):.4f}  val CER {val['cer']:.4f}  WER {val['wer']:.4f}  "
              f"({(time.time() - t_ep) / 60:.1f} min, total {state['train_seconds'] / 3600:.2f} h)"
              + ("  * new best" if improved else ""))
        state["epoch"] = ep
        meta = dict(run=name, kind=kind, dataset=dataset, seed=seed, frac=frac, cfg=cfg, trocr_mode=mode,
                    img_mean=mean, img_std=std, params=n_params, person=P.person, version=VERSION)
        if improved:
            state["best_cer"], state["bad_epochs"] = val["cer"], 0
            _atomic_torch_save(dict(model=model.state_dict(), meta=meta, epoch=ep, val=val),
                               os.path.join(cdir, "best.pt"))
        else:
            state["bad_epochs"] += 1
        pd.DataFrame(state["history"]).to_csv(os.path.join(P.logs, f"history_{name}.csv"), index=False)
        _atomic_torch_save(dict(model=model.state_dict(), opt=opt.state_dict(), scaler=scaler.state_dict(),
                                state=state, meta=meta), last)
        if state["bad_epochs"] >= cfg["patience"]:
            stop_reason = f"early stopping (no val improvement for {cfg['patience']} epochs)"
            break
        if state["train_seconds"] / 3600 >= cfg["budget_hours"]:
            stop_reason = f"time budget reached ({cfg['budget_hours']} h)"
            break
    stop_reason = stop_reason or f"max epochs ({cfg['max_epochs']})"
    summary = dict(run=name, stop_reason=stop_reason, epochs=state["epoch"], best_val_cer=state["best_cer"],
                   train_hours=state["train_seconds"] / 3600, peak_train_mem_gb=state["peak_mem_gb"],
                   params=n_params, gpu=gpu_name(), trocr_mode=mode, finished=time.strftime("%Y-%m-%d %H:%M"))
    save_json(summary, done_path)
    save_json(summary, os.path.join(P.logs, f"train_summary_{name}.json"))
    print("FINISHED:", summary)
    return name


def evaluate_model(model, kind, ds, cfg, mode=None, device="cuda", beam=1, return_hyps=False, batch_size=None):
    import torch
    model.eval()
    hyps, refs = [], []
    loader = make_loader(ds, kind, cfg, shuffle=False, batch_size=batch_size or (64 if kind == "crnn" else 32))
    with torch.no_grad():
        for batch in loader:
            with torch.autocast(device_type="cuda", dtype=torch.float16, enabled=device == "cuda"):
                if kind == "crnn":
                    x, _, _, il, texts = batch
                    lp = model(x.to(device)).float().log_softmax(2).cpu().numpy()
                    for k in range(lp.shape[0]):
                        L = int(il[k])
                        if beam > 1:
                            hyps.append(ctc_beam_decode(lp[k, :L], beam=beam))
                        else:
                            hyps.append(CHARSET.decode_ctc_greedy(lp[k, :L].argmax(-1).tolist()))
                else:
                    x, _, texts = batch
                    hyps += trocr_decode(model, x.to(device), mode, max_new_tokens=cfg["max_new_tokens"],
                                         num_beams=beam)
            refs += list(texts)
    _, tot = score_lines(refs, hyps)
    if return_hyps:
        return tot, refs, hyps
    return tot


# ----------------------------------------------------------------------------
# Evaluation of saved models, efficiency, error analysis
# ----------------------------------------------------------------------------
def load_best(P, name, device=None):
    import torch
    device = device or ("cuda" if torch.cuda.is_available() else "cpu")
    path = os.path.join(P.checkpoints, name, "best.pt")
    ck = torch.load(path, map_location=device, weights_only=False)
    meta = ck["meta"]
    if meta["kind"] == "crnn":
        model = build_crnn(meta["cfg"]).to(device)
    else:
        model, _, _ = build_trocr(meta["cfg"], device)
    model.load_state_dict(ck["model"])
    model.eval()
    return model, meta, path


def predict_split(P, name, test_dataset, split="test", beam=1, limit=None):
    """Run a saved model on a split. Returns DataFrame with id, ref, hyp, errors (same order as manifest)."""
    import torch
    model, meta, _ = load_best(P, name)
    device = next(model.parameters()).device.type
    need = ("test",) if (test_dataset != meta["dataset"] and split == "test") else ("train", "val", "test")
    man, zp = prepare_dataset(P, test_dataset, need)
    m = man[man.split == split].reset_index(drop=True)
    if limit:
        m = m.sample(min(limit, len(m)), random_state=0).reset_index(drop=True)
    ds = LineDataset(m, zp, meta["kind"], meta["cfg"], train=False, trocr_mode=meta["trocr_mode"],
                     img_mean=meta["img_mean"], img_std=meta["img_std"])
    if meta["kind"] == "crnn":
        # keep manifest order: evaluate with a sequential (non-bucketed) loader in width-sorted chunks
        order = np.argsort([crnn_target_width(w, n, meta["cfg"]) for w, n in zip(m["w"], m["n_chars"])], kind="stable")
        hyps = [None] * len(m)
        bs = 64
        with torch.no_grad():
            for s in range(0, len(order), bs):
                ids = order[s:s + bs]
                batch = collate_crnn([ds[int(i)] for i in ids])
                x, _, _, il, _ = batch
                with torch.autocast(device_type="cuda", dtype=torch.float16, enabled=device == "cuda"):
                    lp = model(x.to(device)).float().log_softmax(2).cpu().numpy()
                for k, i in enumerate(ids):
                    L = int(il[k])
                    hyps[int(i)] = (ctc_beam_decode(lp[k, :L], beam=beam) if beam > 1 else
                                    CHARSET.decode_ctc_greedy(lp[k, :L].argmax(-1).tolist()))
    else:
        hyps = []
        bs = 32
        with torch.no_grad():
            for s in range(0, len(m), bs):
                batch = collate_trocr([ds[i] for i in range(s, min(len(m), s + bs))])
                with torch.autocast(device_type="cuda", dtype=torch.float16, enabled=device == "cuda"):
                    hyps += trocr_decode(model, batch[0].to(device), meta["trocr_mode"],
                                         max_new_tokens=meta["cfg"]["max_new_tokens"], num_beams=beam)
    lines, tot = score_lines(list(m["text"]), hyps)
    lines.insert(0, "id", m["id"].values)
    lines["n_chars"] = m["n_chars"].values
    lines["writer"] = m["writer"].values
    del model
    if device == "cuda":
        torch.cuda.empty_cache()
    return lines, tot, meta


def evaluate_and_save(P, name, test_dataset, beam=1, limit=None, tag=None):
    lines, tot, meta = predict_split(P, name, test_dataset, beam=beam, limit=limit)
    eb = error_breakdown(lines["ref"], lines["hyp"])
    dec = "greedy" if beam == 1 else f"beam{beam}"
    key = f"{name}__on_{test_dataset}__{dec}" + (f"__{tag}" if tag else "")
    rec = dict(run=name, model=meta["kind"], train_dataset=meta["dataset"], seed=meta["seed"], frac=meta["frac"],
               test_dataset=test_dataset, decode=dec, person=P.person, subset=limit or "full",
               sub=eb["sub"], dele=eb["dele"], ins=eb["ins"], ref_chars=int(lines.ref_chars.sum()),
               sub_types=dict(eb["sub_types"]), top_confusions=[[a, b, n] for (a, b), n in eb["sub_pairs"].most_common(40)],
               **tot)
    lines.to_csv(os.path.join(P.results, f"preds__{key}.csv"), index=False)
    save_json(rec, os.path.join(P.results, f"metrics__{key}.json"))
    print(f"{key}:  CER {tot['cer']:.4f}  WER {tot['wer']:.4f}  (homophone-normalised CER {tot['cer_homophone_norm']:.4f})  n={tot['n']}")
    return lines, rec


def benchmark_efficiency(P, name, n_lines=200):
    """Model size + inference speed on THIS GPU (Colab T4 for everybody)."""
    import torch
    model, meta, path = load_best(P, name)
    device = next(model.parameters()).device.type
    man, zp = prepare_dataset(P, meta["dataset"], ("train", "val", "test"))
    m = man[man.split == "test"].sample(min(n_lines, (man.split == "test").sum()), random_state=1).reset_index(drop=True)
    ds = LineDataset(m, zp, meta["kind"], meta["cfg"], trocr_mode=meta["trocr_mode"],
                     img_mean=meta["img_mean"], img_std=meta["img_std"])
    items = [ds[i] for i in range(len(m))]

    def run(batch_items):
        with torch.no_grad(), torch.autocast(device_type="cuda", dtype=torch.float16, enabled=device == "cuda"):
            if meta["kind"] == "crnn":
                x, _, _, il, _ = collate_crnn(batch_items)
                lp = model(x.to(device)).float().log_softmax(2).cpu().numpy()
                return [CHARSET.decode_ctc_greedy(lp[k, :int(il[k])].argmax(-1).tolist()) for k in range(len(lp))]
            x, _, _ = collate_trocr(batch_items)
            return trocr_decode(model, x.to(device), meta["trocr_mode"], meta["cfg"]["max_new_tokens"])

    sync = (lambda: torch.cuda.synchronize()) if device == "cuda" else (lambda: None)
    for it in items[:10]:
        run([it])
    if device == "cuda":
        torch.cuda.reset_peak_memory_stats()
    times = []
    for it in items:
        sync(); t = time.perf_counter(); run([it]); sync()
        times.append((time.perf_counter() - t) * 1000)
    peak = torch.cuda.max_memory_allocated() / 1e9 if device == "cuda" else 0.0
    sync(); t = time.perf_counter()
    for s in range(0, len(items), 32):
        run(items[s:s + 32])
    sync()
    thr = len(items) / (time.perf_counter() - t)
    summ_path = os.path.join(P.checkpoints, name, "done.json")
    tr = load_json(summ_path) if os.path.exists(summ_path) else {}
    sd = {k: v for k, v in torch.load(path, map_location="cpu", weights_only=False)["model"].items()}
    weights_path = os.path.join(P.local, f"{name}_weights_only.pt")
    torch.save(sd, weights_path)
    rec = dict(run=name, model=meta["kind"], train_dataset=meta["dataset"], seed=meta["seed"], frac=meta["frac"],
               person=P.person, gpu=gpu_name(), params_m=meta["params"] / 1e6,
               file_mb_fp32=os.path.getsize(weights_path) / 1e6,
               infer_ms_per_line_bs1_mean=float(np.mean(times)), infer_ms_per_line_bs1_median=float(np.median(times)),
               infer_lines_per_sec_bs32=thr, peak_infer_mem_gb_bs1=peak,
               train_hours=tr.get("train_hours"), epochs=tr.get("epochs"),
               peak_train_mem_gb=tr.get("peak_train_mem_gb"), stop_reason=tr.get("stop_reason"),
               trocr_input=meta["trocr_mode"])
    save_json(rec, os.path.join(P.results, f"efficiency__{name}.json"))
    print(json.dumps(rec, indent=1, ensure_ascii=False))
    del model
    return rec


# ----------------------------------------------------------------------------
# Figures
# ----------------------------------------------------------------------------
def plot_history(P, names, title=None, show=True):
    """2x2 learning-curve figure: loss, validation CER (best epoch marked), validation WER, GPU time."""
    plt = setup_plotting()
    fig, axes = plt.subplots(2, 2, figsize=(11.5, 7))
    notes = []
    for n in names:
        p = os.path.join(P.logs, f"history_{n}.csv")
        if not os.path.exists(p):
            continue
        h = pd.read_csv(p)
        kind = n.split("_")[0]
        c = COLORS.get(kind, COLORS["grey"])
        lab = MODEL_LABEL.get(kind, kind)
        axes[0, 0].plot(h.epoch, h.train_loss, color=c, label=lab, marker="o", markersize=3)
        axes[0, 1].plot(h.epoch, h.val_cer * 100, color=c, marker="o", markersize=3.5, label=lab)
        if len(h):
            bi = int(h.val_cer.values.argmin())
            be, bv = int(h.epoch.values[bi]), float(h.val_cer.values[bi] * 100)
            axes[0, 1].scatter([be], [bv], s=110, marker="*", color=c, edgecolor="black", zorder=5)
            axes[0, 1].annotate(f"best {bv:.1f}% (epoch {be})", (be, bv), textcoords="offset points",
                                xytext=(8, 12), fontsize=8.5, color=c, fontweight="bold")
            if h.epoch.max() > be:
                axes[0, 1].axvspan(be, h.epoch.max(), color=c, alpha=0.07)
        if "val_wer" in h:
            axes[1, 0].plot(h.epoch, h.val_wer * 100, color=c, marker="o", markersize=3.5, label=lab)
        if "hours" in h:
            axes[1, 1].plot(h.epoch, h.hours, color=c, label=lab)
        dj = os.path.join(P.checkpoints, n, "done.json")
        if os.path.exists(dj):
            d = load_json(dj)
            notes.append(f"{lab}: {len(h)} epochs, stopped by {d.get('stop_reason', '?')}")
    axes[0, 0].set(title="Training loss", xlabel="Epoch", ylabel="Loss")
    axes[0, 1].set(title="Validation CER (star = best epoch)", xlabel="Epoch", ylabel="CER (%)")
    axes[1, 0].set(title="Validation WER", xlabel="Epoch", ylabel="WER (%)")
    axes[1, 1].set(title="Cumulative GPU time", xlabel="Epoch", ylabel="Hours")
    axes[1, 1].axhline(TROCR_CFG["budget_hours"], color="#cc3333", ls="--", lw=1.2)
    axes[1, 1].text(0.02, 0.96, f"time budget {TROCR_CFG['budget_hours']:.0f} h", transform=axes[1, 1].transAxes,
                    color="#cc3333", fontsize=8.5, va="top")
    axes[0, 0].legend()
    if title:
        fig.suptitle(title, fontsize=13, fontweight="bold")
    if notes:
        fig.text(0.01, -0.01, "   |   ".join(notes), fontsize=9, color="#444444", va="top")
    fig.tight_layout()
    savefig(fig, P.fig("learning_curves_" + "_vs_".join(names)), show)


def plot_error_analysis(P, preds, label, show=True):
    """preds: dict model_label -> lines DataFrame (from predict_split)."""
    plt = setup_plotting()
    # 1) error types
    fig, ax = plt.subplots(1, 2, figsize=(11, 3.8))
    names = list(preds)
    ebs = {k: error_breakdown(v["ref"], v["hyp"]) for k, v in preds.items()}
    x = np.arange(len(names))
    for j, (key, col) in enumerate([("sub", COLORS["sub"]), ("dele", COLORS["del"]), ("ins", COLORS["ins"])]):
        vals = [ebs[n][key] / max(1, preds[n].ref_chars.sum()) * 100 for n in names]
        bars = ax[0].bar(x + (j - 1) * 0.26, vals, 0.24, color=col, label={"dele": "deletions", "sub": "substitutions",
                                                                           "ins": "insertions"}[key])
        ax[0].bar_label(bars, fmt="%.1f", fontsize=8, padding=2)
    ax[0].set_xticks(x, names)
    ax[0].set(title="Error types (% of reference characters)", ylabel="% of ref chars")
    ax[0].legend()
    # 2) substitution categories (Fidel structure)
    cats = ["same consonant, wrong vowel order", "same vowel order, wrong consonant",
            "different consonant and order", "homophone letter", "space", "punctuation / digit / other"]
    for j, n in enumerate(names):
        st = ebs[n]["sub_types"]
        tot = max(1, sum(st.values()))
        ax[1].barh(np.arange(len(cats)) + (j - (len(names) - 1) / 2) * 0.38, [st.get(c, 0) / tot * 100 for c in cats],
                   0.36, color=COLORS.get(_kind_of(n), COLORS["grey"]), label=n)
    ax[1].set_yticks(np.arange(len(cats)), cats)
    ax[1].invert_yaxis()
    ax[1].set(title="What kind of substitution?", xlabel="% of substitutions")
    ax[1].legend()
    fig.tight_layout()
    savefig(fig, P.fig(f"error_types_{label}"), show)
    # 3) top confusions per model
    fig, axes = plt.subplots(1, len(names), figsize=(5.5 * len(names), 5))
    axes = np.atleast_1d(axes)
    for a, n in zip(axes, names):
        top = ebs[n]["sub_pairs"].most_common(15)
        if not top:
            continue
        labels = [f"{r} → {h}" for (r, h), _ in top][::-1]
        a.barh(labels, [c for _, c in top][::-1], color=COLORS.get(_kind_of(n), COLORS["grey"]))
        a.set(title=f"Top confusions: {n}", xlabel="count  (true → predicted)")
        a.tick_params(axis="y", labelsize=11)
    fig.tight_layout()
    savefig(fig, P.fig(f"top_confusions_{label}"), show)
    # 4) CER by line length
    fig, a = plt.subplots(figsize=(6.5, 3.8))
    bins = [0, 20, 40, 60, 80, 100, 1000]
    lbl = ["<20", "20-39", "40-59", "60-79", "80-99", "100+"]
    for n, v in preds.items():
        b = pd.cut(v["ref_chars"], bins, right=False, labels=lbl)
        g = v.groupby(b, observed=False).apply(lambda d: d.char_err.sum() / max(1, d.ref_chars.sum()) * 100)
        a.plot(lbl, g.values, marker="o", color=COLORS.get(_kind_of(n), COLORS["grey"]), label=n)
    a.set(title="CER by line length", xlabel="reference length (characters)", ylabel="CER (%)")
    a.legend()
    fig.tight_layout()
    savefig(fig, P.fig(f"cer_by_length_{label}"), show)
    # 5) per-line CER distribution: histogram + cumulative curve
    fig, (a, a2) = plt.subplots(1, 2, figsize=(11.5, 3.9))
    for n, v in preds.items():
        col = COLORS.get(_kind_of(n), COLORS["grey"])
        x = np.clip(v["cer"].values * 100, 0, 100)
        a.hist(x, bins=40, alpha=0.55, color=col, label=n)
        xs = np.sort(x)
        a2.plot(xs, np.arange(1, len(xs) + 1) / len(xs) * 100, color=col, label=n)
    a.set(title="Distribution of per-line CER", xlabel="line CER (%)", ylabel="number of lines")
    a2.set(title="Share of lines at or below a given CER", xlabel="line CER (%)", ylabel="% of lines")
    a.legend(); a2.legend()
    fig.tight_layout()
    savefig(fig, P.fig(f"cer_hist_{label}"), show)
    plot_confusion_heatmap(P, preds, label, show)


def plot_confusion_heatmap(P, preds, label, show=True, top=12):
    """Heatmap of the most confused reference characters (rows) vs predicted characters (columns)."""
    plt = setup_plotting()
    names = list(preds)
    fig, axes = plt.subplots(1, len(names), figsize=(6.2 * len(names), 5.6))
    for a, n in zip(np.atleast_1d(axes), names):
        pairs = error_breakdown(preds[n]["ref"], preds[n]["hyp"])["sub_pairs"]
        if not pairs:
            a.set_axis_off(); continue
        rc, hc = Counter(), Counter()
        for (r, h), k in pairs.items():
            rc[r] += k; hc[h] += k
        rows = [r for r, _ in rc.most_common(top)]
        cols = [h for h, _ in hc.most_common(top)]
        M = np.array([[pairs.get((r, h), 0) for h in cols] for r in rows], dtype=float)
        im = a.imshow(M, cmap="Blues", aspect="auto")
        a.set_xticks(range(len(cols)), cols, fontsize=11)
        a.set_yticks(range(len(rows)), rows, fontsize=11)
        a.grid(False)
        for i in range(M.shape[0]):
            for j in range(M.shape[1]):
                if M[i, j] > 0:
                    a.text(j, i, int(M[i, j]), ha="center", va="center", fontsize=7,
                           color="white" if M[i, j] > M.max() * 0.55 else "#333333")
        a.set(title=f"Substitution heatmap: {n}", xlabel="predicted character", ylabel="true character")
        a.spines[:].set_visible(False)
    fig.tight_layout()
    savefig(fig, P.fig(f"confusion_heatmap_{label}"), show)


def plot_dashboard(P, acc, eff, within, title=None, show=True):
    """One-page summary of a member's whole experiment (accuracy, cross-dataset, errors, efficiency)."""
    plt = setup_plotting()
    from matplotlib.gridspec import GridSpec
    kinds = ["crnn", "trocr"]
    fig = plt.figure(figsize=(15, 8.6))
    gs = GridSpec(2, 4, figure=fig, hspace=0.55, wspace=0.38)
    def val(k, ts, col):
        r = acc[(acc.model == k) & (acc.test_dataset == ts)]
        return float(r[col].iloc[0]) * 100 if len(r) else 0.0
    tests = [P.dataset, P.other]
    tlab = [f"{DATASET_NAMES[P.dataset]}\n(same dataset)", f"{DATASET_NAMES[P.other]}\n(cross-dataset)"]
    for idx, (metric, name) in enumerate([("cer", "CER (%)"), ("wer", "WER (%)")]):
        ax = fig.add_subplot(gs[0, idx])
        for j, k in enumerate(kinds):
            b = ax.bar(np.arange(2) + (j - 0.5) * 0.38, [val(k, t, metric) for t in tests], 0.36,
                       color=COLORS[k], label=MODEL_LABEL[k])
            ax.bar_label(b, fmt="%.1f", fontsize=8.5, padding=2)
        ax.set_xticks(range(2), tlab, fontsize=8.5)
        ax.set(title=name + " (lower is better)", ylabel=name)
        if idx == 0:
            ax.legend()
    ax = fig.add_subplot(gs[0, 2])
    views = [("cer", "CER"), ("cer_macro", "per-line\naverage"), ("cer_homophone_norm", "homophones\nmerged")]
    for j, k in enumerate(kinds):
        b = ax.bar(np.arange(3) + (j - 0.5) * 0.38, [val(k, P.dataset, c) for c, _ in views], 0.36, color=COLORS[k])
        ax.bar_label(b, fmt="%.1f", fontsize=8, padding=2)
    ax.set_xticks(range(3), [v for _, v in views], fontsize=8.5)
    ax.set(title="CER views (same dataset)", ylabel="%")
    ax = fig.add_subplot(gs[0, 3])
    for j, k in enumerate(kinds):
        lines = [v for lab, v in within.items() if _kind_of(lab) == k][0]
        tot = max(1, lines.ref_chars.sum())
        eb = error_breakdown(lines["ref"], lines["hyp"])
        bottom = 0
        for key, nm in [("sub", "substitutions"), ("dele", "deletions"), ("ins", "insertions")]:
            v = eb[key] / tot * 100
            ax.bar(j, v, 0.55, bottom=bottom, color=COLORS[{"sub": "sub", "dele": "del", "ins": "ins"}[key]],
                   label=nm if j == 0 else None)
            if v > 0.6:
                ax.text(j, bottom + v / 2, f"{v:.1f}", ha="center", va="center", color="white", fontsize=8)
            bottom += v
    ax.set_xticks(range(2), [MODEL_LABEL[k] for k in kinds])
    ax.set(title="Error types (% of ref. chars)", ylabel="%"); ax.legend(fontsize=8, loc="upper right")
    for idx, (col, lab, fmt) in enumerate([("params_m", "Parameters (millions)", "%.1f"),
                                           ("infer_ms_per_line_bs1_mean", "Inference (ms per line)", "%.0f"),
                                           ("train_hours", "Training time (hours)", "%.2f"),
                                           ("peak_train_mem_gb", "Peak training memory (GB)", "%.1f")]):
        ax = fig.add_subplot(gs[1, idx])
        vals = [float(eff[eff.model == k][col].iloc[0] or 0) for k in kinds]
        b = ax.bar([MODEL_LABEL[k] for k in kinds], vals, 0.55, color=[COLORS[k] for k in kinds])
        ax.bar_label(b, fmt=fmt, fontsize=9, padding=2)
        ax.set_title(lab, fontsize=10.5)
    for ax in fig.axes:
        ax.set_ylim(0, ax.get_ylim()[1] * 1.22)
    fig.suptitle(title or f"{P.person}: {DATASET_NAMES[P.dataset]}, seed {P.seed}: CRNN+CTC vs TrOCR",
                 fontsize=15, fontweight="bold", y=0.995)
    savefig(fig, P.fig("dashboard"), show)


def plot_lowdata(P, low, show=True):
    """low: DataFrame with columns model, frac, cer, wer. CER/WER curves plus relative degradation."""
    plt = setup_plotting()
    fig, axes = plt.subplots(1, 3, figsize=(15, 4.1))
    for ax, m in zip(axes[:2], ["cer", "wer"]):
        for k in ["crnn", "trocr"]:
            g = low[low.model == k].sort_values("frac")
            if not len(g):
                continue
            ax.plot(g.frac * 100, g[m] * 100, marker="o", markersize=8, color=COLORS[k], label=MODEL_LABEL[k])
            for x, y in zip(g.frac * 100, g[m] * 100):
                ax.annotate(f"{y:.1f}", (x, y), textcoords="offset points", xytext=(0, 9), ha="center",
                            fontsize=8.5, color=COLORS[k])
        ax.set(title=f"{m.upper()} vs amount of training data", xlabel="% of training data used", ylabel=m.upper() + " (%)")
        ax.set_xticks([25, 50, 100]); ax.legend()
    ax = axes[2]
    for k in ["crnn", "trocr"]:
        g = low[low.model == k].sort_values("frac")
        full = g[g.frac == 1.0]
        if not len(g) or not len(full):
            continue
        rel = g.cer.values / float(full.cer.iloc[0])
        ax.plot(g.frac * 100, rel, marker="s", markersize=7, color=COLORS[k], label=MODEL_LABEL[k])
    ax.axhline(1.0, color="#888888", ls="--", lw=1)
    ax.set(title="CER relative to the 100% run (1.0 = no loss)", xlabel="% of training data used", ylabel="CER / CER at 100%")
    ax.set_xticks([25, 50, 100]); ax.legend()
    fig.suptitle(f"Low-data ablation: {DATASET_NAMES[P.dataset]}, seed {P.seed}", fontsize=13, fontweight="bold")
    fig.tight_layout()
    savefig(fig, P.fig("lowdata_curve"), show)


def plot_decoding(P, dec, show=True):
    """dec: DataFrame with columns model, decode, cer, wer, ms_per_line."""
    plt = setup_plotting()
    fig, axes = plt.subplots(1, 3, figsize=(14, 3.9))
    for ax, (col, lab, fmt) in zip(axes, [("cer", "CER (%)", "%.2f"), ("wer", "WER (%)", "%.2f"),
                                          ("ms_per_line", "Time per line (ms)", "%.0f")]):
        scale = 1 if col == "ms_per_line" else 100
        for j, k in enumerate(["crnn", "trocr"]):
            g = dec[dec.model == k]
            b = ax.bar(np.arange(len(g)) + (j - 0.5) * 0.4 + 0.0, g[col].values * scale, 0.38,
                       color=COLORS[k], label=MODEL_LABEL[k])
            ax.bar_label(b, fmt=fmt, fontsize=8.5, padding=2)
        ax.set_xticks(range(2), ["greedy", "beam search (4)"])
        ax.set_title(lab)
        if col == "cer":
            ax.legend()
    fig.suptitle(f"Decoding ablation: {DATASET_NAMES[P.dataset]}", fontsize=13, fontweight="bold")
    fig.tight_layout()
    savefig(fig, P.fig("decoding_ablation"), show)


def _md_table(df):
    cols = list(df.columns)
    out = ["| " + " | ".join(map(str, cols)) + " |", "|" + "---|" * len(cols)]
    for _, r in df.iterrows():
        out.append("| " + " | ".join(f"{v:.4g}" if isinstance(v, float) else str(v) for v in r.values) + " |")
    return "\n".join(out)


def write_results_report(P, acc, eff, stats=None):
    """Self-contained Markdown summary of one member's results (needs nobody else's files)."""
    a = acc.copy()
    for c in ["cer", "wer", "cer_macro", "cer_homophone_norm", "line_accuracy"]:
        a[c] = (a[c] * 100).round(2)
    lines = [f"# Results: {P.person} ({DATASET_NAMES[P.dataset]}, seed {P.seed})", "",
             f"GPU: {gpu_name()}.  All error rates in %. 'same dataset' = test set of {DATASET_NAMES[P.dataset]}; "
             f"'cross' = test set of {DATASET_NAMES[P.other]}.", "", "## Accuracy",
             _md_table(a[["model", "test_dataset", "n", "cer", "wer", "cer_macro", "cer_homophone_norm", "line_accuracy"]]), "",
             "## Efficiency",
             _md_table(eff[["model", "params_m", "file_mb_fp32", "train_hours", "epochs", "stop_reason", "peak_train_mem_gb",
                            "infer_ms_per_line_bs1_mean", "infer_lines_per_sec_bs32"]].round(3)), ""]
    if stats:
        lines += ["## Paired comparison CRNN vs TrOCR (CER difference = CRNN minus TrOCR)"]
        for ts, s in stats.items():
            lines.append(f"- Tested on {DATASET_NAMES[ts]}: difference {s['cer_diff_crnn_minus_trocr'] * 100:.2f} points, "
                         f"95% CI [{s['ci95'][0] * 100:.2f}, {s['ci95'][1] * 100:.2f}], Wilcoxon p = {s['wilcoxon_p']:.3g}; "
                         f"TrOCR better on {s['trocr_better_lines']} lines, CRNN better on {s['crnn_better_lines']}, ties {s['ties']}.")
        lines.append("")
    lines += ["## Figures", f"All figures are in `figures/` and start with `{P.person}_`. "
              f"Start with `{P.person}_dashboard.png`.", ""]
    path = os.path.join(P.results, f"RESULTS_{P.person}.md")
    open(path, "w", encoding="utf8").write("\n".join(lines))
    print("saved ->", path)
    return path


def _kind_of(label):
    l = label.lower()
    return "trocr" if "trocr" in l else ("crnn" if "crnn" in l else "grey")


def plot_examples(P, dataset, preds, label, n=6, seed=0, show=True):
    """Image + reference + each model's prediction for n random test lines."""
    plt = setup_plotting()
    man, zp = prepare_dataset(P, dataset, ("test",) if dataset != P.dataset else ("train", "val", "test"))
    first = list(preds.values())[0]
    ids = first.sample(min(n, len(first)), random_state=seed)["id"].tolist()
    fig, axes = plt.subplots(n, 1, figsize=(12, 2.1 * n))
    for a, i in zip(np.atleast_1d(axes), ids):
        row = man[man.id == i].iloc[0]
        a.imshow(load_base_image(zp, row["member"]), cmap="gray", aspect="auto")
        a.set_xticks([]); a.set_yticks([]); a.grid(False)
        txt = f"REF: {row['text']}"
        for k, v in preds.items():
            r = v[v.id == i].iloc[0]
            txt += f"\n{k}: {r['hyp']}   (CER {r['cer'] * 100:.1f}%)"
        a.set_title(txt, fontsize=9, loc="left", fontweight="normal")
    fig.tight_layout()
    savefig(fig, P.fig(f"examples_{label}"), show)


def plot_sample_grid(P, dataset, n=8, show=True):
    plt = setup_plotting()
    man, zp = prepare_dataset(P, dataset, ("test",) if dataset != P.dataset else ("train", "val", "test"))
    s = man.sample(min(n, len(man)), random_state=3)
    fig, axes = plt.subplots(len(s), 1, figsize=(12, 1.6 * len(s)))
    for a, (_, r) in zip(np.atleast_1d(axes), s.iterrows()):
        a.imshow(load_base_image(zp, r["member"]), cmap="gray", aspect="auto")
        a.set_xticks([]); a.set_yticks([]); a.grid(False)
        a.set_title(f"[{r['split']}] {r['text']}", fontsize=9, loc="left", fontweight="normal")
    fig.suptitle(f"{DATASET_NAMES[dataset]} - preprocessed samples (height 128)")
    fig.tight_layout()
    savefig(fig, P.fig(f"samples_{dataset}"), show)


# ----------------------------------------------------------------------------
# Packaging for submission
# ----------------------------------------------------------------------------
def package_submission(P, include_ablation_weights=False):
    """Zip everything needed for the merge into My Drive/AmharicHTR_<Name>/SUBMIT_<Name>.zip"""
    out = os.path.join(P.root, f"SUBMIT_{P.person}.zip")
    tmp = os.path.join(P.local, f"SUBMIT_{P.person}.zip")
    top = f"SUBMIT_{P.person}"
    n, listing = 0, []
    with zipfile.ZipFile(tmp, "w", compression=zipfile.ZIP_DEFLATED) as z:
        for folder in ["results", "figures", "logs", "splits", "code"]:
            for f in sorted(glob.glob(os.path.join(P.root, folder, "**", "*"), recursive=True)):
                if os.path.isfile(f) and not f.endswith((".part", ".tmp")):
                    arc = os.path.join(top, os.path.relpath(f, P.root))
                    z.write(f, arc); n += 1; listing.append(arc)
        for best in sorted(glob.glob(os.path.join(P.checkpoints, "*", "best.pt"))):
            run = os.path.basename(os.path.dirname(best))
            if "_frac" in run and not include_ablation_weights:
                continue
            z.write(best, os.path.join(top, "models", run, "best.pt"), compress_type=zipfile.ZIP_STORED)
            done = os.path.join(os.path.dirname(best), "done.json")
            if os.path.exists(done):
                z.write(done, os.path.join(top, "models", run, "done.json"))
            n += 1; listing.append(f"{top}/models/{run}/best.pt")
        z.writestr(os.path.join(top, "MANIFEST.txt"), "\n".join(listing))
    shutil.copy(tmp, out + ".part")
    os.replace(out + ".part", out)
    print(f"{n} files -> {out}  ({os.path.getsize(out) / 1e6:.0f} MB)")
    return out, listing


def check_expected(P):
    """Lists which required output files exist (see the work plan)."""
    req = expected_outputs(P.person)
    ok = True
    for pattern in req:
        hits = glob.glob(os.path.join(P.root, pattern))
        print(("OK      " if hits else "MISSING ") + pattern)
        ok &= bool(hits)
    print("\nAll required files present." if ok else "\nSome required files are missing - run the notebook that makes them.")
    return ok


def expected_outputs(person):
    t = TEAM[person]
    d, o, s = t["dataset"], OTHER[t["dataset"]], t["seed"]
    out = [f"splits/{d}_all_manifest.csv", f"splits/{d}_all_prep_report.json"]
    for k in ("crnn", "trocr"):
        r = run_name(k, d, s)
        out += [f"checkpoints/{r}/best.pt", f"logs/history_{r}.csv", f"logs/train_summary_{r}.json",
                f"results/metrics__{r}__on_{d}__greedy.json", f"results/preds__{r}__on_{d}__greedy.csv",
                f"results/metrics__{r}__on_{o}__greedy.json", f"results/efficiency__{r}.json"]
    out += [f"figures/{person}_learning_curves_*.png", f"figures/{person}_error_types_*.png",
            f"figures/{person}_top_confusions_*.png", f"figures/{person}_examples_*.png",
            f"results/summary_{person}.json", f"figures/{person}_dashboard.png", f"results/RESULTS_{person}.md"]
    if t["extra"] == "ablation":
        for k in ("crnn", "trocr"):
            out += [f"results/metrics__{run_name(k, d, s, 0.25)}__on_{d}__greedy.json",
                    f"results/metrics__{run_name(k, d, s)}__on_{d}__beam*.json"]
        out += [f"results/metrics__{run_name('crnn', d, s, 0.5)}__on_{d}__greedy.json",
                f"figures/{person}_lowdata_curve.png"]
    if t["extra"] == "eda":
        out += ["results/eda_summary.json", f"figures/{person}_eda_*.png"]
    return out
