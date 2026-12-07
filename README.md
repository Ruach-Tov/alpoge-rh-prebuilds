# Alpöge GRH Pre-built Oleans

**⚠️ Do not clone this repository.** Cloning downloads 4 GB of git history but does NOT include the olean files. The oleans are published as release assets. Go directly to **[Releases](https://github.com/Ruach-Tov/alpoge-rh-prebuilds/releases)** to download.

Pre-built `.olean` files for [Levent Alpöge's Lean 4 formalization](https://alpo.ge/remark.pdf) of a claimed proof of the Generalized Riemann Hypothesis. 175,187 modules, Lean 4.33.1. **Build complete: 175,187 / 175,187 match the [MIT manifest](https://math.mit.edu/~drew/grh/). Zero mismatches.**

Blog: [175,187 Verified Oleans: Our Gift to the GRH Proof Community](https://ruachtov.ai/blog/175187-verified-oleans-our-gift-to-the-grh-proof-community.html)

## Check Compatibility First

Before downloading 30 GB of wave ZIPs, verify your environment is compatible.

**Quick test** (recommended): download the 7 KB canary olean and try to load it:

```bash
curl -LO https://github.com/Ruach-Tov/alpoge-rh-prebuilds/raw/main/canary.olean
lean canary.olean 2>&1 || echo "INCOMPATIBLE: install Lean 4.33.1"
```

If Lean loads the canary without error, your toolchain is compatible with our pre-built oleans. If it errors, you need Lean 4.33.1.

**Script check**: run `check_environment.py` to verify Lean version, commit hash, and Mathlib revision:

```bash
python3 check_environment.py
```

Both the canary and the checker are also available in the [compatibility-kit release](https://github.com/Ruach-Tov/alpoge-rh-prebuilds/releases/tag/compatibility-kit).

## Quick Start

Download wave ZIPs from [Releases](https://github.com/Ruach-Tov/alpoge-rh-prebuilds/releases) and extract into your `.lake/build/lib/lean/` directory:

```bash
cd your-grh-checkout
for z in wave-*.zip; do unzip -o $z -d .lake/build/lib/lean/; done
lake build Main    # skips cached modules, builds only what's missing
```

## Build Configuration

| Field | Value |
|-------|-------|
| Lean | 4.33.1 (commit `819816b2`) |
| Mathlib | `0df444a3` (pinned by lakefile) |
| Platform | x86_64-linux, NixOS, 24 cores, 251 GB RAM |
| Build path | `/home/ubuntu/grh/src/lean` (bind mount to data volume) |
| Build duration | 46 hours |
| Total jobs | 183,893 |
| Result | **175,187 / 175,187 match (100%)** |
| Source | [alpo.ge](https://alpo.ge/remark.pdf) lean.tar.gz parts 01–14 |

**Build path note:** Lean embeds absolute source paths in ~98,000 of 175,187 oleans. The canonical build path `/home/ubuntu/grh/src/lean` matches the [Sutherland/MIT manifest](https://math.mit.edu/~drew/grh/). We use a bind mount (`mount --bind`) to map our data volume to this path. A symlink is insufficient — Lean resolves symlinks and embeds the physical path.

## Hash Verification

Our build process verified every olean hash against the [MIT manifest](https://math.mit.edu/~drew/grh/project-oleans.sha256) (Andrew Sutherland, 175,187 per-file SHA-256 hashes) at build time. Zero mismatches.

We ask that you double-check that the hashes of our prebuilt files match the manifest published by others:

```bash
cd .lake/build/lib/lean
find . -name '*.olean' -print0 | xargs -0 sha256sum | sort > my-hashes.txt
# Compare against Sutherland's manifest:
# https://math.mit.edu/~drew/grh/project-oleans.sha256
```

Cross-references:
- **[math.mit.edu/~drew/grh/](https://math.mit.edu/~drew/grh/)** — Sutherland's independent build manifest (primary reference)
- **[rohanarun/alpoge-rh-replay](https://github.com/rohanarun/alpoge-rh-replay)** — Community replay project with per-module volunteer evidence

Sutherland and rohanarun hashes are identical on all modules we have cross-checked.

## Wave Organization

The build produced 15 wave releases containing 175,187 verified oleans (30.1 GB total). Each wave ZIP contains `.olean` files and a per-wave manifest. Download any subset — Lake will build only the missing modules.

## Acknowledgments

Levent Alpöge for the proof. Andrew Sutherland for the independent build and hash manifest. The [rohanarun/alpoge-rh-replay](https://github.com/rohanarun/alpoge-rh-replay) community for coordinating volunteer builds. João Galego for the independent AWS build and cost benchmark.

Built by the [Ruach Tov Collective](https://ruachtov.ai) on an Indiana farmstead.

## License

Build artifacts only. This repository does not constitute independent verification of the claimed proof.
