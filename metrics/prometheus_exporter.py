# metrics/prometheus_exporter.py
from prometheus_client import Counter, start_http_server

job_success_counter = Counter('job_success_total', 'Total successful job executions', ['job'])
job_failure_counter = Counter('job_failure_total', 'Total failed job executions', ['job'])

def setup_prometheus():
    start_http_server(9100)  # Expose Prometheus metrics at :9100/metrics 