# geolocation-service/app.py
from flask import Flask, jsonify
import psycopg2
import os
import time
from opentelemetry.instrumentation.flask import FlaskInstrumentor
from tracer import configure_tracer # <-- Importar nuestra configuración

# Configurar el tracer ANTES de crear la app
configure_tracer()

app = Flask(__name__)

# Instrumentar la app de Flask automáticamente
FlaskInstrumentor().instrument_app(app)

# --- Función para conectar a la BD ---
def get_db_connection():
    # Los datos de conexión vienen de las variables de entorno de Docker Compose
    conn = psycopg2.connect(
        host=os.environ.get("POSTGRES_HOST"), # <-- ¡Arreglado!
        database=os.environ.get("POSTGRES_DB"),
        user=os.environ.get("POSTGRES_USER"),
        password=os.environ.get("POSTGRES_PASSWORD")
    )
    return conn

# --- Lógica para inicializar la tabla y los datos ---
def init_db():
    # Pequeña espera para asegurar que el servicio 'db' esté listo
    time.sleep(5)
    conn = get_db_connection()
    cur = conn.cursor()
    # Crear la tabla si no existe
    cur.execute('''
        CREATE TABLE IF NOT EXISTS locations (
            id SERIAL PRIMARY KEY,
            city VARCHAR(50) NOT NULL UNIQUE,
            lat REAL NOT NULL,
            lon REAL NOT NULL
        );
    ''')
    # Insertar datos iniciales si la tabla está vacía
    cur.execute("SELECT COUNT(*) FROM locations;")
    if cur.fetchone()[0] == 0:
        locations_to_insert = [
            ('monterrey', 25.6866, -100.3161),
            ('tokyo', 35.6762, 139.6503),
            ('paris', 48.8566, 2.3522)
        ]
        cur.executemany("INSERT INTO locations (city, lat, lon) VALUES (%s, %s, %s)", locations_to_insert)
    conn.commit()
    cur.close()
    conn.close()

@app.route("/geolocate/<city_name>", methods=['GET'])
def geolocate(city_name):
    conn = get_db_connection()
    cur = conn.cursor()
    # Hacemos una consulta a la base de datos
    cur.execute("SELECT lat, lon FROM locations WHERE city = %s;", (city_name.lower(),))
    location = cur.fetchone()
    cur.close()
    conn.close()

    if location:
        return jsonify({"lat": location[0], "lon": location[1]})
    else:
        return jsonify({"error": "City not found"}), 404

if __name__ == '__main__':
    init_db() # Llama a la función de inicialización antes de arrancar
    app.run(debug=True, host='0.0.0.0', port=5000)