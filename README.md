# SOC Automation AI Agent

> Agent portable pour recevoir des alertes de sécurité, les analyser, produire des rapports client et notifier une équipe SOC.

![Architecture SOC Automation AI Agent](docs/architecture.png)

## Objectif

Les équipes SOC reçoivent des alertes depuis des SIEM, EDR, IDS, firewalls et applications très différents. Ce projet fournit un noyau indépendant de l’outil source : il accepte une alerte standardisée par webhook, évalue le risque, génère un rapport compréhensible et peut notifier le client par e-mail, Microsoft Teams ou Slack.

Le projet n’est pas limité à Gmail et n’est pas lié à un seul fournisseur d’IA.

## Fonctionnement

```text
SIEM / EDR / IDS / Firewall
            ↓ webhook
     SOC Automation Agent
            ↓
   Normalisation + analyse
            ↓
     Rapport technique/client
            ↓
   Email / Teams / Slack
```

Le moteur peut fonctionner avec :

- **règles locales**, sans envoyer de données à un fournisseur IA ;
- **Ollama**, pour un modèle local hébergé chez le client ;
- un adaptateur futur vers OpenAI, Azure OpenAI, Anthropic ou Manus.

## Garde-fous

- L’ingestion d’une alerte ne déclenche aucune action destructive.
- L’isolation d’un poste, le blocage d’une IP ou la désactivation d’un compte restent soumis à validation humaine.
- Les notifications sont désactivées par défaut.
- Les secrets restent dans `.env` et ne doivent jamais être publiés.
- Si Ollama est indisponible, le service revient aux règles locales et continue d’accepter les alertes.

## Installation rapide

```bash
git clone https://github.com/<votre-compte>/soc-automation-ai-agent.git
cd soc-automation-ai-agent
python -m venv .venv
source .venv/bin/activate       # Windows : .venv\\Scripts\\activate
pip install -e .
cp .env.example .env
soc-agent
```

Le service démarre sur `http://localhost:8000`.

```bash
curl http://localhost:8000/health
```

## Recevoir une alerte par webhook

```bash
curl -X POST http://localhost:8000/webhook/alerts \\
  -H 'Content-Type: application/json' \\
  -d '{
    "alert_id": "wazuh-12345",
    "source": "wazuh",
    "title": "Multiple failed logins",
    "description": "Several login attempts were detected from an unusual address.",
    "severity": "high",
    "asset": "WORKSTATION-01",
    "user": "client@example.com",
    "source_ip": "203.0.113.10",
    "indicators": ["203.0.113.10"]
  }'
```

La réponse contient l’analyse, le niveau de risque, la confiance, les actions recommandées et le rapport client.

## Utiliser Ollama localement

Installez Ollama sur le serveur du client, téléchargez un modèle, puis activez le fournisseur local :

```bash
ollama pull llama3.2
```

Dans `.env` :

```dotenv
AI_PROVIDER=ollama
OLLAMA_BASE_URL=http://localhost:11434
OLLAMA_MODEL=llama3.2
```

Le prompt demande une réponse JSON structurée et interdit de proposer une action destructive sans validation humaine. Ollama est particulièrement adapté lorsque les données de sécurité ne doivent pas quitter l’environnement du client.

## Envoyer les rapports

### E-mail

```dotenv
NOTIFY_CHANNEL=email
SMTP_HOST=smtp.example.com
SMTP_PORT=587
SMTP_USER=soc@example.com
SMTP_PASSWORD=secret-local
REPORT_FROM=soc@example.com
REPORT_TO=client@example.com
```

### Microsoft Teams

```dotenv
NOTIFY_CHANNEL=teams
TEAMS_WEBHOOK_URL=https://...
```

### Slack

```dotenv
NOTIFY_CHANNEL=slack
SLACK_WEBHOOK_URL=https://hooks.slack.com/...
```

Ne commitez jamais les valeurs réelles. Pour un déploiement client, utilisez un gestionnaire de secrets.

## Développement

```bash
pip install -e '.[dev]'
pytest -q
```

Architecture du code :

```text
src/soc_agent/
├── app.py            # API FastAPI et webhook
├── models.py         # format d’alerte commun
├── analyzer.py       # règles locales et Ollama
├── reports.py        # rapport client Markdown
└── notifications.py  # e-mail, Teams et Slack
```

## Connecter un outil SOC

Le format du webhook est volontairement simple. Un adaptateur Wazuh, Sentinel, Splunk ou Elastic doit transformer l’événement source en :

```json
{
  "alert_id": "unique-id",
  "source": "name-of-tool",
  "title": "Short alert title",
  "description": "What happened",
  "severity": "low | medium | high | critical",
  "asset": "host-or-service",
  "user": "optional-user",
  "source_ip": "optional-ip",
  "indicators": [],
  "raw_data": {}
}
```

Cette séparation permet de changer de SIEM sans réécrire le moteur de rapport.

## Déploiement

Le projet peut être lancé dans Docker :

```bash
docker build -t soc-automation-ai-agent .
docker run --env-file .env -p 8000:8000 soc-automation-ai-agent
```

En production, ajoutez une authentification au webhook, HTTPS, une base de données d’incidents, une file de messages et un stockage d’audit. Le serveur de développement ne doit pas être exposé directement sur Internet.

## Feuille de route

- adaptateurs Wazuh, Microsoft Sentinel, Splunk et Elastic ;
- déduplication et corrélation de plusieurs alertes ;
- historique des incidents ;
- tableau de bord analyste ;
- validation humaine dans Teams/Slack ;
- modèles de rapports par client ;
- connecteurs Jira, ServiceNow et PagerDuty ;
- authentification HMAC/API key pour les webhooks ;
- mode multi-tenant avec séparation stricte des clients.

## Licence et responsabilité

MIT. Ce projet fournit une base d’automatisation et de reporting ; il ne remplace pas un analyste SOC. Toute action de confinement ou de remédiation doit être validée selon les procédures du client.
