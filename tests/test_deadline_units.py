import pytest
from src.models.entities import create_task
from src.models.scenario import ScenarioGenerator

def task(distance,kind="service_time_plus_urgency_slack"):
 return create_task(1,100.,distance,True,1.,45.,45.,.2,.05,kind,240.,480.)

@pytest.mark.parametrize("distance",[80.,95.])
def test_deadline(distance):
 t=task(distance); assert t.deadline_s==t.arrival_s+t.min_service_s+240.
 assert t.deadline_s>t.arrival_s+t.min_service_s

def test_bad_deadline_kind():
 with pytest.raises(ValueError,match="Unknown deadline_kind"): task(80.,"other")

def test_crn_determinism():
 a=ScenarioGenerator(9).generate(); b=ScenarioGenerator(9).generate()
 assert a["tasks"]==b["tasks"]
 assert (a["initial_socs"]==b["initial_socs"]).all()
