"""Reproduce the published trial shortlist and, when available, raw forecast checks.

All calculations operate on the source CSVs, not on manually entered headline values.
The 36-product shortlist is a published summary with three-decimal rounding.
A raw CSV is mandatory for full backtest validation or release.
"""
from pathlib import Path
import numpy as np
import pandas as pd

FIRST = 'units_of_MAE_improvement_first_39_origins'
LAST = 'units_of_MAE_improvement_last_39_origins'
SHORT_NAME = 'forecast-trial-by-product.csv'
RAW_NAME = 'forecast-validation-source.csv'
ORDER = ['Both halves', 'First only', 'Second only', 'Neither']


def resolve_data(name, required=True):
    """Find an exact filename in a Git clone or the Kaggle input mount."""
    local = [Path('data') / name, Path('../data') / name, Path(name)]
    for p in local:
        if p.is_file():
            return p.resolve()
    mounted = Path('/kaggle/input')
    matches = sorted(mounted.rglob(name)) if mounted.exists() else []
    if len(matches) == 1:
        return matches[0]
    if len(matches) > 1:
        raise RuntimeError(f'Ambiguous input name: {name}; select one dataset version.')
    if required:
        raise FileNotFoundError(f'Missing exact published file: {name}')
    return None


def load_shortlist(path):
    s = pd.read_csv(path)
    assert list(s.columns) == ['product_index', FIRST, LAST, 'trial_decision']
    assert len(s) == 36 and s['product_index'].is_unique
    assert set(s['product_index']) == set(range(36))
    assert not s.isna().any().any()
    assert np.isfinite(s[[FIRST,LAST]].to_numpy()).all()
    s = s.copy()
    s['first_win'] = s[FIRST] > 0
    s['last_win'] = s[LAST] > 0
    s['both_win'] = s.first_win & s.last_win
    s['overall_gain'] = s[[FIRST,LAST]].mean(axis=1)
    s['overall_win'] = s.overall_gain > 0
    s['worst_half_gain'] = s[[FIRST,LAST]].min(axis=1)
    s['win_pattern'] = np.select(
        [s.both_win, s.first_win, s.last_win], ORDER[:3], default=ORDER[3])
    # Each source half has 39 origins, so equal weighting is warranted.
    # Three decimal rounding changes the mean by at most 0.0005 units.
    assert (s.overall_gain.abs() > 0.0005).all(), 'Rounding can flip a decision.'
    assert (s[[FIRST,LAST]].abs() > 0.0005).all().all(), 'Rounding can flip a half decision.'
    assert (s.trial_decision == np.where(s.both_win, 'Shadow trial', 'Keep current rule')).all()
    return s


def summary(s):
    return {
        'products': int(len(s)),
        'full_period_wins': int(s.overall_win.sum()),
        'both_halves_wins': int(s.both_win.sum()),
        'excluded_by_consistency': int((s.overall_win & ~s.both_win).sum()),
        'average_mae_improvement_rounded_source': float(s.overall_gain.mean()),
        'pattern_counts': s.win_pattern.value_counts().reindex(ORDER,fill_value=0).astype(int).to_dict(),
        'threshold_sensitivity': {str(t):int((s.worst_half_gain>t).sum()) for t in (0,0.25,0.5,1,2)},
    }


def raw_audit(path,s):
    raw = pd.read_csv(path)
    assert set(raw.columns) == {'origin','product_index','baseline','target','model'}
    assert len(raw) == 2808 and not raw.isna().any().any()
    raw['origin'] = pd.to_datetime(raw['origin'], errors='raise')
    for col in ['product_index','baseline','target','model']:
        raw[col] = pd.to_numeric(raw[col], errors='raise')
    assert np.isfinite(raw[['product_index','baseline','target','model']].to_numpy()).all()
    assert set(raw.product_index) == set(s.product_index)
    assert not raw.duplicated(['origin','product_index']).any()
    dates = pd.DatetimeIndex(sorted(raw.origin.unique()))
    assert dates.equals(pd.date_range('2025-10-01','2025-12-17',freq='D'))
    assert raw.groupby('origin').size().eq(36).all()
    assert raw.groupby('product_index').size().eq(78).all()
    raw['baseline_abs_error'] = (raw.baseline - raw.target).abs()
    raw['model_abs_error'] = (raw.model - raw.target).abs()
    raw['gain'] = raw.baseline_abs_error - raw.model_abs_error
    raw['half'] = np.where(raw.origin <= dates[38], 'first', 'last')
    gains = raw.groupby(['product_index','half']).gain.mean().unstack()
    source = s.set_index('product_index').sort_index()
    np.testing.assert_allclose(gains['first'],source[FIRST],atol=.00050001,rtol=0)
    np.testing.assert_allclose(gains['last'],source[LAST],atol=.00050001,rtol=0)
    raw_overall = raw.groupby('product_index').gain.mean()
    assert (raw_overall.gt(0) == source.overall_win).all()
    assert ((gains['first'].gt(0)&gains['last'].gt(0)) == source.both_win).all()
    nonoverlap = raw[raw.origin.isin(dates[::14])]
    assert len(nonoverlap) == 216
    return {
        'raw_rows': int(len(raw)), 'raw_dates': len(dates),
        'start': str(dates[0].date()), 'end': str(dates[-1].date()),
        'first_half_end': str(dates[38].date()),
        'baseline_mae': float(raw.baseline_abs_error.mean()),
        'model_mae': float(raw.model_abs_error.mean()),
        'nonoverlap_rows': int(len(nonoverlap)),
        'nonoverlap_baseline_mae': float(nonoverlap.baseline_abs_error.mean()),
        'nonoverlap_model_mae': float(nonoverlap.model_abs_error.mean()),
        'nonoverlap_origins': [str(d.date()) for d in dates[::14]],
        'full_period_wins': int(raw_overall.gt(0).sum()),
        'both_halves_wins': int((gains['first'].gt(0)&gains['last'].gt(0)).sum()),
        'shortlist_match': True,
    }
