#!/usr/bin/env python3
"""
Exhaustive 14M+ 4-operand expression search for PyJail v2 remaining targets
Optimized for GitHub Actions / Extended Compute
Checkpoints progress every 1M combinations
"""

import sys
import json
import time
from itertools import product
from pathlib import Path

BASE = {
    '__debug__': 1, 'int.__itemsize__': 4, 'tuple.__itemsize__': 8, 'object.__basicsize__': 16,
    'int.__basicsize__': 24, 'map.__basicsize__': 32, 'bytes.__basicsize__': 33, 'type.__itemsize__': 40,
    'zip.__basicsize__': 48, 'bytearray.__basicsize__': 56, 'str.__basicsize__': 64,
    'memoryview.__weakrefoffset__': 136, 'memoryview.__basicsize__': 144, 'set.__weakrefoffset__': 192,
    'set.__basicsize__': 200, 'type.__dictoffset__': 264, 'type.__weakrefoffset__': 368, 'type.__basicsize__': 928,
    'range.__flags__': 4386, 'complex.__flags__': 5378, 'float.__flags__': 4199682, 'set.__flags__': 4216066,
    'bool.__flags__': 20975874, 'int.__flags__': 20976898, 'list.__flags__': 37770530, 'tuple.__flags__': 71324962,
    'bytes.__flags__': 138417410, 'str.__flags__': 272635138, 'dict.__flags__': 541087042, 'type.__flags__': 2155896066,
}

ALREADY_FOUND = {
    1337: 'complex.__flags__//int.__itemsize__-str.__flags__//list.__flags__',
    69: 'type.__flags__//int.__flags__-bytes.__basicsize__',
    255: 'int.__itemsize__*str.__basicsize__-__debug__',
    51966: 'bytearray.__basicsize__*type.__basicsize__-tuple.__itemsize__//int.__itemsize__',
    420: 'str.__basicsize__*type.__weakrefoffset__//bytearray.__basicsize__',
    1099: 'set.__weakrefoffset__*set.__basicsize__//bytes.__basicsize__-str.__basicsize__',
    57005: 'tuple.__flags__//memoryview.__weakrefoffset__*type.__itemsize__//type.__weakrefoffset__',
}

MISSING_TARGETS = set([48879, 13371337, 14600926, 123456789, 322943543, 1785307244, 3735928559, 4886718345])

def load_progress():
    """Load checkpoint if it exists"""
    if Path('search_progress.json').exists():
        with open('search_progress.json') as f:
            return json.load(f)
    return {'tried': 0, 'found': {}, 'start_time': time.time()}

def save_progress(progress, found_solutions):
    """Save checkpoint"""
    progress['found'] = {str(k): v for k, v in found_solutions.items()}
    with open('search_progress.json', 'w') as f:
        json.dump(progress, f, indent=2)

    if found_solutions:
        with open('new_solutions.txt', 'a') as f:
            for target, expr in sorted(found_solutions.items()):
                f.write(f"{target}: {expr}\n")

def main():
    print("[*] Exhaustive 4-Operand Search for PyJail v2")
    print(f"[*] Base attributes: {len(BASE)}")
    print(f"[*] Missing targets: {len(MISSING_TARGETS)}")
    print(f"[*] Search space: ~1.5 billion combinations\n")

    base_list = list(BASE.items())
    ops_map = ['*', '//', '^', '-']

    progress = load_progress()
    found_solutions = {}
    start_tried = progress['tried']

    # Reconstruct found from progress
    for k, v in progress.get('found', {}).items():
        found_solutions[int(k)] = v

    print(f"[*] Resuming from combination {start_tried:,}")
    print(f"[*] Already found in this run: {len(found_solutions)}\n")

    start_time = time.time()
    tried = 0
    checkpoint_interval = 1_000_000

    try:
        for i1, (e1, v1) in enumerate(base_list):
            for i2, (e2, v2) in enumerate(base_list):
                for i3, (e3, v3) in enumerate(base_list):
                    for i4, (e4, v4) in enumerate(base_list):
                        for o1, o2, o3 in product(range(4), repeat=3):
                            tried += 1
                            total_tried = start_tried + tried

                            # Skip if we've already processed this
                            if total_tried < start_tried + (checkpoint_interval // 2):
                                continue

                            # Skip division by zero
                            if (o1 == 1 and v2 == 0) or (o2 == 1 and v3 == 0) or (o3 == 1 and v4 == 0):
                                continue

                            expr = f"{e1}{ops_map[o1]}{e2}{ops_map[o2]}{e3}{ops_map[o3]}{e4}"

                            try:
                                result = eval(expr, {})
                                if result in MISSING_TARGETS and result not in found_solutions:
                                    found_solutions[result] = expr
                                    elapsed = time.time() - start_time
                                    rate = tried / elapsed if elapsed > 0 else 0
                                    print(f"\n[★] FOUND {result}!")
                                    print(f"    Expression: {expr}")
                                    print(f"    Tried: {total_tried:,} | Rate: {rate:,.0f}/sec\n")

                                    # Immediately save
                                    progress['tried'] = total_tried
                                    save_progress(progress, found_solutions)
                            except:
                                pass

                            # Checkpoint every 1M combinations
                            if tried % checkpoint_interval == 0 and tried > 0:
                                elapsed = time.time() - start_time
                                rate = tried / elapsed if elapsed > 0 else 0
                                eta_remaining = (1_500_000_000 - total_tried) / rate if rate > 0 else 0

                                print(f"[•] Checkpoint: {total_tried:,} combinations tried | "
                                      f"Found: {len(found_solutions)}/{len(MISSING_TARGETS)} | "
                                      f"Rate: {rate:,.0f}/sec | "
                                      f"ETA: {eta_remaining/3600:.1f}h")

                                progress['tried'] = total_tried
                                progress['rate'] = rate
                                progress['eta_hours'] = eta_remaining / 3600
                                save_progress(progress, found_solutions)

    except KeyboardInterrupt:
        print("\n[!] Interrupted. Saving progress...")
        progress['tried'] = start_tried + tried
        save_progress(progress, found_solutions)
        sys.exit(0)

    # Final report
    print(f"\n[+] Search Complete!")
    print(f"[+] Total combinations tried: {start_tried + tried:,}")
    print(f"[+] Solutions found: {len(found_solutions)}/{len(MISSING_TARGETS)}")

    if found_solutions:
        print(f"\n[+] New solutions:")
        for target in sorted(found_solutions.keys()):
            expr = found_solutions[target]
            result = eval(expr, {})
            status = "✓" if result == target else "✗"
            print(f"  {status} {target}: {expr}")

    # Save final results
    progress['tried'] = start_tried + tried
    progress['total_found'] = len(found_solutions)
    progress['elapsed_seconds'] = time.time() - start_time
    save_progress(progress, found_solutions)

    # Create final payload if complete
    all_solutions = {**ALREADY_FOUND, **found_solutions}
    if len(all_solutions) == 15:
        target_order = [1337, 420, 69, 255, 57005, 48879, 51966, 14600926, 1785307244,
                        3735928559, 322943543, 4886718345, 123456789, 13371337, 1099]
        payload = ','.join(all_solutions[t] for t in target_order)
        with open('FINAL_PAYLOAD.txt', 'w') as f:
            f.write(payload)
        print(f"\n[★★★] ALL 15 SOLUTIONS FOUND!")
        print(f"[+] Final payload length: {len(payload)}")
        print(f"[+] Score: {max(696 - len(payload), 0)}")

if __name__ == '__main__':
    main()