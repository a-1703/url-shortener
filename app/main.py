import json
import logging
import os
import random
import string
import time

from fastapi import FastAPI, HTTPException, Request, Response
from fastapi.responses import RedirectResponse
from prometheus_client import (
    CONTENT_TYPE_LATEST,
    Counter,
    Histogram,
    generate_latest,
)
from pydantic import BaseModel

STUDENT = os.getenv("STUDENT_INFO", "Abdulsalam Ahmed - 20232022110")


class JsonFormatter(logging.Formatter):
    def format(self, record):
        return json.dumps({
            "time": self.formatTime(record),
            "level": record.levelname,
            "message": record.getMessage(),
            "student": STUDENT,
        })


handler = logging.StreamHandler()
handler.setFormatter(JsonFormatter())
logger = logging.getLogger("url-shortener")
logger.setLevel(logging.INFO)
logger.addHandler(handler)

app = FastAPI(title="URL Shortener")
urls = {}

REQUESTS = Counter(
    "http_requests_total", "Total requests", ["method", "path", "status"]
)
LATENCY = Histogram(
    "http_request_duration_seconds", "Request latency", ["path"]
)


class UrlIn(BaseModel):
    url: str


@app.middleware("http")
async def track_metrics(request: Request, call_next):
    start = time.time()
    response = await call_next(request)
    route = request.scope.get("route")
    path = route.path if route else request.url.path
    REQUESTS.labels(request.method, path, response.status_code).inc()
    LATENCY.labels(path).observe(time.time() - start)
    return response


@app.get("/health")
def health():
    return {"status": "ok", "urls_stored": len(urls)}


@app.get("/metrics")
def metrics():
    return Response(generate_latest(), media_type=CONTENT_TYPE_LATEST)


@app.post("/shorten")
def shorten(body: UrlIn):
    if not body.url.startswith(("http://", "https://")):
        logger.error(f"Invalid URL rejected: {body.url}")
        raise HTTPException(status_code=400, detail="Invalid URL")
    code = "".join(random.choices(string.ascii_letters + string.digits, k=6))
    urls[code] = body.url
    logger.info(f"Short URL created: {code} -> {body.url}")
    return {"code": code, "short_url": f"/{code}"}


@app.get("/{code}")
def redirect(code: str):
    if code not in urls:
        logger.warning(f"Code not found: {code}")
        raise HTTPException(status_code=404, detail="Not found")
    logger.info(f"Redirecting {code}")
    return RedirectResponse(urls[code])