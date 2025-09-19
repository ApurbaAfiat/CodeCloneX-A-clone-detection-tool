import os
import re
import hashlib
import pandas as pd
from collections import defaultdict
from itertools import combinations

# -------------------------------
# Configuration
# -------------------------------
SRC_ROOT = r"E:/Study/Thesis/Clone Detection with source codes"
OUTPUT_DIR = "./clone_output"
K_GRAM = 20        # k-gram size
MIN_TOKENS = 40    # minimum clone length (tokens)

os.makedirs(OUTPUT_DIR, exist_ok=True)

# -------------------------------
# Step 1. Tokenizer & Normalizer
# -------------------------------
def tokenize_code(code: str):
    """
    Tokenize and normalize code:
    - keywords remain
    - identifiers -> ID
    - numbers -> NUM
    - strings -> STR
    """
    token_specification = [
        ('STRING',   r'\".*?\"|\'.*?\''),  # string literals
        ('NUMBER',   r'\b\d+\b'),          # numbers
        ('IDENT',    r'\b[A-Za-z_]\w*\b'), # identifiers
        ('SKIP',     r'[ \t\n]+'),         # whitespace
        ('OP',       r'==|!=|<=|>=|[+\-*/%<>=;:,.()\[\]{}]'), # operators & punctuations
        ('MISMATCH', r'.'),                # anything else
    ]
    tok_regex = '|'.join(f'(?P<{name}>{pattern})' for name, pattern in token_specification)
    tokens = []
    for mo in re.finditer(tok_regex, code):
        kind = mo.lastgroup
        if kind == 'STRING':
            tokens.append("STR")
        elif kind == 'NUMBER':
            tokens.append("NUM")
        elif kind == 'IDENT':
            tokens.append("ID")
        elif kind == 'OP':
            tokens.append(mo.group())
        elif kind == 'SKIP':
            continue
        elif kind == 'MISMATCH':
            continue
    return tokens

def read_and_tokenize_file(file_path):
    try:
        with open(file_path, "r", encoding="utf-8", errors="ignore") as f:
            code = f.read()
        return tokenize_code(code)
    except Exception as e:
        print(f"[!] Error reading {file_path}: {e}")
        return []

# -------------------------------
# Step 2. Fingerprinting with k-grams
# -------------------------------
def kgram_hashes(tokens, k=K_GRAM):
    """Generate SHA-1 hashes for k-grams of tokens"""
    hashes = []
    for i in range(len(tokens) - k + 1):
        gram = " ".join(tokens[i:i+k])
        h = hashlib.sha1(gram.encode("utf-8")).hexdigest()
        hashes.append((h, i))
    return hashes

# -------------------------------
# Step 3. Clone Detection
# -------------------------------
def detect_clones(files_tokens):
    """
    Detect clone pairs across files.
    Returns list of tuples: (file1, file2, overlap_tokens)
    """
    # Build index of hashes -> file & position
    index = defaultdict(list)
    for fname, tokens in files_tokens.items():
        for h, pos in kgram_hashes(tokens):
            index[h].append((fname, pos))

    # Count overlaps
    overlaps = defaultdict(int)
    for h, occurrences in index.items():
        if len(occurrences) > 1:
            for (f1, _), (f2, _) in combinations(occurrences, 2):
                if f1 != f2:
                    key = tuple(sorted([f1, f2]))
                    overlaps[key] += 1

    # Filter by minimum tokens
    pairs = [(f1, f2, count) for (f1, f2), count in overlaps.items() if count >= MIN_TOKENS]
    return pairs

# -------------------------------
# Step 4. Metrics
# -------------------------------
def compute_metrics(pairs, files_tokens):
    """
    Compute LOC-based and File coverage metrics.
    """
    file_lens = {fname: len(tokens) for fname, tokens in files_tokens.items()}
    coverage_loc = {}
    coverage_file = {}

    # initialize
    for f in files_tokens:
        coverage_loc[f] = 0
        coverage_file[f] = 0

    for f1, f2, count in pairs:
        coverage_loc[f1] += count
        coverage_loc[f2] += count

    for f in files_tokens:
        if file_lens[f] > 0:
            coverage_file[f] = coverage_loc[f] / file_lens[f] * 100

    avg_loc_cov = sum(coverage_loc.values()) / sum(file_lens.values()) * 100
    avg_file_cov = sum(coverage_file.values()) / len(files_tokens)

    return coverage_loc, coverage_file, avg_loc_cov, avg_file_cov

# -------------------------------
# Main Execution
# -------------------------------
def main():
    print("[*] Scanning source root:", SRC_ROOT)

    # 1. Collect and tokenize all Python files
    files_tokens = {}
    for root, _, files in os.walk(SRC_ROOT):
        for file in files:
            if file.lower().endswith(".py"):   # Python only, case-insensitive
                path = os.path.join(root, file)
                files_tokens[path] = read_and_tokenize_file(path)

    if not files_tokens:
        print("[!] No Python files found in", SRC_ROOT)
        return

    print(f"[*] Tokenized {len(files_tokens)} files.")

    # 2. Detect clone pairs
    pairs = detect_clones(files_tokens)
    df_pairs = pd.DataFrame(pairs, columns=["File1", "File2", "OverlapTokens"])
    df_pairs.to_csv(os.path.join(OUTPUT_DIR, "clone_pairs.csv"), index=False)
    print(f"[OK] Saved clone pairs -> {OUTPUT_DIR}/clone_pairs.csv")

    # 3. Compute metrics
    cov_loc, cov_file, avg_loc_cov, avg_file_cov = compute_metrics(pairs, files_tokens)

    df_cov = pd.DataFrame([
        {"File": f, "Tokens": len(files_tokens[f]), "CoveredTokens": cov_loc[f], "Coverage%": cov_file[f]}
        for f in files_tokens
    ])
    df_cov.to_csv(os.path.join(OUTPUT_DIR, "coverage_by_file.csv"), index=False)
    print(f"[OK] Saved coverage by file -> {OUTPUT_DIR}/coverage_by_file.csv")

    print(f"Coverage % LOC: {avg_loc_cov:.2f}%, Coverage % FILE: {avg_file_cov:.2f}%")

if __name__ == "__main__":
    main()
