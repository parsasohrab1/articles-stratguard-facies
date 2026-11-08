"""Load and preprocess FORCE 2020 well log data for StratGuard validation.

Maps FORCE lithology codes to StratGuard's 5-class system and handles missing data.
"""
import glob
from pathlib import Path
import warnings

import numpy as np
import pandas as pd

try:
    import lasio
except ImportError:
    raise ImportError("lasio is required for FORCE data loading. Install with: pip install lasio")

# FORCE 2020 lithology code mapping
FORCE_TO_STRATGUARD = {
    30000: 0,   # Sandstone -> Sand
    65000: 0,   # Sandstone/Shale -> Sand (coarse end)
    65030: 1,   # Sandy Shale -> ShalySand
    70000: 2,   # Shale -> Shale
    74000: 2,   # Marl -> Shale (fine-grained)
    80000: 4,   # Dolomite -> Dolomite
    86000: 3,   # Limestone -> Limestone
    93000: 3,   # Chalk -> Limestone (carbonate)
    99000: None # Halite -> exclude (evaporite, not in original system)
}

STRATGUARD_LABELS = ["Sand", "ShalySand", "Shale", "Limestone", "Dolomite"]

# FORCE curve names to StratGuard names
FORCE_LOG_MAPPING = {
    'GR': 'GR',           # Gamma Ray -> GR
    'RHOB': 'DEN',        # Bulk Density -> DEN
    'NPHI': 'NEU',        # Neutron Porosity -> NEU
    'RDEP': 'RES',        # Deep Resistivity -> RES (take log10)
    'RMED': 'RES_ALT1',   # Medium resistivity (alternative)
    'RSHA': 'RES_ALT2',   # Shallow resistivity (alternative)
    'DTC': 'DTC',         # Sonic (keep for info, not used in original)
    'PEF': 'PEF',         # Photoelectric factor (keep for info)
}

NULL_VALUE = -999.25


def load_well(las_path, require_lithology=True, min_labeled_fraction=0.3):
    """Load a single FORCE 2020 well from LAS file.
    
    Args:
        las_path: Path to LAS file
        require_lithology: If True, return None if no lithology labels present
        min_labeled_fraction: Minimum fraction of depths that must be labeled
        
    Returns:
        DataFrame with columns: depth, GR, RES, DEN, NEU, facies
        Returns None if well doesn't meet requirements
    """
    try:
        las = lasio.read(las_path)
    except Exception as e:
        warnings.warn(f"Failed to read {las_path}: {e}")
        return None
    
    # Get depth
    depth = las.index
    n_points = len(depth)
    
    # Extract lithology
    if 'FORCE_2020_LITHOFACIES_LITHOLOGY' not in las.keys():
        if require_lithology:
            warnings.warn(f"{las_path}: No lithology labels")
            return None
        lithology_raw = np.full(n_points, np.nan)
    else:
        lithology_raw = las['FORCE_2020_LITHOFACIES_LITHOLOGY']
    
    # Map to StratGuard classes
    facies = np.full(n_points, np.nan)
    for force_code, sg_idx in FORCE_TO_STRATGUARD.items():
        if sg_idx is not None:
            mask = (lithology_raw == force_code) & (lithology_raw != NULL_VALUE)
            facies[mask] = sg_idx
    
    # Check labeled fraction
    n_labeled = np.sum(~np.isnan(facies))
    labeled_fraction = n_labeled / n_points
    if labeled_fraction < min_labeled_fraction:
        warnings.warn(f"{las_path}: Only {labeled_fraction:.1%} labeled (< {min_labeled_fraction:.1%}), skipping")
        return None
    
    # Extract log curves
    logs = {}
    
    # GR (Gamma Ray)
    if 'GR' in las.keys():
        gr = np.array(las['GR'])
        gr[gr == NULL_VALUE] = np.nan
        logs['GR'] = gr
    else:
        logs['GR'] = np.full(n_points, np.nan)
    
    # RHOB -> DEN (Density)
    if 'RHOB' in las.keys():
        rhob = np.array(las['RHOB'])
        rhob[rhob == NULL_VALUE] = np.nan
        logs['DEN'] = rhob
    else:
        logs['DEN'] = np.full(n_points, np.nan)
    
    # NPHI -> NEU (Neutron)
    if 'NPHI' in las.keys():
        nphi = np.array(las['NPHI'])
        nphi[nphi == NULL_VALUE] = np.nan
        logs['NEU'] = nphi
    else:
        logs['NEU'] = np.full(n_points, np.nan)
    
    # Resistivity (prefer RDEP, fallback to RMED, then RSHA)
    res = None
    for curve_name in ['RDEP', 'RMED', 'RSHA']:
        if curve_name in las.keys():
            res_raw = np.array(las[curve_name])
            res_raw[res_raw == NULL_VALUE] = np.nan
            # Take log10 of resistivity (StratGuard uses log scale)
            with np.errstate(invalid='ignore', divide='ignore'):
                res = np.log10(res_raw)
            break
    if res is None:
        res = np.full(n_points, np.nan)
    logs['RES'] = res
    
    # Create DataFrame
    df = pd.DataFrame({
        'depth': depth,
        'GR': logs['GR'],
        'RES': logs['RES'],
        'DEN': logs['DEN'],
        'NEU': logs['NEU'],
        'facies': facies
    })
    
    # Remove rows where facies is NaN (unlabeled intervals)
    df = df[~df['facies'].isna()].copy()
    df['facies'] = df['facies'].astype(int)
    
    # Check for required logs
    required_logs = ['GR', 'RES', 'DEN', 'NEU']
    missing_fractions = {log: df[log].isna().mean() for log in required_logs}
    
    # Require at least 3 of 4 logs with <50% missing
    n_good_logs = sum(frac < 0.5 for frac in missing_fractions.values())
    if n_good_logs < 3:
        warnings.warn(f"{las_path}: Too many missing log values, skipping")
        return None
    
    # Fill missing log values with median (simple imputation for validation)
    for log in required_logs:
        if df[log].isna().any():
            median_val = df[log].median()
            if np.isnan(median_val):
                # All values missing, use global default
                defaults = {'GR': 80, 'RES': 1.0, 'DEN': 2.5, 'NEU': 0.25}
                df[log] = df[log].fillna(defaults[log])
            else:
                df[log] = df[log].fillna(median_val)
    
    if len(df) < 100:
        warnings.warn(f"{las_path}: Only {len(df)} labeled points, skipping")
        return None
    
    return df


def load_force_wells(data_dir='data/raw/force2020_subset', max_wells=None, 
                     min_labeled_fraction=0.3, seed=42):
    """Load multiple FORCE 2020 wells from a directory.
    
    Args:
        data_dir: Directory containing LAS files
        max_wells: Maximum number of wells to load (None = all)
        min_labeled_fraction: Minimum fraction of labeled depths per well
        seed: Random seed for well selection if max_wells specified
        
    Returns:
        List of DataFrames, each with columns: depth, GR, RES, DEN, NEU, facies
    """
    las_files = sorted(glob.glob(str(Path(data_dir) / '*.las')))
    
    if not las_files:
        raise FileNotFoundError(f"No LAS files found in {data_dir}")
    
    print(f"Found {len(las_files)} LAS files in {data_dir}")
    
    if max_wells is not None and max_wells < len(las_files):
        import random
        rng = random.Random(seed)
        las_files = rng.sample(las_files, max_wells)
        print(f"Randomly selected {max_wells} wells")
    
    wells = []
    for las_path in las_files:
        well_name = Path(las_path).stem
        df = load_well(las_path, require_lithology=True, 
                      min_labeled_fraction=min_labeled_fraction)
        if df is not None:
            # Store well name for tracking
            df.attrs['well_name'] = well_name
            wells.append(df)
            print(f"  ✓ {well_name}: {len(df)} labeled points")
        else:
            print(f"  ✗ {well_name}: skipped")
    
    if not wells:
        raise ValueError(f"No valid wells loaded from {data_dir}")
    
    print(f"\nLoaded {len(wells)} wells with {sum(len(w) for w in wells)} total labeled points")
    
    # Report class distribution
    all_facies = np.concatenate([w['facies'].values for w in wells])
    print("\nClass distribution:")
    for i, label in enumerate(STRATGUARD_LABELS):
        count = np.sum(all_facies == i)
        pct = 100 * count / len(all_facies)
        print(f"  {i} ({label}): {count} ({pct:.1f}%)")
    
    return wells


def get_force_lithology_name(code):
    """Get lithology name for FORCE code."""
    names = {
        30000: "Sandstone",
        65000: "Sandstone/Shale",
        65030: "Sandy Shale",
        70000: "Shale",
        74000: "Marl",
        80000: "Dolomite",
        86000: "Limestone",
        93000: "Chalk",
        99000: "Halite"
    }
    return names.get(code, f"Unknown ({code})")
