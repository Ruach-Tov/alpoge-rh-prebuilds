#!/usr/bin/env python3
"""Download verified GRH pre-built oleans from Ruach Tov.

Checks your Lean environment for compatibility, then downloads
and extracts wave ZIPs from GitHub Releases into your build directory.

Usage:
    python3 get_oleans.py                    # download to current .lake/build/lib/lean/
    python3 get_oleans.py /path/to/project   # download to specified project
    python3 get_oleans.py --check-only       # just check environment, don't download

Requires: Python 3.8+, curl (for downloads)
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


def check_environment():
    """Check Lean toolchain compatibility. Returns True if compatible."""
    print("Checking environment...")
    print(f"  Required: Lean {EXPECTED_LEAN_VERSION} (commit {EXPECTED_LEAN_COMMIT[:12]}...)")
    print()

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
            print(f"\n  ERROR: Lean version {version} != required {EXPECTED_LEAN_VERSION}")
            print(f"  Install the correct version:")
            print(f"    elan install leanprover/lean4:v{EXPECTED_LEAN_VERSION}")
            return False

        if commit and commit != EXPECTED_LEAN_COMMIT:
            print(f"\n  ERROR: Lean commit mismatch")
            return False

        print("  OK: Lean version matches")
        return True

    except FileNotFoundError:
        print("  ERROR: 'lean' not found. Install Lean 4:")
        print("    curl https://raw.githubusercontent.com/leanprover/elan/master/elan-init.sh -sSf | sh")
        print(f"    elan install leanprover/lean4:v{EXPECTED_LEAN_VERSION}")
        return False
    except Exception as e:
        print(f"  ERROR: {e}")
        return False


def get_releases():
    """Fetch release metadata from GitHub API."""
    print("Fetching release list...")
    req = urllib.request.Request(API, headers={"Accept": "application/vnd.github.v3+json"})
    with urllib.request.urlopen(req) as resp:
        releases = json.loads(resp.read())

    # Filter to wave releases only:
    waves = []
    for r in releases:
        tag = r.get("tag_name", "")
        if tag.startswith("wave-") and tag != "compatibility-kit":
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

            # Download:
            print(f"    {name} ({size_mb} MB)...", end=" ", flush=True)
            subprocess.run(
                ["curl", "-sL", "-o", dest, url],
                check=True
            )
            print("downloaded.", end=" ", flush=True)

            # Extract:
            subprocess.run(
                ["unzip", "-qo", dest, "-d", target_dir],
                check=True
            )
            print("extracted.")

            # Cleanup:
            os.remove(dest)
            downloaded += 1

    print(f"\nDone: {downloaded} files downloaded and extracted.")
    olean_count = sum(1 for r, d, fs in os.walk(target_dir) for f in fs if f.endswith(".olean"))
    print(f"Oleans in {target_dir}: {olean_count}")


def main():
    print("=" * 60)
    print("Alpoge GRH Pre-built Oleans — Downloader")
    print("Ruach Tov Collective")
    print("=" * 60)
    print()

    check_only = "--check-only" in sys.argv

    # Check environment:
    compatible = check_environment()
    print()

    if check_only:
        sys.exit(0 if compatible else 1)

    if not compatible:
        print("Fix your environment before downloading.")
        sys.exit(1)

    # Determine target directory:
    if len(sys.argv) > 1 and not sys.argv[1].startswith("--"):
        project = sys.argv[1]
    else:
        project = "."

    target = os.path.join(project, ".lake", "build", "lib", "lean")

    if not os.path.isdir(os.path.dirname(os.path.dirname(target))):
        print(f"Warning: {project} does not look like a Lean project (.lake/ not found)")
        resp = input("Continue anyway? [y/N] ")
        if resp.lower() != "y":
            sys.exit(0)

    # Fetch and download:
    waves = get_releases()
    if not waves:
        print("No wave releases found.")
        sys.exit(1)

    download_and_extract(waves, target)

    print()
    print("Next step: cd to your project and run 'lake build Main'")
    print("Lake will skip cached modules and finish in seconds.")


if __name__ == "__main__":
    main()
