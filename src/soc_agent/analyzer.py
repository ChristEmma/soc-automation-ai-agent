from __future__ import annotations
import json, os
import httpx
from .models import Alert, Analysis, Severity

class Analyzer:
    def __init__(self):
        self.provider = os.getenv("AI_PROVIDER", "rules").lower()
        self.base_url = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434").rstrip("/")
        self.model = os.getenv("OLLAMA_MODEL", "llama3.2")

    def analyze(self, alert: Alert) -> Analysis:
        if self.provider == "ollama":
            try:
                return self._ollama(alert)
            except Exception:
                # Availability of a local model must not stop alert ingestion.
                pass
        return self._rules(alert)

    def _rules(self, alert: Alert) -> Analysis:
        text = f"{alert.title} {alert.description}".lower()
        risk = alert.severity
        actions = ["Conserver les journaux associés", "Vérifier l’actif et l’utilisateur concernés"]
        if any(k in text for k in ["ransomware", "credential theft", "exfiltration", "malware"]):
            risk = Severity.critical if alert.severity in {Severity.high, Severity.critical} else Severity.high
            verdict = "Incident potentiellement sérieux"
            actions += ["Isoler l’actif après validation d’un analyste", "Rechercher les indicateurs dans les autres actifs"]
        elif any(k in text for k in ["failed login", "brute force", "multiple login", "connexion"]):
            verdict = "Activité d’authentification inhabituelle"
            actions += ["Vérifier l’utilisateur", "Contrôler les connexions récentes"]
        else:
            verdict = "Alerte à qualifier"
            actions.append("Corréler avec les événements voisins")
        return Analysis(risk=risk, confidence=0.72, verdict=verdict, explanation="Analyse locale basée sur la sévérité et les indicateurs textuels.", recommended_actions=actions)

    def _ollama(self, alert: Alert) -> Analysis:
        prompt = {"alert": alert.model_dump(mode="json"), "instruction": "Analyse cette alerte SOC. Réponds uniquement en JSON avec risk, confidence, verdict, explanation, recommended_actions, requires_human_approval. Ne propose jamais une action destructive sans validation humaine."}
        response = httpx.post(f"{self.base_url}/api/generate", json={"model": self.model, "prompt": json.dumps(prompt), "format": "json", "stream": False}, timeout=60)
        response.raise_for_status()
        data = response.json(); raw = data.get("response", "{}")
        return Analysis.model_validate_json(raw)
