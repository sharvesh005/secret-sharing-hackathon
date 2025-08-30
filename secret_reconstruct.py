#!/usr/bin/env python3
"""
Hackathon Submission
--------------------
Secret reconstruction using Shamir’s Secret Sharing (with error detection).

Features:
- Reads shares from JSON (with base and value).
- Supports multiple bases (2, 4, 10, etc.).
- Reconstructs polynomial of degree (k-1) using Lagrange interpolation.
- Secret = f(0).
- Detects wrong/inconsistent shares.

Usage:
    python secret_reconstruct.py sample.json
"""

import sys
import json

# ---------------------- Step 1: Parse number with base ---------------------- #
def parse_value(base: str, value: str) -> int:
    """Convert value string in given base to integer."""
    b = int(base)
    return int(value, b)

# ---------------------- Step 2: Lagrange Interpolation ---------------------- #
def lagrange_interpolation(x, x_s, y_s):
    """
    Compute f(x) using Lagrange interpolation given sample points.
    x   = point to evaluate (we need f(0) for secret)
    x_s = list of x coordinates
    y_s = list of y coordinates
    """
    total = 0
    n = len(x_s)

    for i in range(n):
        xi, yi = x_s[i], y_s[i]
        term = yi
        for j in range(n):
            if i != j:
                term *= (x - x_s[j]) / (xi - x_s[j])
        total += term
    return round(total)

# ---------------------- Step 3: Detect bad shares ---------------------- #
def detect_bad_shares(x_s, y_s, k):
    """
    Try all combinations of k shares, reconstruct polynomial,
    and check consistency with other shares.
    Return (secret, bad_shares).
    """
    from itertools import combinations

    n = len(x_s)
    for combo in combinations(range(n), k):
        chosen_x = [x_s[i] for i in combo]
        chosen_y = [y_s[i] for i in combo]
        try:
            secret = lagrange_interpolation(0, chosen_x, chosen_y)
        except ZeroDivisionError:
            continue

        # Check consistency
        bad = []
        for i in range(n):
            pred = lagrange_interpolation(x_s[i], chosen_x, chosen_y)
            if pred != y_s[i]:
                bad.append((x_s[i], y_s[i]))
        if len(bad) <= n - k:  # acceptable
            return secret, bad
    return None, x_s  # everything looks bad

# ---------------------- Step 4: Main Function ---------------------- #
def main():
    if len(sys.argv) != 2:
        print("Usage: python secret_reconstruct.py <json_file>")
        sys.exit(1)

    # Load JSON
    with open(sys.argv[1], "r") as f:
        data = json.load(f)

    n = data["keys"]["n"]
    k = data["keys"]["k"]

    x_s, y_s = [], []
    for key, val in data.items():
        if key == "keys":
            continue
        x = int(key)
        y = parse_value(val["base"], val["value"])
        x_s.append(x)
        y_s.append(y)

    # Reconstruct
    secret, bad_shares = detect_bad_shares(x_s, y_s, k)

    print("Total shares given:", n)
    print("Threshold (k):", k)
    print("Secret (f(0)):", secret)
    if bad_shares:
        print("Bad shares detected:", bad_shares)
    else:
        print("All shares valid.")

# ---------------------- Entry Point ---------------------- #
if __name__ == "__main__":
    main()
