from .models import AlertResult

def client_report(result: AlertResult) -> str:
    a, x = result.alert, result.analysis
    actions = "\n".join(f"- {item}" for item in x.recommended_actions)
    return f"""# Rapport d’alerte SOC\n\n**Alerte :** {a.title}\n**Source :** {a.source}\n**Actif :** {a.asset or 'Non renseigné'}\n**Date :** {a.timestamp.isoformat()}\n**Niveau de risque :** {x.risk.value.upper()}\n**Confiance :** {x.confidence:.0%}\n\n## Résumé\n{x.verdict}\n\n{x.explanation}\n\n## Actions recommandées\n{actions}\n\n> Toute action de blocage, d’isolement ou de désactivation doit être validée par un analyste SOC."""
