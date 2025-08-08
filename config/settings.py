import os

RABBITMQ_URI = os.getenv("RABBITMQ_URI", "amqp://guest:guest@localhost/")
RABBITMQ_QUEUE = os.getenv("RABBITMQ_QUEUE", "cron_jobs")
SLACK_WEBHOOK_URL = os.getenv("SLACK_WEBHOOK_URL", "") 