# Public reproducibility instructions

The released files contain transformed, non-personal official aggregate observations, derived accounting outputs and separate ODbL display geometry. They are not an original microdata or source-document release. See [official source acquisition links](../data/SOURCES.md), [data dictionary](../data/analysis/README.md), and [checksums](../data/analysis/MANIFEST.json).

```sh
python3 -m venv .venv
source .venv/bin/activate
pip install -r code/requirements.txt
python3 code/reproduce_accounting.py
python3 code/reproduce_recovery.py
```

Each script independently recomputes metrics and verifies the public derived outputs. Source acquisition uses four Kemenpar original data workbooks, SISIP 2025 report/workbook and eight BPS August reports. August comparability, sex-margin arithmetic and national/province reconciliation are verified separately. Counts are harmonised to 34 units by merging Papua parent regions (32 stable units checked separately); unreported newly formed units are not zero. In the overlapping 2022 printed cells, the original earlier verified value for Bangka Belitung female counts (61,338) was retained rather than the later inconsistent 61,388; a later 10-person Yogyakarta difference was documented rather than silently overwriting earlier validated data. 2025 is appended from SISIP. Total-count recovery uses August 2019 as baseline; composition begins 2020. RSE in the original geography applies only to 2025 all-sex provincial totals, not sex-specific shares/change.

The public map displays separate ODbL geometry. From a QGIS 4.4 Python-enabled environment, set the standard QGIS_PREFIX_PATH if needed, then run `python3 code/prepare_legacy34_boundaries.py` to transform the included 38-feature ODbL source into 34 display units using the verified crosswalk. This is not the study's BIG raw geometry or official historical boundaries. The original method workflow is available as editable native Draw.io source.

Native VOSviewer 1.6.21 uses a scoped 33-document title+abstract PDF corpus (40 journal sources in total: six full-HTML sources and one peer-reviewed empirical note without abstract excluded from homogeneous primary map). Binary counting; minimum 2 occurrences; up to 60 terms; resolution 1.0; minimum cluster size 2; mean final issue year overlay (one 2027 issue online in 2026). The original source text corpus is not redistributed. No individual-level inference, causal attribution, work quality or parity claims are warranted.
