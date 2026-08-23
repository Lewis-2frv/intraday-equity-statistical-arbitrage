import numpy as np

from crossimpact.strategy import equal_sparse_target


def test_selected_only_neutralization_is_dollar_and_beta_neutral():
    score = np.array([-3.0, -2.0, -1.0, 0.0, 0.4, 1.0, 2.0, 3.0])
    beta = np.array([0.7, 0.8, 0.9, 1.0, 1.05, 1.1, 1.2, 1.3])
    out, selected = equal_sparse_target(score, beta, k=3)
    excluded = sorted(set(range(len(score))) - set(selected.tolist()))
    assert np.allclose(out[excluded], 0.0)
    assert abs(out.sum()) < 1e-7
    assert abs(out @ beta) < 1e-7
    assert np.isclose(np.abs(out).sum(), 1.0)


def test_rank_weighted_target_is_sparse_neutral_and_concentrates_extremes():
    from crossimpact.strategy import rank_sparse_target

    score = np.array([-4.0, -3.0, -2.0, -1.0, 0.5, 1.0, 2.0, 3.0, 4.0])
    # Constant beta makes the beta constraint redundant with dollar neutrality,
    # so the pre-neutralization rank ordering is easy to inspect after projection.
    beta = np.ones_like(score)
    out, selected = rank_sparse_target(score, beta, k=4)
    excluded = sorted(set(range(len(score))) - set(selected.tolist()))
    assert np.allclose(out[excluded], 0.0)
    assert abs(out.sum()) < 1e-7
    assert abs(out @ beta) < 1e-7
    assert np.isclose(np.abs(out).sum(), 1.0)
    # Most extreme tails should carry more absolute weight than inner selected tails.
    assert abs(out[0]) > abs(out[3])
    assert abs(out[8]) > abs(out[5])
