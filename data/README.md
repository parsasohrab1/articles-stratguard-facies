# FORCE 2020 Well Log Dataset

## Dataset Information

**Source:** FORCE 2020 Machine Learning Competition  
**License:** CC BY 4.0  
**Download Date:** 2026-11-08  
**Original Location:** https://zenodo.org/records/4351156

## Citation

```
Bormann, P., Aursand, P., Dilib, F., Manral, S., & Dischington, P. (2020).
FORCE 2020 Well well log and lithofacies dataset for machine learning competition [Dataset].
Zenodo. https://doi.org/10.5281/zenodo.4351156
```

## Dataset Description

The FORCE 2020 dataset contains well logs and lithology interpretations from 118 wells in the Norwegian Continental Shelf. The lithology labels were hand-crafted by skilled geoscientists.

### Subset in Repository

This repository contains a subset of 20 wells (out of 118) selected for validation purposes:
- **Location:** `data/raw/force2020_subset/`
- **Size:** ~96 MB
- **Wells:** 20 LAS files with diverse depth ranges and lithologies
- **Purpose:** Real-data validation for TRL5 certification

### Full Dataset

The complete dataset (118 wells, ~592 MB) can be downloaded using:

```bash
python3 scripts/download_force_2020.py
```

This will download all wells to `data/force_2020/`.

## Data Format

### LAS Files

Standard LAS 2.0 format with the following key curves:

**Lithology Labels:**
- `FORCE_2020_LITHOFACIES_LITHOLOGY`: Integer lithology codes (see below)
- `FORCE_2020_LITHOFACIES_CONFIDENCE`: Confidence scores

**Well Logs (standard curves):**
- `GR`: Gamma Ray (gAPI)
- `RHOB`: Bulk Density (g/cm³)
- `NPHI`: Neutron Porosity (v/v)
- `DTC`: Compressional Slowness (us/ft)
- `RDEP`: Deep Resistivity (ohm.m)
- `RMED`: Medium Resistivity (ohm.m)
- `RSHA`: Shallow Resistivity (ohm.m)
- `PEF`: Photoelectric Factor (b/e)
- `CALI`: Caliper (in)
- `SP`: Spontaneous Potential (mV)

**Note:** Not all curves are present in all wells. Missing values are marked as -999.25.

### FORCE 2020 Lithology Codes

The dataset uses the following lithology classification:

| Code | Lithology | Description |
|------|-----------|-------------|
| 30000 | Sandstone | Coarse-grained clastic |
| 65000 | Sandstone/Shale | Interbedded or mixed |
| 65030 | Sandy Shale | Shale with sand content |
| 70000 | Shale | Fine-grained mudstone |
| 74000 | Marl | Calcareous mudstone |
| 80000 | Dolomite | Carbonate rock |
| 86000 | Limestone | Carbonate rock |
| 93000 | Chalk | Fine carbonate (if present) |
| 99000 | Halite | Evaporite (if present) |

### Mapping to StratGuard Labels

The FORCE lithology codes are mapped to StratGuard's 5-class system:

| FORCE Code(s) | StratGuard Label | Index |
|---------------|------------------|-------|
| 30000, 65000 | Sand | 0 |
| 65030 | ShalySand | 1 |
| 70000, 74000 | Shale | 2 |
| 86000 | Limestone | 3 |
| 80000 | Dolomite | 4 |

**Notes:**
- FORCE has more fine-grained classes than StratGuard's original synthetic data
- The mapping preserves the key geological distinctions (sandstone, shale, carbonate)
- Some FORCE classes (e.g., Halite, Chalk) are rare and may be excluded or mapped

## Usage

Load FORCE data with StratGuard:

```python
from stratguard import force_loader

# Load single well
well_df = force_loader.load_well('data/raw/force2020_subset/15_9-17.las')

# Load all wells in subset
wells = force_loader.load_force_wells('data/raw/force2020_subset/')

# Run validation
from stratguard import pipeline
summary, predictions = pipeline.run(wells, alpha=0.1)
```

## Data Quality

### Coverage
- Not all depth points have lithology labels (some intervals unlabeled)
- Not all wells have all log curves (missing data handled with imputation or exclusion)

### Limitations
- Labels are interpretations, not ground truth from core samples
- Vertical resolution varies between wells
- Some wells have data quality issues (spikes, drift)

## License

The well log data is provided under the Norwegian Licence for Open Government Data (NLOD) 2.0.
The interpreted lithofacies labels are licensed under CC BY 4.0.

When using this data, please cite the original Zenodo dataset and follow the attribution requirements.
