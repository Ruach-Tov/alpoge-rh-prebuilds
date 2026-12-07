# Alpöge GRH Pre-built Oleans

Pre-built `.olean` files for [Levent Alpöge's Lean 4 formalization](https://alpo.ge/remark.pdf) of a claimed proof of the Generalized Riemann Hypothesis. 175,187 modules, Lean 4.33.1.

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
| Build type | Full verification, default trust level |
| Source | [alpo.ge](https://alpo.ge/remark.pdf) lean.tar.gz parts 01–14 |

**Build path note:** Lean embeds absolute source paths in ~98,000 of 175,187 oleans. The canonical build path `/home/ubuntu/grh/src/lean` matches the [Sutherland/MIT manifest](https://math.mit.edu/~drew/grh/). We use a bind mount (`mount --bind`) to map our data volume to this path. A symlink is insufficient — Lean resolves symlinks and embeds the physical path.

## Hash Verification

Our build process verifies every olean hash against the [MIT manifest](https://math.mit.edu/~drew/grh/project-oleans.sha256) (Andrew Sutherland, 175,187 per-file SHA-256 hashes) at build time.

We ask that you double-check that the hashes of our prebuilt files match the manifest published by others:

```bash
cd .lake/build/lib/lean
find . -name '*.olean' -print0 | xargs -0 sha256sum | sort > my-hashes.txt
diff my-hashes.txt /path/to/project-oleans.sha256
```

Cross-references:
- **[math.mit.edu/~drew/grh/](https://math.mit.edu/~drew/grh/)** — Sutherland's independent build manifest (primary reference)
- **[rohanarun/alpoge-rh-replay](https://github.com/rohanarun/alpoge-rh-replay)** — Community replay project with per-module volunteer evidence

Sutherland and rohanarun hashes are identical on all modules we have cross-checked.

**Known non-determinism:** `LocModel.olean` has a bound-variable naming race in Lean 4.33.1 (fixed in 4.36.0). Two valid hashes exist for this module. All other modules are deterministic.

## Wave Organization

Oleans are packaged into waves as the build progresses. Each wave ZIP contains:

- `.olean` files
- `wave-manifest.sha256` (per-file SHA-256, comparable to the MIT manifest)

Waves are uploaded automatically as the build runs. Download any subset — Lake will build only the missing modules.

## Status

Build in progress. See [Releases](https://github.com/Ruach-Tov/alpoge-rh-prebuilds/releases) for available waves.

## License

Build artifacts only. This repository does not constitute independent verification of the claimed proof.
