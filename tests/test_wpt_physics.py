import numpy as np
import pytest
from src.models.wpt import WPTModel

@pytest.fixture
def model(): return WPTModel("data/wpt_table2.csv",3.0,.10)

def test_scaling_and_eta():
 a=WPTModel("data/wpt_table2.csv",1.0); b=WPTModel("data/wpt_table2.csv",5.0)
 assert a.power_kw[0] == 1.0 and b.power_kw[0] == 5.0
 assert np.array_equal(a.eta,b.eta)

def test_energy_no_double_efficiency(model):
 d,i,l=model.compute_energy_transfer(2,.8,3600,.2,.9,5)
 assert i == pytest.approx(d/.8) and l == pytest.approx(i-d) and l>0

def test_jensen(model):
 for name in ("good","moderate","severe"):
  m=model.compute_adequacy_metrics(.5,1,model.get_predicted_distribution(name))
  assert m["rho_eff"] > m["rho_mean"]
 probs=np.zeros(8); probs[0]=1
 m=model.compute_adequacy_metrics(.5,1,probs)
 assert m["rho_eff"] == pytest.approx(m["rho_mean"])

def test_quantile(model):
 p=model.get_predicted_distribution("moderate")
 q=[model.power_quantile_kw(p,x) for x in (.05,.1,.2,.5)]
 assert q == sorted(q) and q[0]>=model.p_min_usable_kw

def test_realized_distribution(model):
 p=model.get_predicted_distribution("moderate"); r=model.get_realized_distribution("moderate",True)
 assert not np.array_equal(p,r) and r.sum()==pytest.approx(1)
