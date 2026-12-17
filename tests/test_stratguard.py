import numpy as np
import pytest

from stratguard import cli, conformal, decode, pipeline, referral, synthetic


@pytest.fixture(scope="module")
def wells():
    return synthetic.generate_field(12, depth_max=200)


def test_generator_obeys_grammar():
    w = synthetic.generate_well(200, seed=3)
    assert synthetic.violations(w.facies.values) == 0 and set(w.columns) >= {"depth", "GR", "RES", "DEN", "NEU", "facies"}


def test_csv_round_trip(tmp_path):
    w = synthetic.generate_well(30, seed=1)
    synthetic.to_csv(w, tmp_path / "w.csv")
    assert (synthetic.from_csv(tmp_path / "w.csv").facies.values == w.facies.values).all()


def test_conformal_coverage_on_calibrated_scores():
    rng = np.random.default_rng(0)
    P = rng.dirichlet(np.ones(5), 6000)
    y = np.array([rng.choice(5, p=p) for p in P])
    cp = conformal.SplitConformal(0.1).fit(P[:3000], y[:3000])
    assert abs(conformal.coverage(cp.sets(P[3000:]), y[3000:]) - 0.9) < 0.03


def test_sets_never_empty():
    P = np.random.default_rng(1).dirichlet(np.ones(5), 100)
    assert conformal.SplitConformal(0.9).fit(P, P.argmax(1)).sets(P).any(1).all()


def test_viterbi_respects_sets_and_grammar():
    n, K = 60, 5
    rng = np.random.default_rng(2)
    P = rng.dirichlet(np.ones(K), n)
    S = np.ones((n, K), bool)
    S[:, 4] = False                                            # dolomite excluded everywhere
    path = decode.viterbi(P, S, synthetic.GRAMMAR)
    assert (path != 4).all() and synthetic.violations(path) == 0


def test_pipeline_coverage_and_decoding(wells):
    s, d = pipeline.run(wells, alpha=0.1)
    assert s["empirical_coverage"] >= 0.85
    assert s["grammar_violations_decoded"] == 0 and s["decoded_outside_set"] < 0.05 * s["n_depths"]
    assert s["grammar_violations_decoded"] <= s["grammar_violations_base"]
    assert s["accuracy_non_referred_decoded"] >= s["decoded_accuracy"]          # referral removes the uncertain depths
    assert s["accuracy_non_referred_cost_aware"] > s["decoded_accuracy"] + 0.02
    assert s["decoded_accuracy"] >= s["base_accuracy"] - 0.005                  # decoding does not hurt accuracy
    assert 0 <= s["referral_rate"] < 0.6 and d.set_size.min() >= 1


def test_cost_aware_policy_refers_at_least_as_much_near_boundaries(wells):
    s, d = pipeline.run(wells, alpha=0.1)
    assert s["referral_rate_cost_aware"] >= s["referral_rate"] - 1e-9


def test_boundary_mask():
    p = np.array([0] * 20 + [2] * 20)
    m = referral.boundary_mask(p, window=3)
    assert m[18:23].all() and not m[:10].any() and not m[30:].any()


def test_cli(tmp_path):
    cli.main(["run", "--wells", "8", "--depth", "120", "--out", str(tmp_path)])
    assert (tmp_path / "summary.json").exists() and (tmp_path / "predictions.csv").exists()


def test_class_conditional_calibration_reports_rare_class_fallback():
    rng = np.random.default_rng(2026)
    y = np.array([0] * 100 + [1] * 100 + [2] * 5)
    P = rng.dirichlet(np.ones(3), len(y))
    cp = conformal.SplitConformal(
        alpha=0.1, class_conditional=True, min_class_count=20
    ).fit(P, y)

    assert cp.class_counts == {0: 100, 1: 100, 2: 5}
    assert cp.fallback_classes == [2]
    assert cp.class_qhat[2] == cp.qhat
    assert cp.sets(P[:10]).shape == (10, 3)


def test_pipeline_reports_well_and_class_metrics(wells):
    summary, predictions = pipeline.run(wells, alpha=0.1, class_conditional=True)
    expected_test_wells = len(wells) - max(2, (3 * len(wells)) // 4)

    assert summary["n_test_wells"] == expected_test_wells
    assert "well_id" in predictions.columns and "covered" in predictions.columns
    assert len(summary["per_well"]) == expected_test_wells
    assert len(summary["classwise"]) == 5
    assert all(0.0 <= item["coverage"] <= 1.0 for item in summary["per_well"])
