# HandoffRefForge

**Validate a machine-readable handoff against declared artifact producers.**

![Actual fixture results](assets/demo.svg)

[中文说明](README.zh-CN.md) · [Input examples](examples/) · [Tests](tests/) · [License](LICENSE)

## Why

Resolve output references by exact artifact ID, expected version, producer run and type. Ensure each referenced producer run completed and each required slot is filled exactly once. Report unresolved or incompatible slots, not filesystem checks.

## Quick start

Python 3.11+, no runtime dependencies, GPU, API keys, or network calls.

```bash
python -m pip install .
handoffrefforge examples/clean.json
handoffrefforge examples/flagged.json --json
```

Or run without installing: `python handoffrefforge.py examples/clean.json`.

## Input contract

runs [{id,status completed/failed/running}], artifacts [{id,version,kind,run}], required [{slot,kind}], bindings [{slot,artifact,version}]. All identifiers nonempty strings. Artifact IDs unique in manifest. See [clean](examples/clean.json) and [flagged](examples/flagged.json).
The analysis API returns a JSON-serializable report with `schema_version`, `ok`, `summary`, and `details`.

```python
import json
from pathlib import Path
from handoffrefforge import analyze

path = Path("examples/clean.json")
result = analyze(json.loads(path.read_text(encoding="utf-8")), path.parent)
print(result["summary"])
```

## Real outputs (synthetic inputs)

### Clean fixture

```text
required_slots: 1
resolved: 1
violations: 0
exit: 0
```
### Flagged fixture

```text
required_slots: 1
resolved: 0
violations: 1
exit: 1
```


Exit codes: **0** means policy passed, **1** means valid input flagged a policy failure, **2** means invalid input.
Use `--json` for automation; reports are also committed in `examples/`.

## Limits

Checks only the supplied manifest and producer status; does not verify bytes, evidence truth or file hash. The handoff is not executed or sent.

## Development

```bash
python -m unittest discover -s tests -v
python -m pip install build
python -m build
```

The workflow tests Linux, Windows, and macOS after installing a built wheel. See [CONTRIBUTING](CONTRIBUTING.md).
No remote services or physical devices are required. Licensed 0BSD.
