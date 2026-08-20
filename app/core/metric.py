"""
Prometheus metrics for application monitoring.
"""

from prometheus_client import Counter, Gauge, Histogram, Summary, generate_latest

# ============================================
# REQUEST METRICS
# ============================================

# Count requests by endpoint and status
request_counter = Counter(
    "http_requests_total",
    "Total number of HTTP requests",
    ["method", "endpoint", "status_code"]
)

# Request duration
request_duration = Histogram(
    "http_request_duration_seconds",
    "HTTP request duration in seconds",
    ["method", "endpoint"],
    buckets=[0.1, 0.5, 1.0, 2.0, 5.0, 10.0]
)

# Currently active requests
active_requests = Gauge(
    "http_active_requests",
    "Number of currently active HTTP requests"
)

# ============================================
# DATABASE METRICS
# ============================================

# Database query duration
db_query_duration = Histogram(
    "db_query_duration_seconds",
    "Database query duration in seconds",
    ["operation"],
    buckets=[0.01, 0.05, 0.1, 0.5, 1.0, 2.0]
)

# Database pool connections
db_pool_connections = Gauge(
    "db_pool_connections",
    "Number of database pool connections"
)

# Database errors
db_errors = Counter(
    "db_errors_total",
    "Total number of database errors",
    ["operation"]
)

# ============================================
# CACHE METRICS
# ============================================

# Cache hits and misses
cache_hits = Counter(
    "cache_hits_total",
    "Total number of cache hits",
    ["cache_name"]
)

cache_misses = Counter(
    "cache_misses_total",
    "Total number of cache misses",
    ["cache_name"]
)

# Cache size
cache_size = Gauge(
    "cache_size_bytes",
    "Size of cache in bytes",
    ["cache_name"]
)

# ============================================
# QUEUE METRICS
# ============================================

# Queue size
queue_size = Gauge(
    "queue_size",
    "Number of items in queue",
    ["queue_name"]
)

# Queue processing duration
queue_processing_duration = Histogram(
    "queue_processing_duration_seconds",
    "Queue item processing duration in seconds",
    ["queue_name"],
    buckets=[0.1, 0.5, 1.0, 5.0, 10.0, 30.0]
)

# Queue errors
queue_errors = Counter(
    "queue_errors_total",
    "Total number of queue processing errors",
    ["queue_name"]
)

# ============================================
# LLM METRICS
# ============================================

# LLM token usage
llm_tokens_used = Counter(
    "llm_tokens_used_total",
    "Total number of tokens used",
    ["model", "type"]  # type: prompt, completion
)

# LLM request duration
llm_request_duration = Histogram(
    "llm_request_duration_seconds",
    "LLM request duration in seconds",
    ["model"],
    buckets=[0.5, 1.0, 2.0, 5.0, 10.0, 30.0, 60.0]
)

# LLM errors
llm_errors = Counter(
    "llm_errors_total",
    "Total number of LLM errors",
    ["model", "error_type"]
)

# ============================================
# BUSINESS METRICS
# ============================================

# User registration count
user_registrations = Counter(
    "user_registrations_total",
    "Total number of user registrations"
)

# Document upload count
document_uploads = Counter(
    "document_uploads_total",
    "Total number of document uploads",
    ["document_type"]
)

# Chat messages
chat_messages = Counter(
    "chat_messages_total",
    "Total number of chat messages",
    ["role"]  # user, assistant, tool
)

# Tool executions
tool_executions = Counter(
    "tool_executions_total",
    "Total number of tool executions",
    ["tool_name", "status"]  # status: success, error
)

# Active users
active_users = Gauge(
    "active_users",
    "Number of currently active users"
)

# ============================================
# SYSTEM METRICS
# ============================================

# CPU usage
cpu_usage = Gauge(
    "system_cpu_usage_percent",
    "CPU usage percentage"
)

# Memory usage
memory_usage = Gauge(
    "system_memory_usage_bytes",
    "Memory usage in bytes"
)

# Disk usage
disk_usage = Gauge(
    "system_disk_usage_bytes",
    "Disk usage in bytes"
)


def get_metrics():
    """Get all metrics in Prometheus format."""
    return generate_latest()