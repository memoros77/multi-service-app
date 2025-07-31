# geolocation-service/app.py
from flask import Flask, jsonify

app = Flask(__name__)

# Nuestros datos internos
locations = {
    "monterrey": {"lat": 25.6866, "lon": -100.3161},
    "tokyo": {"lat": 35.6762, "lon": 139.6503},
    "paris": {"lat": 48.8566, "lon": 2.3522}
}

@app.route("/geolocate/<city_name>", methods=['GET'])
def geolocate(city_name):
    city = city_name.lower()
    if city in locations:
        return jsonify(locations[city])
    else:
        # Devolvemos un error si no encontramos la ciudad
        return jsonify({"error": "City not found"}), 404

if __name__ == '__main__':
    # Importante: host='0.0.0.0' para que sea accesible desde otros contenedores
    app.run(debug=True, host='0.0.0.0', port=5000)
