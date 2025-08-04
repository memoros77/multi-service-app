# weather-service/app.py
from flask import Flask, jsonify
import requests
import os
from prometheus_flask_exporter import PrometheusMetrics # <--- 1. IMPORTAR
from opentelemetry.instrumentation.flask import FlaskInstrumentor
from tracer import configure_tracer # <-- Importar nuestra configuración

# Configurar el tracer ANTES de crear la app
configure_tracer()

app = Flask(__name__)
# metrics = PrometheusMetrics(app) # <--- 2. INICIALIZAR #

# Instrumentar la app de Flask automáticamente
FlaskInstrumentor().instrument_app(app)

# Obtenemos la URL del otro servicio desde una variable de entorno
# Docker Compose nos la dará. Por defecto, será esta:
GEOLOCATION_API_URL = os.getenv("GEOLOCATION_API_URL", "http://geolocation-service:5000")

@app.route("/weather/<city_name>", methods=['GET'])
def get_weather(city_name):
    # 1. Llamar al servicio de geolocalización
    geo_response = requests.get(f"{GEOLOCATION_API_URL}/geolocate/{city_name}")

    if geo_response.status_code != 200:
        return jsonify({"error": "Failed to get geolocation data"}), geo_response.status_code

    # 2. Usar los datos de la respuesta para dar un clima (simulado)
    coords = geo_response.json()
    lat = coords.get("lat")
    lon = coords.get("lon")

    # En un caso real, aquí llamaríamos a otra API de clima.
    # Por ahora, simulamos la respuesta.
    return jsonify({
        "city": city_name,
        "report": f"Sunny weather at coordinates: lat={lat}, lon={lon}"
    })

if __name__ == '__main__':
    metrics = PrometheusMetrics(app)
    app.run(debug=True, use_reloader=False, host='0.0.0.0', port=5000)