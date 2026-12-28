from __future__ import annotations
import os
from fastapi import FastAPI, HTTPException
from .analyzer import Analyzer
from .models import Alert, AlertResult
from .notifications import Notifier
from .reports import client_report

app = FastAPI(title="SOC Automation AI Agent", version="0.1.0")
analyzer = Analyzer(); notifier = Notifier()

@app.get("/health")
def health():
    return {"status": "ok", "provider": analyzer.provider}

@app.post("/webhook/alerts", response_model=AlertResult)
def ingest(alert: Alert):
    analysis = analyzer.analyze(alert)
    result = AlertResult(alert=alert, analysis=analysis, client_report="")
    result.client_report = client_report(result)
    if os.getenv("NOTIFY_CHANNEL", "none").lower() != "none":
        notifier.send(f"SOC Alert | {analysis.risk.value.upper()} | {alert.title}", result.client_report)
    return result

def main():
    import uvicorn
    uvicorn.run("soc_agent.app:app", host="0.0.0.0", port=int(os.getenv("PORT", "8000")))

if __name__ == "__main__": main()
