# GoogleSaada V9 / T207

This directory contains the match availability source patch for the T206R1 application. It covers soccer, NFL, NBA, WNBA and both NCAA basketball competitions. The existing backend in this repository stays in place.

Quick Predict can retry one failed fixture while keeping the others visible. Where history is limited, eligible selections can use the existing fallback routes. Recent results are labelled separately from forecast probabilities. Conflicting identities and unsupported selections stay unavailable.

## Review the changes

The patch is a delta. It requires the matching T206R1 application source. The older backend directory alone is insufficient. With this directory on the Python import path, prepare the changes in memory as follows.

```python
from pathlib import Path
import patch207

root = Path("path/to/T206R1")
before = {name: (root / name).read_bytes() for name in patch207.FILES}
after = patch207.apply(before)
assert set(before) == set(after)
```

The helper reads the four adjacent text and JavaScript fragments. It returns the six updated files in memory and stops on unexpected source structure. It does not publish or train anything. See manifest.json for the expected before and after SHA-256 values. The production runner, private test evidence, training data, weights and credentials are excluded.
