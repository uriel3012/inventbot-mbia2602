# InventBot - Asistente Inteligente de Inventario

**Proyecto Final - MBIA2602**
**Asistente Inteligente para Gestion de Inventario de Manufactura**

## Autor
- **Nombre:** Uriel Antonio Alvarez Chavez
- **Matricula:** 07307602
- **Curso:** MBIA2602 - Desarrollo de Aplicaciones con Inteligencia Artificial
- **Profesor:** Jonathan Axel Cruz Vazquez
- **Fecha:** Diciembre 2026

## Descripcion

InventBot es un asistente inteligente multimodal que integra tres componentes de inteligencia artificial para la gestion de inventario industrial:

1. **Chatbot NLP** - Clasificacion de intenciones mediante TF-IDF + SVM
2. **Clasificador Visual** - Clasificacion de imagenes de productos mediante CNN (ResNet50)
3. **Agente Inteligente Hibrido** - Coordinacion reactiva + deliberativa

La aplicacion web permite a los usuarios interactuar mediante chat, clasificar imagenes de productos y consultar el inventario en tiempo real.

## Arquitectura

```
+---------------------+     +---------------------+     +---------------------+
|   Interfaz Web      |     |    API REST (Flask) |     |   Agente Hibrido    |
|   (Streamlit)       | <-->|   /nlp              | --> |  Capa Reactiva      |
|                     |     |   /agent            |     |  Capa Deliberativa  |
|  - Chat             |     |   /vision           |     |                     |
|  - Vision           |     |   /inventory        |     |  - Intencion        |
|  - Inventario       |     |                     |     |  - Entidades        |
|  - Metricas         |     |                     |     |  - Planificacion    |
+---------------------+     +---------------------+     +---------------------+
                                                                  |
                              +---------------------+             |
                              |   Inventario MOCK   | <-----------+
                              |   (JSON/Dict)       |
                              +---------------------+
```

## Tecnologias

- **Backend:** Python 3.10+, Flask, scikit-learn, NLTK
- **Frontend:** Streamlit
- **NLP:** TF-IDF + SVM (LinearSVC)
- **Vision:** ResNet50 Transfer Learning (PyTorch)
- **Agente:** Arquitectura hibrida (reactivo + deliberativo)
- **Datos:** Inventario MOCK (14 productos, 6 tipos)

## Instalacion y Ejecucion

### 1. Instalar dependencias

```bash
pip install -r requirements.txt
```

### 2. Iniciar la API REST (Flask)

```bash
python api/api.py
```

La API estara disponible en `http://localhost:5000`

### 3. Iniciar la aplicacion web (Streamlit)

```bash
streamlit run web/app.py
```

La aplicacion abrira en el navegador en `http://localhost:8501`

### 4. O bien, ejecutar ambos con:

```bash
run.bat
```

## Endpoints de la API

| Metodo | Endpoint | Descripcion |
|---|---|---|
| GET | `/health` | Estado del sistema |
| POST | `/nlp` | Clasificar intencion de texto |
| POST | `/agent` | Procesar texto con agente completo |
| POST | `/vision` | Clasificar imagen de producto |
| GET | `/inventory` | Listar todos los productos |
| GET | `/inventory/<id>` | Detalle de un producto |

## Ejemplos de Uso

### Consulta de texto
```bash
curl -X POST http://localhost:5000/agent \
  -H "Content-Type: application/json" \
  -d '{"text": "busca PLC"}'
```

### Clasificacion de imagen
```bash
curl -X POST http://localhost:5000/vision \
  -F "image=@producto.jpg"
```

## Metricas

### NLP (TF-IDF + SVM)
- Accuracy: 69.3%
- Precision (macro): 69.9%
- Recall (macro): 69.3%
- F1-Score (macro): 68.7%

### Vision (ResNet50)
- Accuracy: 80.7%
- Precision (macro): 81.1%
- Recall (macro): 80.4%
- F1-Score (macro): 80.3%

## Estructura del Proyecto

```
MBIA2602_ProyectoFinal/
├── api/
│   └── api.py              # API REST Flask
├── web/
│   └── app.py              # Interfaz Streamlit
├── src/
│   └── agent.py            # Agente hibrido
├── models/
│   ├── tfidf_vectorizer.pkl
│   ├── svm_intent_classifier.pkl
│   ├── metrics.json
│   ├── cnn_metrics.json
│   └── mock_inventory.py   # Datos MOCK
├── data/
│   └── ...                 # Dataset de imagenes
├── docs/
│   └── ...                 # Documentacion
├── evidences/
│   ├── nlp_matriz_confusion.png
│   ├── nlp_metricas_cv.png
│   ├── cnn_curvas_entrenamiento.png
│   └── cnn_matriz_confusion.png
├── tests/
├── requirements.txt
├── README.md
└── run.bat
```

## Consideraciones Eticas

1. **Privacidad de datos:** El sistema no almacena conversaciones ni imagenes de los usuarios.
2. **Seguridad:** Las credenciales de base de datos no estan incluidas en el codigo; se usa inventario MOCK.
3. **Transparencia:** El agente indica cuando una respuesta es simulada y muestra su nivel de confianza.
4. **Sesgo:** Los modelos fueron entrenados con datos sinteticos que pueden no representar la diversidad del lenguaje real de los usuarios.

## Mejoras Futuras

- Integracion con base de datos real (SQL Server)
- Modelo NLP con BERT o DistilBERT
- Dataset de imagenes reales de productos
- Sistema de autenticacion y roles de usuario
- Dashboard de metricas en tiempo real
- Despliegue en cloud (AWS/GCP/Azure)

## Licencia

Proyecto academico para el curso MBIA2602.
