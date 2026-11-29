from pathlib import Path
import numpy as np
import pandas as pd

REGIMES = {
    "good": [0.55, 0.35, 0.10, 0, 0, 0, 0, 0],
    "moderate": [0.20, 0.35, 0.30, 0.15, 0, 0, 0, 0],
    "severe": [0, 0.10, 0.35, 0.30, 0.25, 0, 0, 0],
}

class WPTModel:
    def __init__(self, data_path="data/wpt_table2.csv", nominal_power_kw=3.0, p_min_usable_kw=0.10):
        self.data = pd.read_csv(data_path)
        self.offsets_mm = self.data.offset_mm.to_numpy(dtype=float)
        self.ref_power_kw = self.data.ref_power_kw.to_numpy(dtype=float)
        self.eta = self.data.efficiency_pct.to_numpy(dtype=float) / 100.0
        self.nominal_power_kw = float(nominal_power_kw)
        self.p_min_usable_kw = float(p_min_usable_kw)
        self.power_kw = self.nominal_power_kw * self.ref_power_kw / self.ref_power_kw[0]

    def get_predicted_distribution(self, regime):
        if regime not in REGIMES: raise ValueError(f"Unknown alignment_regime: {regime}")
        return np.asarray(REGIMES[regime], dtype=float)

    def get_realized_distribution(self, regime, error_enabled):
        pred = self.get_predicted_distribution(regime)
        if not error_enabled: return pred.copy()
        out = np.zeros_like(pred)
        for i, mass in enumerate(pred):
            for step, prob in zip((-1, 0, 1), (0.2, 0.6, 0.2)):
                out[np.clip(i + step, 0, len(pred)-1)] += mass * prob
        return out

    def is_usable(self, power_kw): return bool(power_kw >= self.p_min_usable_kw)

    def compute_energy_transfer(self, power_kw, eta, duration_s, current_soc, soc_max, battery_capacity_kwh):
        if not 0 <= eta <= 1: raise ValueError("eta must be in [0, 1]")
        delivered = min(max(0.0, power_kw) * duration_s / 3600.0, max(0.0, (soc_max-current_soc)*battery_capacity_kwh))
        incoming = delivered / eta if eta else 0.0
        return delivered, incoming, incoming-delivered

    def _usable(self, probs):
        p=np.asarray(probs,dtype=float)
        if p.shape != self.power_kw.shape or np.any(p < 0) or not np.isclose(p.sum(),1): raise ValueError("probs must be a normalized distribution matching WPT states")
        mask=self.power_kw >= self.p_min_usable_kw
        mass=float(p[mask].sum())
        if mass <= 0: raise ValueError("No usable states")
        return p[mask]/mass, self.power_kw[mask], float(p[~mask].sum())

    def mean_power_kw(self, probs):
        q,p,_=self._usable(probs); return float(q@p)

    def effective_usable_eta(self, probs):
        """Power-weighted effective battery efficiency, conditional on usable states."""
        q, p, _ = self._usable(probs)
        eta = self.eta[self.power_kw >= self.p_min_usable_kw]
        mean_power = float(q @ p)
        mean_input = float(q @ (p / eta))
        return mean_power / mean_input

    def mean_usable_power_kw(self, probs):
        return self.mean_power_kw(probs)

    def failure_probability(self, probs):
        return self._usable(probs)[2]

    def harmonic_mean_power_kw(self, probs):
        q,p,_=self._usable(probs); return float(1.0/(q@(1.0/p)))

    def power_quantile_kw(self, probs, epsilon):
        if not 0 <= epsilon <= 1: raise ValueError("epsilon must be in [0, 1]")
        q,p,_=self._usable(probs); order=np.argsort(p); c=np.cumsum(q[order]); return float(p[order[min(np.searchsorted(c,epsilon,side="left"),len(p)-1)]])

    def compute_adequacy_metrics(self, demand_kw, num_pads, probs):
        mean=self.mean_power_kw(probs); failure=self.failure_probability(probs); harmonic=self.harmonic_mean_power_kw(probs)
        return {"rho_mean": demand_kw/(num_pads*mean), "rho_eff": demand_kw/(num_pads*harmonic), "failure_prob": failure}
