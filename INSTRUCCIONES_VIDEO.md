# InventBot - Proyecto Final MBIA2602
## Guia de ejecucion y video

### ESTRUCTURA DEL PROYECTO
```
MBIA2602_ProyectoFinal/
├── api/
│   └── api.py              <- Flask API REST
├── web/
│   └── app.py              <- Interfaz Streamlit
├── src/
│   └── agent.py            <- Agente Hibrido
├── models/
│   ├── db_access.py         <- Acceso a SQLite
│   ├── tfidf_vectorizer.pkl <- Modelo NLP
│   ├── svm_intent_classifier.pkl
│   └── metrics.json
├── data/
│   └── images/             <- Dataset visual
├── evidences/
│   ├── nlp_matriz_confusion.png
│   ├── cnn_curvas_entrenamiento.png
│   └── cnn_matriz_confusion.png
├── inventory.db            <- Base de datos SQLite
├── init_sqlite_db.py       <- Inicializador de BD
├── requirements.txt
├── README.md
└── run.bat                 <- Script de ejecucion
```

### INSTALACION
1. Abrir CMD en la carpeta del proyecto
2. Ejecutar: `pip install -r requirements.txt`

### EJECUCION
1. Doble click en `run.bat`
   - Se abrira la API Flask en consola
   - Luego se abrira Streamlit en el navegador
2. En el navegador, veras la interfaz de InventBot

### COMO GRABAR EL VIDEO (5-10 minutos)

#### Escena 1: Introduccion (30 seg)
- Mostrar la carpeta del proyecto
- Mostrar run.bat y explicar: "Este proyecto integra tres componentes de IA"
- Abrir CMD, ejecutar run.bat

#### Escena 2: Tab "Chat" (2-3 min)
Probar estas consultas en orden:
1. "Hola buenos dias" -> saludo reactivo
2. "ayuda" -> lista de funciones
3. "busca PLC ALLEN BRADLEY" -> producto de la BD SQLite
4. "codigo 1756-L71" -> busqueda por numero de parte
5. "muestrame los neumatic" -> listar por tipo
6. "bajo stock" -> productos criticos
7. "donde esta el multimetro" -> ubicacion
8. "historial del servo" -> movimientos
9. "adios" -> despedida

Enfocar la camara en la metadata: "Intencion: BUSCAR_POR_NOMBRE | Capa: deliberativa"

#### Scena 3: Tab "Clasificacion Visual" (1-2 min)
-Subir cualquier imagen PNG/JPG
- Mostrar la clase predicha y el grafico de probabilidades
- Comentar: "Este modulo usa ResNet50 con transfer learning"

#### Escena 4: Tab "Inventario" (1-2 min)
-Mostrar la tabla completa con 14 productos
- Aplicar filtro por tipo: "Pneumatic"
- Mostrar que los productos con bajo stock se resaltan en rojo
- Hacer click en algun producto para ver sus detalles

#### Escena 5: Tab "Metricas" (1 min)
- Mostrar las metricas de NLP y CNN
- Explicar: "NLP 69.3% accuracy con SVM, Vision 80.7% con ResNet50"
- Describir la arquitectura del agente hibrido

#### Escena 6: API REST (1-2 min)
- Abrir CMD o Postman
- Ejecutar: `curl http://localhost:5000/health`
- Ejecutar: `curl -X POST http://localhost:5000/nlp -H "Content-Type: application/json" -d "{\"text\":\"busca PLC\"}"`
- Explicar que la API permite integrar el agente en otras aplicaciones

#### Escena 7: Cierre (30 seg)
- Resumen: "InventBot integra NLP, vision por computadora y un agente hibrido"
- Mostrar el repositorio GitHub
- Mencionar el plan de mejoras futuras

### CONSIDERACIONES IMPORTANTES
- La base de datos SQLite (inventory.db) es LOCAL y persistente
- No requiere conexion a internet (excepto Cloudflare Tunnel para URL publica)
- Los modelos .pkl son pequenos (~30 KB), no pesados como .pth
- El codigo usa la cuenta GitHub PERSONAL (uriel3012), NO la de empresa

### DESPLIEGUE EN LA NUBE (opcional para URL publica)
1. Descargar cloudflared.exe de: https://developers.cloudflare.com/cloudflare-one/connections/connect-networks/downloads/
2. Ejecutar: `cloudflared.exe tunnel --url http://localhost:8501`
3. Copiar la URL generada (ej: https://tortuga-nube.trycloudflare.com)
4. Pegarla en el documento como URL de despliegue

### ENTRGar FINALES
1. Documento PDF (15-20 cuartillas)
2. Video MP4 (5-10 minutos)
3. Enlace GitHub: https://github.com/uriel3012/Proyecto-Final-Desarrollo-de-aplicacion-con-IA
4. URL de la app (Cloudflare Tunnel o Streamlit Cloud)
