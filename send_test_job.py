# send_test_job.py
import asyncio
import json
import aio_pika

RABBITMQ_URI = "amqp://guest:guest@localhost/"
QUEUE_NAME = "cron_jobs"

async def send_test_job(job_name, params):
    connection = await aio_pika.connect_robust(RABBITMQ_URI)
    async with connection:
        channel = await connection.channel()
        await channel.declare_queue(QUEUE_NAME, durable=True)

        payload = {
            "job_name": job_name,
            "params": params
        }

        await channel.default_exchange.publish(
            aio_pika.Message(
                body=json.dumps(payload).encode(),
                delivery_mode=aio_pika.DeliveryMode.PERSISTENT
            ),
            routing_key=QUEUE_NAME
        )
        print(f"✅ Job '{job_name}' sent with params: {params}")

async def main():
    # Examples
    await send_test_job("dummy_job", {"fail": False})  # ✅ Should pass
    await send_test_job("dummy_job", {"fail": True})   # ❌ Should retry and Slack on 3 fails 

if __name__ == "__main__":
    asyncio.run(main()) 