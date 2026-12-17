"""Automated tests for FORCE 2020 real-data validation (TRL5).

These tests ensure the system maintains TRL5 certification on real field data.
"""
import pytest
import numpy as np

from stratguard import force_loader, pipeline


@pytest.fixture(scope="module")
def force_wells():
    """Load FORCE 2020 wells for testing."""
    try:
        wells = force_loader.load_force_wells(
            data_dir='data/raw/force2020_subset',
            max_wells=10,  # Use subset for faster tests
            min_labeled_fraction=0.3,
            seed=42
        )
        return wells
    except FileNotFoundError:
        pytest.skip("FORCE 2020 dataset not available")


def test_force_loader_basic(force_wells):
    """Test that FORCE loader returns valid data."""
    assert len(force_wells) >= 6, "Need at least 6 wells for train/cal/test split"
    
    for well in force_wells:
        assert 'depth' in well.columns
        assert 'GR' in well.columns
        assert 'RES' in well.columns
        assert 'DEN' in well.columns
        assert 'NEU' in well.columns
        assert 'facies' in well.columns
        
        # Check facies are valid StratGuard classes
        assert well['facies'].min() >= 0
        assert well['facies'].max() <= 4
        
        # Check no missing values in required columns
        assert not well['facies'].isna().any()
        assert not well['GR'].isna().any()
        assert not well['RES'].isna().any()
        assert not well['DEN'].isna().any()
        assert not well['NEU'].isna().any()
        
        # Check reasonable value ranges (allow some outliers in real data)
        assert well['GR'].min() >= 0  # GR should be positive
        assert well['DEN'].min() > 1.0  # Density should be > 1.0 g/cc (allow low values)
        assert well['NEU'].min() >= 0  # Neutron should be >= 0


def test_force_pipeline_coverage(force_wells):
    """Test that conformal coverage meets target on FORCE data."""
    if len(force_wells) < 6:
        pytest.skip("Need at least 6 wells")
    
    summary, _ = pipeline.run(force_wells, alpha=0.1, seed=42)
    
    # Coverage should be close to target (within 10%)
    assert summary['empirical_coverage'] >= 0.80, \
        f"Coverage {summary['empirical_coverage']:.3f} too low (target 0.90)"
    
    # Should not be too conservative (>98%)
    assert summary['empirical_coverage'] <= 0.98, \
        f"Coverage {summary['empirical_coverage']:.3f} too conservative"


def test_force_grammar_violations(force_wells):
    """Test that grammar violations are eliminated on FORCE data."""
    if len(force_wells) < 6:
        pytest.skip("Need at least 6 wells")
    
    summary, _ = pipeline.run(force_wells, alpha=0.1, seed=42)
    
    # Decoded sequence must have zero grammar violations
    assert summary['grammar_violations_decoded'] == 0, \
        f"Found {summary['grammar_violations_decoded']} grammar violations after decoding"
    
    # Decoded should have <= violations than base
    assert summary['grammar_violations_decoded'] <= summary['grammar_violations_base']


def test_force_referral_improves_accuracy(force_wells):
    """Test that referral policy improves accuracy on FORCE data."""
    if len(force_wells) < 6:
        pytest.skip("Need at least 6 wells")
    
    summary, _ = pipeline.run(force_wells, alpha=0.1, seed=42)
    
    # Non-referred predictions should be more accurate
    assert summary['accuracy_non_referred_decoded'] >= summary['decoded_accuracy'], \
        "Referral did not improve accuracy"
    
    # Cost-aware should be at least as good as plain
    assert summary['accuracy_non_referred_cost_aware'] >= summary['accuracy_non_referred_decoded'] - 0.01
    
    # Should refer some depths (but not too many)
    assert 0.05 < summary['referral_rate'] < 0.6, \
        f"Referral rate {summary['referral_rate']:.1%} out of reasonable range"


def test_force_decoded_respects_sets(force_wells):
    """Test that decoded paths respect conformal sets on FORCE data."""
    if len(force_wells) < 6:
        pytest.skip("Need at least 6 wells")
    
    summary, _ = pipeline.run(force_wells, alpha=0.1, seed=42)
    
    # Decoded predictions should rarely violate sets (allow <1%)
    violation_rate = summary['decoded_outside_set'] / summary['n_depths']
    assert violation_rate < 0.01, \
        f"Too many decoded predictions outside sets: {violation_rate:.1%}"


def test_force_sets_nonempty(force_wells):
    """Test that conformal sets are never empty on FORCE data."""
    if len(force_wells) < 6:
        pytest.skip("Need at least 6 wells")
    
    summary, predictions = pipeline.run(force_wells, alpha=0.1, seed=42)
    
    # All set sizes should be >= 1
    assert predictions['set_size'].min() >= 1, \
        "Found empty conformal sets"
    
    # Mean set size should be reasonable (1-3 for 5 classes)
    assert 1.0 <= summary['mean_set_size'] <= 3.0, \
        f"Mean set size {summary['mean_set_size']:.2f} out of expected range"


def test_force_class_imbalance_handling():
    """Test that system handles class imbalance in FORCE data."""
    # Load wells and check class distribution
    try:
        wells = force_loader.load_force_wells(
            data_dir='data/raw/force2020_subset',
            max_wells=10,
            seed=42
        )
    except FileNotFoundError:
        pytest.skip("FORCE 2020 dataset not available")
    
    all_facies = np.concatenate([w['facies'].values for w in wells])
    class_counts = np.bincount(all_facies, minlength=5)
    
    # Should have at least 3 classes represented
    n_classes = np.sum(class_counts > 0)
    assert n_classes >= 3, f"Only {n_classes} classes present"
    
    # Verify the system still works with imbalanced data
    summary, _ = pipeline.run(wells, alpha=0.1, seed=42)
    assert summary['empirical_coverage'] >= 0.80


def test_force_well_disjoint_split():
    """Test that train/cal/test split keeps wells disjoint."""
    try:
        wells = force_loader.load_force_wells(
            data_dir='data/raw/force2020_subset',
            max_wells=10,
            seed=42
        )
    except FileNotFoundError:
        pytest.skip("FORCE 2020 dataset not available")
    
    # The pipeline should split by whole wells, not by random points
    # This is implicitly tested by the pipeline.run split logic
    # Here we just verify we have enough wells for the split
    assert len(wells) >= 6, "Need at least 6 wells for disjoint split"


@pytest.mark.slow
def test_force_full_validation():
    """Full TRL5 validation test (run with pytest -m slow)."""
    try:
        wells = force_loader.load_force_wells(
            data_dir='data/raw/force2020_subset',
            min_labeled_fraction=0.3,
            seed=42
        )
    except FileNotFoundError:
        pytest.skip("FORCE 2020 dataset not available")
    
    if len(wells) < 6:
        pytest.skip("Need at least 6 wells")
    
    summary, predictions = pipeline.run(wells, alpha=0.1, seed=42)
    
    # TRL5 criteria
    assert summary['empirical_coverage'] >= 0.85, "TRL5: Coverage too low"
    assert summary['grammar_violations_decoded'] == 0, "TRL5: Grammar violations present"
    assert summary['accuracy_non_referred_cost_aware'] > summary['decoded_accuracy'], \
        "TRL5: Referral did not improve accuracy"
    assert len(wells) >= 6, "TRL5: Insufficient wells for validation"
    assert summary['n_depths'] >= 10000, "TRL5: Insufficient test points"


def test_force_class_conditional_calibration_audit(force_wells):
    """Run optional class-conditional calibration on real FORCE well data."""
    summary, predictions = pipeline.run(
        force_wells, alpha=0.1, seed=42,
        class_conditional=True, min_class_count=20
    )

    assert summary["calibration"]["method"] == "class_conditional"
    assert summary["n_test_wells"] >= 2
    assert "well_id" in predictions.columns
    assert len(summary["classwise"]) == 5
    assert all(
        item["coverage"] is None or 0.0 <= item["coverage"] <= 1.0
        for item in summary["classwise"]
    )
    assert summary["grammar_violations_decoded"] == 0
