import aio_pika
import asyncio
import json
import logging
from scheduler.job_executor import execute_job
from config.settings import RABBITMQ_URI, RABBITMQ_QUEUE

logger = logging.getLogger(__name__)

async def consume_jobs():
    connection = await aio_pika.connect_robust(RABBITMQ_URI)
    channel = await connection.channel()
    queue = await channel.declare_queue(RABBITMQ_QUEUE, durable=True)

    async with queue.iterator() as queue_iter:
        async for message in queue_iter:
            async with message.process():
                try:
                    payload = json.loads(message.body.decode())
                    job_name = payload.get("job_name")
                    job_args = payload.get("params", {})
                    await execute_job(job_name, job_args)
                except Exception as e:
                    logger.exception("Failed to process job message") 