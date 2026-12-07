#!/usr/bin/env python3
"""Download verified GRH pre-built oleans from Ruach Tov.

Checks your Lean environment for compatibility, then downloads
and extracts wave ZIPs from GitHub Releases into your build directory.

Usage:
    python3 get_oleans.py                    # download to current directory
    python3 get_oleans.py /path/to/project   # download to specified project
    python3 get_oleans.py --check-only       # just check environment, don't download

Exit codes:
    0 = compatible (or download succeeded)
    1 = incompatible
    2 = unable to determine

Requires: Python 3.8+, curl and unzip (for downloads)
"""

import json
import os
import subprocess
import sys
import urllib.request

REPO = "Ruach-Tov/alpoge-rh-prebuilds"
API = f"https://api.github.com/repos/{REPO}/releases"
EXPECTED_LEAN_VERSION = "4.33.1"
EXPECTED_LEAN_COMMIT = "819816b2e0a3bf405af45ae5c7af2491d8f5bee6"
EXPECTED_MATHLIB_COMMIT = "0df444a360eaa60ab8c11dca51a86af692955474"


def check_environment(project_dir="."):
    """Check Lean toolchain and Mathlib compatibility.

    Returns:
        0 = compatible
        1 = incompatible
        2 = unable to determine (missing information)
    """
    errors = []
    undetermined = []

    print("Checking environment...")
    print(f"  Required: Lean {EXPECTED_LEAN_VERSION} (commit {EXPECTED_LEAN_COMMIT[:12]}...)")
    print(f"  Required: Mathlib {EXPECTED_MATHLIB_COMMIT[:12]}...")
    print()

    # Check Lean version:
    try:
        result = subprocess.run(
            ["lean", "--version"],
            capture_output=True, text=True, timeout=10
        )
        line = result.stdout.strip()
        parts = line.split(",")
        version = parts[0].split("version ")[-1].strip().rstrip(")")
        commit_parts = [p for p in parts if "commit" in p]
        commit = commit_parts[0].split("commit ")[-1].strip().rstrip(")") if commit_parts else None

        print(f"  Found: Lean {version} (commit {commit[:12] if commit else '?'}...)")

        if version != EXPECTED_LEAN_VERSION:
            errors.append(f"Lean version {version} != required {EXPECTED_LEAN_VERSION}")
        elif commit and commit != EXPECTED_LEAN_COMMIT:
            errors.append(f"Lean commit {commit[:12]} != required {EXPECTED_LEAN_COMMIT[:12]}")
        else:
            print("    OK: Lean version matches")

    except FileNotFoundError:
        errors.append("'lean' not found on PATH")
    except Exception as e:
        undetermined.append(f"Could not determine Lean version: {e}")

    # Check Mathlib commit (search in project directory):
    mathlib_commit = None
    manifest_path = os.path.join(project_dir, "lake-manifest.json")
    if os.path.exists(manifest_path):
        try:
            with open(manifest_path) as f:
                manifest = json.load(f)
            for pkg in manifest.get("packages", []):
                if pkg.get("name") == "mathlib":
                    mathlib_commit = pkg.get("rev")
                    break
        except Exception:
            pass

    if mathlib_commit:
        print(f"  Found: Mathlib {mathlib_commit[:12]}...")
        if mathlib_commit != EXPECTED_MATHLIB_COMMIT:
            errors.append(f"Mathlib commit {mathlib_commit[:12]} != required {EXPECTED_MATHLIB_COMMIT[:12]}")
        else:
            print("    OK: Mathlib commit matches")
    else:
        undetermined.append("Could not determine Mathlib commit (lake-manifest.json not found in project directory)")

    print()

    if errors:
        print("INCOMPATIBLE: these oleans will NOT load in your environment.")
        print()
        for e in errors:
            print(f"  X {e}")
        print()
        print(f"Install Lean {EXPECTED_LEAN_VERSION} to use them:")
        print(f"  elan install leanprover/lean4:v{EXPECTED_LEAN_VERSION}")
        return 1

    if undetermined:
        print("UNDETERMINED: could not fully verify compatibility.")
        for u in undetermined:
            print(f"  ? {u}")
        print()
        print("The Lean version matches, but Mathlib could not be checked.")
        print("Proceed with caution.")
        return 2

    print("COMPATIBLE: safe to download and use these oleans.")
    return 0


def get_releases():
    """Fetch release metadata from GitHub API."""
    print("Fetching release list...")
    req = urllib.request.Request(API, headers={"Accept": "application/vnd.github.v3+json"})
    with urllib.request.urlopen(req) as resp:
        releases = json.loads(resp.read())

    waves = []
    for r in releases:
        tag = r.get("tag_name", "")
        if tag.startswith("wave-"):
            assets = r.get("assets", [])
            waves.append({
                "tag": tag,
                "name": r.get("name", tag),
                "assets": [
                    {"name": a["name"], "url": a["browser_download_url"], "size": a["size"]}
                    for a in assets
                ],
            })

    waves.sort(key=lambda w: w["tag"])
    return waves


def download_and_extract(waves, target_dir):
    """Download wave ZIPs and extract oleans."""
    total_assets = sum(len(w["assets"]) for w in waves)
    total_mb = sum(a["size"] for w in waves for a in w["assets"]) // 1024 // 1024

    print(f"\n{len(waves)} waves, {total_assets} files, {total_mb} MB total")
    print(f"Target: {target_dir}")
    print()

    os.makedirs(target_dir, exist_ok=True)
    downloaded = 0

    for wave in waves:
        print(f"  {wave['tag']}: {len(wave['assets'])} parts")
        for asset in wave["assets"]:
            name = asset["name"]
            url = asset["url"]
            size_mb = asset["size"] // 1024 // 1024
            dest = os.path.join("/tmp", name)

            print(f"    {name} ({size_mb} MB)...", end=" ", flush=True)
            subprocess.run(["curl", "-sL", "-o", dest, url], check=True)
            print("downloaded.", end=" ", flush=True)

            subprocess.run(["unzip", "-qo", dest, "-d", target_dir], check=True)
            print("extracted.")

            os.remove(dest)
            downloaded += 1

    print(f"\nDone: {downloaded} files downloaded and extracted.")
    olean_count = sum(1 for r, d, fs in os.walk(target_dir) for f in fs if f.endswith(".olean"))
    print(f"Oleans in {target_dir}: {olean_count}")


def main():
    print("=" * 60)
    print("Alpoge GRH Pre-built Oleans - Downloader")
    print("Ruach Tov Collective")
    print("=" * 60)
    print()

    check_only = "--check-only" in sys.argv
    args = [a for a in sys.argv[1:] if not a.startswith("--")]

    # Determine project directory:
    project_dir = args[0] if args else "."

    # Check environment:
    result = check_environment(project_dir)
    print()

    if check_only:
        sys.exit(result)

    if result == 1:
        print("Fix your environment before downloading.")
        sys.exit(1)

    if result == 2:
        resp = input("Compatibility undetermined. Download anyway? [y/N] ")
        if resp.lower() != "y":
            sys.exit(2)

    target = os.path.join(project_dir, ".lake", "build", "lib", "lean")

    # Fetch and download:
    waves = get_releases()
    if not waves:
        print("No wave releases found.")
        sys.exit(1)

    download_and_extract(waves, target)

    print()
    print(f"Next step: cd {project_dir} && lake build Main")
    print("Lake will skip cached modules and finish in seconds.")


if __name__ == "__main__":
    main()
