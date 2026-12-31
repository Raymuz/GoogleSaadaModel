# GoogleSaada V9 T208

This folder contains the exact source changes for the winner display and fixture search in the [running app](https://raymuz-googlesaada.hf.space/). The signed-in deployment environment, trained models, match archives and private receipts are excluded.

## Changes

- Supported winner markets display the team or the applicable draw or tie. A negative home-win selection can still include a draw or tie. Yes and No remain valid for binary questions such as both teams scoring.
- Point totals use decimal lines. Display formatting preserves prediction values and saved selections.
- Quick Predict distinguishes an incomplete schedule from a date with no listed games. Choose Retry this date or Find upcoming games. Switching to a suggested date requires a click.
- Calendar dates are hints. The fixture search checks up to seven dates and verifies the sport and date before showing games.

## Reproduce the three changed files

Use the T207 parent revision listed in manifest.json and Python 3. Place the files from this directory together. Import patch208 and call patch208.apply with a dictionary mapping each path in patch208.FILES to its original bytes. Check the input hashes against before_sha256 and the returned bytes against after_sha256. The router fragment is appended by the patch. It depends on the existing GoogleSaada application.

## Verification

Controlled browser checks passed across all six sports. The first live sample showed named winners in five sports. The first WNBA game provided recent form only. A follow-up WNBA check found named winners for two other games on the same date. Individual markets depend on available data. No retraining or changes to model weights.
