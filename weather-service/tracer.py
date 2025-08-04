# geolocation-service/tracer.py
from opentelemetry import trace
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import BatchSpanProcessor
from opentelemetry.exporter.otlp.proto.grpc.trace_exporter import OTLPSpanExporter
import os

def configure_tracer():
    # Obtiene el nombre del servicio desde una variable de entorno
    service_name = os.getenv("SERVICE_NAME", "default-service")

    # Configura el proveedor de trazas
    provider = TracerProvider()
    trace.set_tracer_provider(provider)

    # Configura el exportador para enviar trazas al agente de Jaeger
    # La variable JAEGER_AGENT_HOST será inyectada por Kubernetes
    jaeger_agent_host = os.getenv("JAEGER_AGENT_HOST", "localhost")
    otlp_exporter = OTLPSpanExporter(endpoint=f"{jaeger_agent_host}:4317", insecure=True)

    # Procesa y envía los spans (tramos de la traza)
    trace.get_tracer_provider().add_span_processor(
        BatchSpanProcessor(otlp_exporter)
    )