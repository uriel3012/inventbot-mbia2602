"""
agent.py
========
Agente inteligente HIBRIDO para InventBot.

-Arquitectura:
  - Capa REACTIVA: Responde inmediatamente a saludos, despedidas, ayuda.
  - Capa DELIBERATIVA: Analiza la intencion, extrae entidades, planifica
    la consulta al inventario MOCK, ejecuta y genera respuesta.
  - Orquestador: Decide que capa usar segun la intencion.

Autor: Uriel Antonio Alvarez
Curso: MBIA2602 - Proyecto Final
"""

import os
import sys
import json
import pickle
import re
import random
from datetime import datetime

# Agregar raiz del proyecto al path para importar modulos
BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if BASE not in sys.path:
    sys.path.insert(0, BASE)

VECTORIZER_PATH = os.path.join(BASE, "models", "tfidf_vectorizer.pkl")
MODEL_PATH = os.path.join(BASE, "models", "svm_intent_classifier.pkl")

# Cargar modelo NLP
_vectorizer = None
_nlp_model = None

def _load_nlp():
    global _vectorizer, _nlp_model
    if _vectorizer is None:
        with open(VECTORIZER_PATH, "rb") as f:
            _vectorizer = pickle.load(f)
    if _nlp_model is None:
        with open(MODEL_PATH, "rb") as f:
            _nlp_model = pickle.load(f)


class ReactiveLayer:
    """
    Capa reactiva: saludos, despedidas, ayuda, mensajes de error.
    No requiere estado, responde inmediatamente.
    """

    GREETINGS = [
        "Hola! Soy InventBot, tu asistente de inventario. Como puedo ayudarte?",
        "Buenos dias! Estoy listo para ayudarte con consultas de inventario.",
        "Hola! En que puedo asistirte con el inventario hoy?",
    ]

    FAREWELLS = [
        "Hasta luego! Que tengas un excelente dia.",
        "Adios! Recuerda que estoy aqui cuando me necesites.",
        "Nos vemos! Si necesitas algo mas del inventario, aqui estare.",
    ]

    HELP_TEXT = (
        "Puedo ayudarte con estas funciones:\n"
        "  - Buscar productos por nombre (ej: 'busca PLC')\n"
        "  - Buscar por codigo de parte (ej: 'codigo 1756-L71')\n"
        "  - Consultar stock (ej: 'cuanto stock de cilindros')\n"
        "  - Ver productos con bajo stock\n"
        "  - Consultar ubicacion (ej: 'donde esta el multimetro')\n"
        "  - Listar por tipo (ej: 'muestrame los neumaticos')\n"
        "  - Ver historial de movimientos\n"
        "  - Clasificar imagenes de productos"
    )

    ERROR_MSG = (
        "Lo siento, no entendi tu consulta. Intenta ser mas especifico "
        "o escribe 'ayuda' para ver lo que puedo hacer."
    )

    FALLBACKS = [
        "No estoy seguro de entender. Puedes reformular tu pregunta?",
        "Hmm, no capte eso. Prueba con 'ayuda' para ver opciones.",
        "Disculpa, no comprendi. Intenta buscar un producto por nombre o codigo.",
    ]

    def respond(self, state):
        intent = state.get("intent")
        if intent == "SALUDAR":
            return {"response": random.choice(self.GREETINGS), "action": "greet"}
        elif intent == "DESPEDIRSE":
            return {"response": random.choice(self.FAREWELLS), "action": "farewell"}
        elif intent == "AYUDA":
            return {"response": self.HELP_TEXT, "action": "help"}
        elif intent == "NO_CLASIFICADO":
            return {"response": random.choice(self.FALLBACKS), "action": "fallback"}
        return None  # No es reactiva, delegar a deliberativa


class DeliberativeLayer:
    """
    Capa deliberativa: planificacion de consultas al inventario.
    - Entiende la intencion
    - Extrae entidades (nombre, codigo, tipo)
    - Ejecuta la accion correspondiente
    - Genera respuesta contextual
    """

    def __init__(self):
        from models.mock_inventory import (
            get_all_products, get_product_by_name, get_product_by_code,
            get_low_stock, get_products_by_type, get_product_by_id,
            get_operations_by_product
        )
        self.db = {
            "all": get_all_products,
            "by_name": get_product_by_name,
            "by_code": get_product_by_code,
            "low_stock": get_low_stock,
            "by_type": get_products_by_type,
            "by_id": get_product_by_id,
            "operations": get_operations_by_product,
        }

    def _extract_entities(self, text, intent=None):
        """Extrae entidades del texto: nombres de producto, codigos, tipos."""
        entities = {"product_name": None, "code": None, "product_type": None}
        text_lower = text.lower()

        # Lista de stopwords comunes para eliminar
        stopwords = {"el", "la", "los", "las", "de", "del", "un", "una", "con",
                     "por", "en", "busca", "muestrame", "dame", "quiero", "necesito",
                     "donde", "esta", "estan", "cuanto", "hay", "stock", "historial",
                     "codigo", "numero", "parte", "serial", "ubicacion", "tipo", "producto",
                     "del", "al", "para", "me", "te", "lo", "le", "que", "cual",
                     "cuales", "como", "cuando", "ver", "consultar", "revisar", "listar"}

        # Tipos conocidos
        types = ["computer", "control", "electrical", "measurement", "pneumatic", "tool"]
        for t in types:
            if t in text_lower:
                entities["product_type"] = t

        # Extraer palabras como posible nombre de producto
        words = [w for w in re.findall(r'[a-zA-Z0-9]+', text_lower)
                 if w not in stopwords and len(w) > 2]

        # Buscar codigos de parte (patron alfanumerico con guion)
        code_match = re.search(r'[A-Z0-9]+-[A-Z0-9-]+', text.upper())
        if code_match:
            entities["code"] = code_match.group(0)

        # Palabra mas larga (o ultima) como nombre probable
        if words:
            entities["product_name"] = words[-1] if len(words[-1]) > 3 else " ".join(words[-3:])

        return entities

    def _format_product(self, p):
        return "{} ({}): {} unidades en {}".format(
            p["name"], p["part_number"], p["quantity"], p["location"])

    def _format_operation(self, op):
        return "{} | {} | {} unidades | {} | {}".format(
            op["date"], op["operation_type"], op["quantity"],
            op["location"], op["username"])

    def respond(self, state):
        intent = state["intent"]
        text = state.get("text", "")
        entities = self._extract_entities(text, intent)

        result = {"action": intent.lower(), "data": [], "response": ""}

        if intent == "BUSCAR_POR_NOMBRE":
            name = entities.get("product_name") or text
            items = self.db["by_name"](name)
            result["data"] = items
            if items:
                result["response"] = "Encontre {} producto(s):\n".format(len(items)) + "\n".join(
                    "- " + self._format_product(p) for p in items[:10])
            else:
                result["response"] = "No encontre productos con '{}' en el nombre.".format(name)

        elif intent == "BUSCAR_POR_CODIGO":
            code = entities.get("code") or text
            items = self.db["by_code"](code)
            result["data"] = items
            if items:
                result["response"] = "Encontre {} producto(s):\n".format(len(items)) + "\n".join(
                    "- " + self._format_product(p) for p in items[:10])
            else:
                result["response"] = "No encontre productos con codigo '{}'".format(code)

        elif intent == "CONSULTAR_STOCK":
            name = entities.get("product_name") or text
            items = self.db["by_name"](name)
            if items:
                p = items[0]
                result["response"] = (
                    "Producto: {}\nStock actual: {} unidades\n"
                    "Stock minimo: {}\nUbicacion: {}".format(
                        p["name"], p["quantity"], p["min_stock"], p["location"]))
            else:
                all_p = self.db["all"]()
                result["response"] = "No encontre ese producto. Hay {} productos registrados.".format(len(all_p))

        elif intent == "LISTAR_BAJO_STOCK":
            items = self.db["low_stock"]()
            result["data"] = items
            if items:
                result["response"] = "Productos con bajo stock (cantidad <= minimo):\n" + "\n".join(
                    "- {}: {} unidades (min: {})".format(p["name"], p["quantity"], p["min_stock"])
                    for p in items)
            else:
                result["response"] = "No hay productos con bajo stock. Todo esta en niveles optimos."

        elif intent == "CONSULTAR_UBICACION":
            name = entities.get("product_name") or text
            items = self.db["by_name"](name)
            if items:
                p = items[0]
                result["response"] = (
                    "Ubicacion de {}:\n  {}".format(p["name"], p["location"]))
            else:
                result["response"] = "No encontre ese producto para consultar su ubicacion."

        elif intent == "LISTAR_POR_TIPO":
            ptype = entities.get("product_type")
            if ptype:
                items = self.db["by_type"](ptype)
                ptype_display = ptype.title()
                result["data"] = items
                result["response"] = "Productos tipo {} ({} encontrados):\n".format(
                    ptype_display, len(items)) + "\n".join(
                    "- {} ({}): {} uds".format(p["name"], p["part_number"], p["quantity"])
                    for p in items)
            else:
                all_products = self.db["all"]()
                types = sorted(set(p["type"] for p in all_products))
                result["response"] = (
                    "No especificaste el tipo. Tipos disponibles: " + ", ".join(types) +
                    "\nEjemplo: 'muestrame los pneumatic'")

        elif intent == "CONSULTAR_MOVIMIENTOS":
            name = entities.get("product_name") or text
            items = self.db["by_name"](name)
            if items:
                p = items[0]
                ops = self.db["operations"](p["id"])
                result["data"] = ops
                if ops:
                    result["response"] = (
                        "Historial de {} ({} movimientos):\n".format(p["name"], len(ops)) +
                        "\n".join("- " + self._format_operation(o) for o in ops))
                else:
                    result["response"] = "No hay movimientos registrados para {}.".format(p["name"])
            else:
                result["response"] = "No encontre ese producto para consultar movimientos."

        else:
            result["response"] = (
                "Intencion '{}' reconocida pero aun no implemento esa accion. "
                "Escribe 'ayuda' para ver opciones disponibles.".format(intent))

        return result


class InventBotAgent:
    """
    Agente hibrido que coordina capa reactiva y deliberativa.
    """

    def __init__(self):
        _load_nlp()
        self.reactive = ReactiveLayer()
        self.deliberative = DeliberativeLayer()

    def classify_intent(self, text):
        """Clasifica la intencion usando el modelo NLP entrenado."""
        import unicodedata
        t = text.lower()
        t = ''.join(c for c in unicodedata.normalize('NFD', t)
                    if unicodedata.category(c) != 'Mn')
        t = re.sub(r'[^a-z0-9\s]', '', t)
        X = _vectorizer.transform([t])
        pred = _nlp_model.predict(X)[0]
        return pred

    def process(self, text):
        """
        Procesa la entrada del usuario y retorna respuesta.
        """
        timestamp = datetime.now().isoformat()

        try:
            intent = self.classify_intent(text)
        except Exception:
            intent = "NO_CLASIFICADO"

        state = {
            "text": text,
            "intent": intent,
            "timestamp": timestamp,
        }

        # 1. Intentar capa reactiva primero
        response = self.reactive.respond(state)
        if response is not None:
            return {
                **response,
                "intent": intent,
                "layer": "reactive",
                "timestamp": timestamp,
            }

        # 2. Capa deliberativa para todas las demas intenciones
        response = self.deliberative.respond(state)
        return {
            **response,
            "intent": intent,
            "layer": "deliberative",
            "timestamp": timestamp,
        }


# Singleton
_agent = None

def get_agent():
    global _agent
    if _agent is None:
        _agent = InventBotAgent()
    return _agent


if __name__ == "__main__":
    agent = get_agent()
    print("InventBot Agente Hibrido - Demo")
    print("=" * 50)
    tests = [
        "Hola buenos dias",
        "ayuda",
        "Busca PLC",
        "Codigo 1756-L71",
        "cuanto stock de cilindros",
        "donde esta el multimetro",
        "muestrame los pneumatic",
        "bajo stock",
        "historial del servo",
        "adios",
    ]
    for t in tests:
        r = agent.process(t)
        print("\nUsuario: {}".format(t))
        print("Intencion: {} | Capa: {}".format(r["intent"], r["layer"]))
        print("Respuesta: {}".format(r["response"][:120] + "..." if len(r["response"]) > 120 else r["response"]))
