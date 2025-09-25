"""Compute average danceability, energy, and loudness from a CSV without using external modules.

Usage (PowerShell):
    python "c:/Users/jinas/Downloads/Assignment 3.py" "C:\path\to\taylor_discography.csv"
Optionally pass a path to a CSV as the first argument.
"""

import sys
import os


def split_csv_line(line: str):
    """A minimal CSV splitter that handles quoted fields and commas inside quotes.
    Returns a list of field strings (without surrounding quotes, with escaped quotes fixed).
    This intentionally avoids using the csv module per requirements.
    """
    fields = []
    cur = []
    in_quotes = False
    i = 0
    while i < len(line):
        ch = line[i]
        if ch == '"':
            if in_quotes and i + 1 < len(line) and line[i + 1] == '"':
                # escaped quote
                cur.append('"')
                i += 2
                continue
            in_quotes = not in_quotes
            i += 1
            continue
        if ch == ',' and not in_quotes:
            fields.append(''.join(cur))
            cur = []
            i += 1
            continue
        # keep character
        cur.append(ch)
        i += 1
    # append last field
    fields.append(''.join(cur))
    # strip surrounding whitespace
    return [f.strip() for f in fields]


def find_column_indices(headers):
    """Locate indices for danceability, energy, and loudness headers (case-insensitive).
    Returns a dict mapping metric -> index or None if not found.
    """
    idx = {"danceability": None, "energy": None, "loudness": None}
    low_headers = [h.lower() for h in headers]
    for i, h in enumerate(low_headers):
        if 'danceability' in h and idx['danceability'] is None:
            idx['danceability'] = i
        if 'energy' in h and idx['energy'] is None:
            idx['energy'] = i
        if 'loudness' in h and idx['loudness'] is None:
            idx['loudness'] = i
    return idx


def try_parse_float(s: str):
    try:
        # remove common stray characters
        s = s.strip()
        if s == '':
            return None
        return float(s)
    except Exception:
        return None


def compute_averages(csv_path: str):
    if not os.path.isfile(csv_path):
        print(f'CSV not found: {csv_path}')
        return

    sums = {'danceability': 0.0, 'energy': 0.0, 'loudness': 0.0}
    counts = {'danceability': 0, 'energy': 0, 'loudness': 0}

    with open(csv_path, 'r', encoding='utf-8', errors='replace') as fh:
        # read header
        header_line = fh.readline()
        if not header_line:
            print('CSV appears empty')
            return
        headers = split_csv_line(header_line.rstrip('\n'))
        cols = find_column_indices(headers)

        if all(v is None for v in cols.values()):
            print('Could not find danceability, energy, or loudness columns in header.')
            print('Header fields:', headers)
            return

        for raw in fh:
            row = split_csv_line(raw.rstrip('\n'))
            # skip empty rows
            if len(row) == 1 and row[0] == '':
                continue

            # for each metric, if we have an index and a value, try parse
            for metric in ('danceability', 'energy', 'loudness'):
                idx = cols.get(metric)
                if idx is None:
                    continue
                if idx >= len(row):
                    # malformed row
                    continue
                val = try_parse_float(row[idx])
                if val is None:
                    continue
                sums[metric] += val
                counts[metric] += 1

    # compute averages
    avgs = {}
    for metric in ('danceability', 'energy', 'loudness'):
        if counts[metric] > 0:
            avgs[metric] = sums[metric] / counts[metric]
        else:
            avgs[metric] = None

    print('Averages (computed without external modules):')
    for metric in ('danceability', 'energy', 'loudness'):
        if avgs[metric] is None:
            print(f'  {metric}: no numeric values found')
        else:
            print(f'  {metric}: {avgs[metric]:.6f} (n={counts[metric]})')


if __name__ == '__main__':
    default = r'C:\Users\jinas\OneDrive\Documents\taylor_discography.csv'
    path = sys.argv[1] if len(sys.argv) > 1 else default
    compute_averages(path)
