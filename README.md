# iris-mlops

Système intelligent de classification des fleurs Iris, déployé automatiquement
sur Azure App Service par une chaîne CI/CD GitHub Actions (TP intégrateur MLOps).

## Pipeline

`git push origin main` déclenche :

1. **quality** : Ruff et Black
2. **tests** : Pytest et couverture (en parallèle de `quality`)
3. **sonarqube** : analyse et Quality Gate
4. **training** : entraînement MLflow, sélection du meilleur modèle (F1 macro ≥ 0.90)
5. **performance** : JMeter (20 utilisateurs × 10 itérations ; erreurs ≤ 1 %, P95 ≤ 500 ms)
6. **deploy** : déploiement Azure App Service et smoke tests

Si une étape échoue, la nouvelle version n'est pas déployée.

## Exécution locale

```powershell
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements-dev.txt

python -m app.train
uvicorn app.main:app --port 8000
```

- Documentation de l'API : http://localhost:8000/docs
- MLflow : `mlflow ui --backend-store-uri sqlite:///mlflow.db --port 5000`

Contrôles :

```powershell
ruff check .
black --check .
python -m pytest -v
```

## Endpoints

| Endpoint   | Méthode | Description                          |
|------------|---------|--------------------------------------|
| `/`        | GET     | Accueil                              |
| `/health`  | GET     | Vérification du service et du modèle |
| `/predict` | POST    | Prédiction                           |
| `/metrics` | GET     | Métriques Prometheus                 |
| `/docs`    | GET     | Documentation Swagger                |

## Configuration requise

**Secrets GitHub** : `SONAR_TOKEN`, `SONAR_HOST_URL`, `AZURE_CLIENT_ID`,
`AZURE_TENANT_ID`, `AZURE_SUBSCRIPTION_ID`.

**Variables GitHub** : `AZURE_WEBAPP_NAME`, `AZURE_WEBAPP_URL` (URL HTTPS, sans `/` final).

**SonarQube** : le serveur tourne dans Docker (`localhost:9000`). Le job
`sonarqube` s'exécute donc sur un runner GitHub auto-hébergé, qui doit être
démarré pendant l'exécution du pipeline.

## Monitoring

Renseigner le nom d'hôte Azure dans `monitoring/prometheus.yml`, puis :

```powershell
cd monitoring
docker compose up -d
```

- Prometheus : http://localhost:9090
- Grafana : http://localhost:3000 (source de données : `http://prometheus:9090`)
