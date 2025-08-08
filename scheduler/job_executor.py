import logging
import time
import asyncio
from typing import Dict
from metrics.prometheus_exporter import job_failure_counter, job_success_counter
from config.settings import SLACK_WEBHOOK_URL
import httpx

FAILURE_STATE = {}
logger = logging.getLogger(__name__)

async def execute_job(job_name: str, params: Dict):
    async def dummy_job(**kwargs):
        await asyncio.sleep(1)
        if kwargs.get("fail", False):
            raise Exception("Intentional failure")
        print(f"✅ Dummy job executed with {kwargs}")

    registry = {
        "dummy_job": dummy_job
    }

    job_func = registry.get(job_name)
    if not job_func:
        logger.error(f"No job found for: {job_name}")
        return

    start_time = time.time()
    try:
        logger.info(f"[START] {job_name} with {params}")
        await job_func(**params)
        duration = time.time() - start_time
        logger.info(f"[SUCCESS] {job_name} completed in {duration:.2f}s")
        job_success_counter.labels(job=job_name).inc()
        FAILURE_STATE[job_name] = 0
    except Exception as e:
        duration = time.time() - start_time
        logger.exception(f"[FAILURE] {job_name} failed in {duration:.2f}s: {e}")
        job_failure_counter.labels(job=job_name).inc()
        FAILURE_STATE[job_name] = FAILURE_STATE.get(job_name, 0) + 1
        if FAILURE_STATE[job_name] >= 3:
            await notify_slack(job_name, str(e))
            FAILURE_STATE[job_name] = 0

async def notify_slack(job_name: str, error_message: str):
    if not SLACK_WEBHOOK_URL:
        return
    msg = {
        "text": f":warning: *Job Failed 3 Times: {job_name}*\n```{error_message}```"
    }
    try:
        async with httpx.AsyncClient() as client:
            await client.post(SLACK_WEBHOOK_URL, json=msg)
    except Exception as slack_err:
        logger.error(f"Failed to send Slack alert: {slack_err}") 