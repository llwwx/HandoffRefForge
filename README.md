<div align="center">

<img src="assets/banner.svg" alt="HandoffRefForge · Two version-one artifacts are resolved to different runs" width="100%">

**Verify artifact handoffs so the reported scores and model weights come from the intended training run.**

**English** · [简体中文](README.zh-CN.md) · [Actions](https://github.com/llwwx/HandoffRefForge/actions/workflows/ci.yml)

[Quick start](#quick-start) · [Integration](#integration) · [Input and output](#input-and-output) · [CLI reference](#cli-reference) · [Development](#development)

</div>

A matching version string does not identify the training run. Before publishing scores alongside a checkpoint, compare the producer attached to each slot.

## One minute · Are the scores for these weights?

Two completed runs each supplied a valid v1 artifact. Add `"same_run":[["scores","weights"]]` to reject a metrics file paired with another run’s model.

Run from the checkout with Python 3.11+. No install needed.

```bash
python handoffrefforge.py examples/mixed_producers.json --json
```

[Input](examples/mixed_producers.json) · [Full report](examples/mixed_producers.report.json) · Exit `1` · `details.violations`

```json
[{"reason": "mixed_producers", "slot_runs": {"scores": "train-1", "weights": "train-2"}}]
```

A group needs at least two distinct required slots. Resolved slots must agree on the producer even if their artifact kinds differ. To pin one slot, set `producer` in its `required` entry. Unresolved bindings keep their individual errors. The `resolved` count describes individual bindings and can stay high when a group fails. These checks rely on declared provenance.

<img src="assets/demo.svg" alt="mixed_producers.json · HandoffRefForge terminal output and exit 1" width="100%">

## Why HandoffRefForge?

- A run is still active.
- A binding names an old version.
- A metrics slot receives the wrong artifact type.

<img src="assets/concept.svg" alt="Two version-one artifacts are resolved to different runs" width="100%">

The metrics reference `m` resolves to `train-1`. The model reference `w` resolves to `train-2`. **Both slots resolve**, but the `same_run` condition fails.

## Quick start

Run the script directly from the checkout with **Python 3.11+**. The runtime uses only the standard library.

```bash
python handoffrefforge.py examples/clean.json
python -m pip install .
handoffrefforge examples/clean.json --json
```

The next command intentionally exits with code 1. Inspect the report to see why the example needs review.

```bash
handoffrefforge examples/flagged.json
```

## How it works

Resolve each required slot to exactly one artifact. Check the ID, exact version and requested kind, then verify that its producer exists with status `completed`. Missing and unexpected slots, incompatible artifacts and unresolved producers appear as violations.

## Integration

### A single change that triggers review

Modify the passing example in memory. The original file stays intact.

```python
import json
from pathlib import Path
from handoffrefforge import analyze

path = Path("examples/clean.json")
payload = json.loads(path.read_text(encoding="utf-8"))
assert analyze(payload, path.parent)["ok"]
payload["runs"][0]["status"] = "failed"
report = analyze(payload, path.parent)
assert not report["ok"]
print(report["summary"])
```

Expected summary

```json
{
  "required_slots": 1,
  "resolved": 0,
  "violations": 1
}
```

### CI check

After installation, use a passing fixture for the job and save the JSON for inspection. Replace the path with your input to enforce the same check.

```bash
handoffrefforge examples/clean.json --json > report.json
```

## Input and output

Entries in `runs` have `id` and `status` (`completed`, `failed` or `running`). Each `artifacts` entry gives `id`, `version`, `kind` and `run`. List at least one `slot` and `kind` in `required`. Each `bindings` entry gives `slot`, `artifact` and `version`. Use nonempty strings. Duplicate IDs or slots within a list are invalid input.

The table describes [clean.json](examples/clean.json) and [flagged.json](examples/flagged.json). Counts in parentheses give collection sizes. A dash marks an omitted field.

| Input field | clean | flagged |
| --- | --- | --- |
| `runs` | array (1) | array (1) |
| `artifacts` | array (1) | array (1) |
| `required` | array (1) | array (1) |
| `bindings` | array (1) | array (1) |

The report contains `schema_version`, a boolean `ok`, measures in `summary` and supporting evidence in `details`.

| Summary field | clean | flagged |
| --- | --- | --- |
| `required_slots` | `1` | `1` |
| `resolved` | `1` | `0` |
| `violations` | `0` | `1` |

[clean.report.json](examples/clean.report.json) · [flagged.report.json](examples/flagged.report.json)

## CLI reference

```text
handoffrefforge [-h] [--version] [--json] input
```

Use `--json` for structured output, `--version` for the installed version and `-h` for help.

| Exit | Meaning |
| ---: | --- |
| 0 | The input passed the configured check. |
| 1 | A valid input needs review. Inspect `details`. |
| 2 | Usage or input error. Read stderr before retrying. |

## Scope and limits

Only the supplied manifest and run statuses are checked. This audit neither verifies file contents, hashes or evidence authenticity nor executes or sends the handoff.

## Development

<img src="assets/badges.svg" alt="Python 3.11+, no dependencies, v0.1.0, Ruff 0.17.8, 0BSD" height="22">

The [workflow](.github/workflows/ci.yml) checks Python 3.11 and 3.12 on Linux, Windows and macOS. In a fresh environment, run these commands from the repository root in Bash.

```bash
python -m pip install build "ruff==0.17.8"
ruff check .
ruff format --check .
python -m build
python -m pip install dist/*.whl
python -m unittest discover -s tests -v
python tools/check_release.py
```

[Tests](tests/) · [Contributing](CONTRIBUTING.md) · [Changelog](CHANGELOG.md)

## License

[Zero-Clause BSD (0BSD)](LICENSE)
