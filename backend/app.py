import os
import socket
from flask import Flask, jsonify, request

app = Flask(__name__)

# Credenciales inyectadas vía variables de entorno (AWS SSM / Secrets Manager)
API_USER = os.environ.get("FINLOGIX_USER")
API_PASS = os.environ.get("FINLOGIX_PASS")
API_TOKEN = os.environ.get("FINLOGIX_TOKEN")

LIQUIDACIONES_MOCK = [
    {"id": "LIQ-1001", "transportista": "TransSur Ltda.", "guia": "GD-8841", "monto_clp": 1450000, "estado": "Autorizada"},
    {"id": "LIQ-1002", "transportista": "Logística Biobío", "guia": "GD-8842", "monto_clp": 980000, "estado": "Pendiente"},
    {"id": "LIQ-1003", "transportista": "Cargas Araucanía", "guia": "GD-8843", "monto_clp": 2150000, "estado": "Autorizada"},
]

@app.route("/health", methods=["GET"])
def health():
    return jsonify({
        "status": "ok",
        "service": "LogixPay-API",
        "node": socket.gethostname()
    }), 200

@app.route("/api/v1/auth/login", methods=["POST"])
def login():
    data = request.get_json(silent=True) or {}
    user = data.get("username")
    password = data.get("password")

    if not API_USER or not API_PASS or not API_TOKEN:
        return jsonify({"error": "Configuración de secretos no disponible"}), 500

    if user == API_USER and password == API_PASS:
        return jsonify({"token": API_TOKEN, "message": "Autenticación exitosa"}), 200

    return jsonify({"error": "Credenciales inválidas"}), 401

@app.route("/api/v1/liquidaciones", methods=["GET"])
def get_liquidaciones():
    auth_header = request.headers.get("Authorization", "")
    if not API_TOKEN or auth_header != f"Bearer {API_TOKEN}":
        return jsonify({"error": "No autorizado"}), 401

    return jsonify({
        "node": socket.gethostname(),
        "data": LIQUIDACIONES_MOCK
    }), 200

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)