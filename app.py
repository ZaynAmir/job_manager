# job_manager/app.py
import asyncio
from fastapi import FastAPI
from scheduler.rabbitmq_listener import consume_jobs
from metrics.prometheus_exporter import setup_prometheus

app = FastAPI()

@app.on_event("startup")
async def startup_event():
    setup_prometheus()
    asyncio.create_task(consume_jobs())

@app.get("/healthz")
async def health_check():
    return {"status": "ok"}
