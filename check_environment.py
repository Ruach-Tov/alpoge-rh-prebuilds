#!/usr/bin/env python3
"""Environment compatibility checker for Alpoge GRH pre-built oleans.

Run this BEFORE downloading 30 GB of wave ZIPs to verify that your
Lean toolchain matches the one used to build these artifacts.

Usage:
    python3 check_environment.py              # check local environment
    python3 check_environment.py some.olean   # check a specific olean file

Exit codes:
    0 = compatible
    1 = incompatible (do not use these oleans)
    2 = unable to determine
"""

import subprocess
import sys
import os
import json

# Expected build environment:
EXPECTED_LEAN_VERSION = '4.33.1'
EXPECTED_LEAN_COMMIT = '819816b2e0a3bf405af45ae5c7af2491d8f5bee6'
EXPECTED_MATHLIB_COMMIT = '0df444a360eaa60ab8c11dca51a86af692955474'


def read_olean_header(path):
    """Read Lean version and commit hash from an olean file header."""
    with open(path, 'rb') as f:
        header = f.read(128)

    if header[:5] != b'olean':
        return None, None

    # Version string starts at byte 7, null-terminated:
    version_end = header.index(0, 7)
    version = header[7:version_end].decode('ascii')

    # Commit hash starts at byte 32, 40 hex chars:
    commit = header[32:72].decode('ascii')

    return version, commit


def get_local_lean_version():
    """Get the local Lean version and commit."""
    try:
        result = subprocess.run(
            ['lean', '--version'],
            capture_output=True, text=True, timeout=10
        )
        line = result.stdout.strip()
        # "Lean (version 4.33.1, x86_64-..., commit 819816b2...)"
        parts = line.split(',')
        version = parts[0].split('version ')[-1].strip().rstrip(')')
        commit_parts = [p for p in parts if 'commit' in p]
        commit = commit_parts[0].split('commit ')[-1].strip().rstrip(')') if commit_parts else None
        return version, commit
    except Exception:
        return None, None


def get_mathlib_commit(project_dir="."):
    """Get the Mathlib commit from lake-manifest.json."""
    search_paths = [os.path.join(project_dir, 'lake-manifest.json')]
    if project_dir == '.':
        search_paths += ['../lake-manifest.json']
    for path in search_paths:
        if os.path.exists(path):
            with open(path) as f:
                manifest = json.load(f)
            for pkg in manifest.get('packages', []):
                if pkg.get('name') == 'mathlib':
                    return pkg.get('rev', None)
    return None


def main():
    errors = []
    warnings = []

    # Parse arguments:
    project_dir = '.'
    olean_path = None
    for arg in sys.argv[1:]:
        if arg.startswith('--project='):
            project_dir = arg.split('=', 1)[1]
        elif arg == '--project':
            idx = sys.argv.index(arg)
            if idx + 1 < len(sys.argv):
                project_dir = sys.argv[idx + 1]
        elif os.path.isfile(arg):
            olean_path = arg
        elif os.path.isdir(arg):
            project_dir = arg

    print('Alpoge GRH Pre-built Oleans - Environment Check')
    print('=' * 50)
    print(f'Expected: Lean {EXPECTED_LEAN_VERSION} (commit {EXPECTED_LEAN_COMMIT[:12]}...)')
    print(f'Expected: Mathlib {EXPECTED_MATHLIB_COMMIT[:12]}...')
    if project_dir != '.':
        print(f'Project: {project_dir}')
    print()

    # Check olean file if provided:
    if olean_path:
        ov, oc = read_olean_header(olean_path)
        if ov:
            print(f'Olean header: Lean {ov} (commit {oc[:12]}...)')
            if ov != EXPECTED_LEAN_VERSION:
                errors.append(f'Olean Lean version {ov} != expected {EXPECTED_LEAN_VERSION}')
            if oc != EXPECTED_LEAN_COMMIT:
                errors.append(f'Olean Lean commit {oc[:12]} != expected {EXPECTED_LEAN_COMMIT[:12]}')
        else:
            errors.append(f'{olean_path} is not a valid olean file')
        print()

    # Check local Lean:
    lv, lc = get_local_lean_version()
    if lv:
        print(f'Local Lean:   {lv} (commit {lc[:12] if lc else "?"}...)')
        if lv != EXPECTED_LEAN_VERSION:
            errors.append(f'Local Lean version {lv} != required {EXPECTED_LEAN_VERSION}')
        elif lc and lc != EXPECTED_LEAN_COMMIT:
            errors.append(f'Local Lean commit {lc[:12]} != required {EXPECTED_LEAN_COMMIT[:12]}')
        else:
            print('  OK: Lean version matches')
    else:
        errors.append('Could not determine local Lean version. Is lean on your PATH?')

    # Check Mathlib:
    mc = get_mathlib_commit(project_dir)
    if mc:
        print(f'Local Mathlib: {mc[:12]}...')
        if mc != EXPECTED_MATHLIB_COMMIT:
            errors.append(f'Mathlib commit {mc[:12]} != required {EXPECTED_MATHLIB_COMMIT[:12]}')
        else:
            print('  OK: Mathlib commit matches')
    else:
        warnings.append('Could not determine Mathlib commit (lake-manifest.json not found)')

    print()

    if errors:
        print('ERROR: Environment is INCOMPATIBLE with these pre-built oleans.')
        print()
        for e in errors:
            print(f'  X {e}')
        print()
        print('These oleans will NOT load correctly in your environment.')
        print(f'Install Lean {EXPECTED_LEAN_VERSION} to use them:')
        print(f'  elan install leanprover/lean4:v{EXPECTED_LEAN_VERSION}')
        sys.exit(1)

    if warnings:
        print('UNDETERMINED: could not fully verify compatibility.')
        for w in warnings:
            print(f'  ? {w}')
        print()
        print('The Lean version matches, but some checks could not be completed.')
        sys.exit(2)

    print('OK: Environment is COMPATIBLE. Safe to download and use these oleans.')
    sys.exit(0)


if __name__ == '__main__':
    main()
