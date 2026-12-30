import consumer
from agent import validate_pm10

class FakeGraph:
    def invoke(self, state, config=None):
        return validate_pm10(dict(state))

def run(monkeypatch, pm10, status, median, include=True):
    monkeypatch.setattr(consumer, 'validate_event', lambda e: None)
    monkeypatch.setattr(consumer, 'verify_integrity', lambda e: None)
    monkeypatch.setattr(consumer, 'verify_with_registry', lambda e: None)
    payload={'pm10_ug_m3':pm10,'neighbour_status':status,'is_simulation':True}
    if include:
        payload['neighbour_median_pm10_ug_m3']=median
    event={'event_id':'e1','correlation_id':'c1','station_id':'SLUPSK-001','city':'Słupsk','is_simulation':True,'payload':payload}
    return consumer.process_event(event, FakeGraph())['classification']

def test_regional_high_is_valid(monkeypatch):
    assert run(monkeypatch,80.0,'OK',75.0)=='VALID'
def test_isolated_spike_needs_check(monkeypatch):
    assert run(monkeypatch,80.0,'OK',20.0)=='STATISTICAL_CHECK_REQUIRED'
def test_missing_measurement(monkeypatch):
    assert run(monkeypatch,None,'UNKNOWN',None)=='MISSING_MEASUREMENT'
def test_unknown_neighbours(monkeypatch):
    assert run(monkeypatch,80.0,'UNKNOWN',None)=='UNKNOWN'
def test_legacy_event_without_median(monkeypatch):
    assert run(monkeypatch,80.0,'OK',None,include=False)=='STATISTICAL_CHECK_REQUIRED'
