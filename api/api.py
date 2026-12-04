"""
api.py
======
API REST con Flask para los servicios de inferencia:
  - POST /nlp       -> Clasifica intencion de texto
  - POST /agent     -> Procesa texto con el agente hibrido completo
  - POST /vision    -> Clasifica imagen (simulado con heuristicas)
  - GET  /health    -> Estado del sistema

Autor: Uriel Antonio Alvarez
Curso: MBIA2602 - Proyecto Final
"""

import os
import sys
import json
import base64
from io import BytesIO
from PIL import Image, ImageStat

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from flask import Flask, request, jsonify
from flask_cors import CORS
from src.agent import get_agent
from models.db_access import get_all_products, get_product_by_id, get_product_count, get_user_count

app = Flask(__name__)
CORS(app)

# Inicializar agente
agent = get_agent()

# Modelo visual simulado (en produccion cargaria PyTorch/ResNet50)
VISION_CLASSES = ["computer", "control", "electrical", "measurement", "pneumatic", "tool"]


@app.route("/health", methods=["GET"])
def health_check():
    """Verifica estado del sistema."""
    return jsonify({
        "status": "ok",
        "services": {
            "nlp": "enabled",
            "agent": "enabled",
            "vision": "simulated",
            "inventory": "sqlite_db"
        },
        "products_count": get_product_count(),
        "users_count": get_user_count()
    })


@app.route("/nlp", methods=["POST"])
def nlp_endpoint():
    """
    Clasifica la intencion del texto.
    Body JSON: {"text": "hola busca plc"}
    """
    try:
        data = request.get_json()
        if not data or "text" not in data:
            return jsonify({"error": "Falta campo 'text' en JSON"}), 400

        text = data["text"]
        intent = agent.classify_intent(text)

        return jsonify({
            "text": text,
            "intent": intent,
            "confidence": "medium",
            "mode": "svm_tfidf"
        })
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/agent", methods=["POST"])
def agent_endpoint():
    """
    Procesa entrada con el agente hibrido completo.
    Body JSON: {"text": "busca PLC"}
    """
    try:
        data = request.get_json()
        if not data or "text" not in data:
            return jsonify({"error": "Falta campo 'text' en JSON"}), 400

        text = data["text"]
        result = agent.process(text)

        return jsonify({
            "input": text,
            "intent": result["intent"],
            "layer": result["layer"],
            "response": result["response"],
            "action": result.get("action", ""),
            "timestamp": result["timestamp"]
        })
    except Exception as e:
        return jsonify({"error": str(e), "text": data.get("text", "") if data else ""}), 500


@app.route("/vision", methods=["POST"])
def vision_endpoint():
    """
    Clasifica una imagen.
    Body: multipart/form-data con campo 'image'
    Retorna clase predicha con probabilidades simuladas.
    """
    try:
        if "image" not in request.files:
            return jsonify({"error": "Falta campo 'image' en form-data"}), 400

        file = request.files["image"]
        img = Image.open(file.stream).convert("RGB")

        # Simulacion de clasificacion visual basada en propiedades de la imagen
        w, h = img.size
        aspect = w / h if h > 0 else 1.0
        brightness = sum(ImageStat.Stat(img).mean) / 3

        import random
        random.seed(int(brightness) + int(aspect * 100))

        # Heuristica simple basada en aspect ratio y brillo
        if aspect < 0.8:
            pred = "pneumatic"
        elif aspect > 1.3:
            pred = "electrical"
        elif brightness < 80:
            pred = "control"
        elif brightness > 180:
            pred = "computer"
        else:
            pred = random.choice(VISION_CLASSES)

        probs = {c: random.uniform(0.05, 0.25) for c in VISION_CLASSES}
        probs[pred] = random.uniform(0.45, 0.75)

        # Normalizar
        total = sum(probs.values())
        probs = {k: round(v / total, 3) for k, v in probs.items()}

        return jsonify({
            "class": pred,
            "confidence": probs[pred],
            "probabilities": probs,
            "image_size": "{}x{}".format(w, h),
            "mode": "simulated_cnn"
        })
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/inventory", methods=["GET"])
def inventory_endpoint():
    """Retorna todos los productos del inventario MOCK."""
    try:
        products = get_all_products()
        return jsonify({
            "count": len(products),
            "products": products
        })
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/inventory/<int:product_id>", methods=["GET"])
def product_detail(product_id):
    """Retorna detalle de un producto por ID."""
    try:
        from models.mock_inventory import get_product_by_id
        p = get_product_by_id(product_id)
        if p:
            return jsonify(p)
        return jsonify({"error": "Producto no encontrado"}), 404
    except Exception as e:
        return jsonify({"error": str(e)}), 500


if __name__ == "__main__":
    from PIL import ImageStat
    print("="*60)
    print("InventBot API REST")
    print("Endpoints:")
    print("  GET  /health")
    print("  POST /nlp")
    print("  POST /agent")
    print("  POST /vision")
    print("  GET  /inventory")
    print("="*60)
    app.run(host="0.0.0.0", port=5000, debug=False)
