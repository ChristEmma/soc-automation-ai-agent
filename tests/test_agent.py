from soc_agent.analyzer import Analyzer
from soc_agent.models import Alert, Severity

def test_ransomware_is_high_risk():
    result = Analyzer().analyze(Alert(alert_id="1", title="Possible ransomware detected", severity=Severity.high))
    assert result.risk in {Severity.high, Severity.critical}
    assert result.requires_human_approval

def test_generic_alert_produces_actions():
    result = Analyzer().analyze(Alert(alert_id="2", title="Suspicious event"))
    assert result.recommended_actions
    assert 0 <= result.confidence <= 1
