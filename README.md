# URL Shortener: Package, Deploy and Observe

ESOF401 Final Project - Abdulsalam Ahmed - 20232022110

A small URL shortener API (Python, FastAPI) that is packaged with Docker, built and tested by GitHub Actions, and observed with Prometheus, Grafana and Loki.

## Endpoints

| Method | Path | Description |
|---|---|---|
| POST | `/shorten` | Create a short code for a URL |
| GET | `/{code}` | Redirect to the original URL |
| GET | `/health` | Application health status |
| GET | `/metrics` | Prometheus metrics |

Logs are written in JSON format (info, warning, error) and include the student name and ID.

## Tools used

| Phase | Tool |
|---|---|
| Packaging | Docker and Docker Compose |
| Deployment (CI/CD) | GitHub Actions |
| Monitoring | Prometheus and Grafana |
| Logging (bonus) | Grafana Loki with Grafana Alloy |

## Project files

- `app/main.py`: the application
- `test_main.py`: automated tests (pytest)
- `Dockerfile`: builds the application image
- `docker-compose.yml`: starts the app, Prometheus, Grafana, Loki and Alloy
- `prometheus.yml`: tells Prometheus to scrape `/metrics`
- `alloy-config.alloy`: collects container logs and sends them to Loki
- `.github/workflows/ci.yml`: pipeline (build, test, package and push image)

## How to run

Requirements: Docker Desktop, Git.

```
git clone https://github.com/a-1703/url-shortener.git
cd url-shortener
docker compose up --build -d
```

| Service | URL |
|---|---|
| Application (Swagger docs) | http://localhost:8000/docs |
| Prometheus | http://localhost:9090 |
| Grafana (admin / admin) | http://localhost:3000 |
| Loki | http://localhost:3100 |

To stop everything:

```
docker compose down
```

## Run the tests locally

```
pip install -r requirements.txt
python -m pytest
```

## Generate traffic (PowerShell)

```
1..30 | % { Invoke-RestMethod -Method Post -Uri http://localhost:8000/shorten -ContentType "application/json" -Body '{"url":"https://google.com"}' | Out-Null }
1..10 | % { try { Invoke-WebRequest -UseBasicParsing http://localhost:8000/abc$_ | Out-Null } catch {} }
```

## Grafana setup

1. Add a Prometheus data source with URL `http://prometheus:9090`.
2. Add a Loki data source with URL `http://loki:3100`.
3. Create a dashboard with these panels:
   - Requests per second: `sum(rate(http_requests_total[1m]))`
   - Average response time: `sum(rate(http_request_duration_seconds_sum[1m])) / sum(rate(http_request_duration_seconds_count[1m]))`

## View logs in Loki (Grafana, Explore)

- All logs: `{service="app"}`
- Warnings only: `{service="app"} |= "WARNING"`
- Errors only: `{service="app"} |= "ERROR"`

## CI/CD pipeline

On every push to `main`, GitHub Actions runs three jobs: build (install dependencies), test (pytest), and package (build the Docker image and push it to GitHub Container Registry).

## AI assistance

I used Claude (AI) to help generate the application code and configuration files, explain concepts, and debug errors. I ran, tested and configured everything on my own machine.