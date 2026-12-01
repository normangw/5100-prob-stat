# data/external: hand-built ownership data (DRAFT, UNVERIFIED owners)

Built for H2 (ownership concentration). Owner names started as model knowledge. Rows whose `source` starts with `verified 2026-11` or `verified 2026-12` were checked against the cited source; the rest are **unverified**. See `needs_review.md`.

| File | What it is |
|---|---|
| `property_panel.csv` | **Main handoff.** One row per property and fiscal year (pit sq ft > 0): `fy, property_raw, county, property, area, parent_company, owner_source, pit, slots, total`. Compute HHI as sum of squared parent-company shares of `pit` within `area` and `fy`. |
| `property_master.csv` | NGCB label (`raw_name`, `county`) -> merged `property` and NGCB `area`. `how` = rule / wiki / county / DEFAULT (DEFAULT = guessed area). |
| `ownership.csv` | Dated parent-company spells: `property, area, parent_company, start, end, source`. `end` is exclusive (first month not owned), blank = still owned. |
| `wikipedia_casinos_districts.csv` | Wikipedia "List of casinos in Nevada" table; its District column follows NGCB areas and was used for area assignment. |
| `needs_review.md` | Spells and areas to verify, big properties with no owner, known doubts. |

Conventions
- Fiscal year is 1 Jul - 30 Jun (FY2025 = Jul 2024 - Jun 2025). The owner for a fiscal year is the spell in force on 1 Jan of the year the FY ends.
- `owner_source`: `spell` (from ownership.csv), `first spell (opened mid-FY)`, or `independent default` (no spell: the property is its own parent company). Rural areas are all defaults.
- Weight = pit-game square feet (blackjack, craps, roulette, baccarat). It is a capacity proxy for blackjack share, not win.
- Use leaf areas only (`config.LEAF_AREAS`); never mix a parent area with its children. Areas outside the 22 NGCB area sheets are labelled "Other (no area sheet)" and have no blackjack series.
- Rebuild the panel: `from blackjack_take.data.ownership import build_property_panel`.
