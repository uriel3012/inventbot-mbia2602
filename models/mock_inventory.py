"""
mock_inventory.py
=================
Datos MOCK del inventario para el proyecto final.
No conecta a la base de datos real (192.168.200.17).
Usa productos similares a los reales pero anonimizados.
"""

MOCK_PRODUCTS = [
    {"id": 1, "name": "PLC RSLogix 5000", "part_number": "1756-L71", "quantity": 12, "min_stock": 3, "location": "Almacen Principal A12", "type": "Control", "description": "Controlador logico programable Allen-Bradley"},
    {"id": 2, "name": "SERVOMOTOR AC 400W", "part_number": "MR-J4-40A", "quantity": 5, "min_stock": 2, "location": "Almacen Principal B03", "type": "Control", "description": "Servomotor Mitsubishi con driver integrado"},
    {"id": 3, "name": "MULTIMETRO DIGITAL", "part_number": "FLUKE-87V", "quantity": 8, "min_stock": 2, "location": "Laboratorio Calibracion", "type": "Measurement", "description": "Multimetro industrial True RMS"},
    {"id": 4, "name": "CAMARA VISION CV-X", "part_number": "CV-X170A", "quantity": 3, "min_stock": 1, "location": "Linea SMT Estacion 5", "type": "Measurement", "description": "Sistema de vision artificial Keyence"},
    {"id": 5, "name": "CILINDRO NEUMATICO 100mm", "part_number": "CDQ2B100-50DZ", "quantity": 20, "min_stock": 5, "location": "Almacen Principal C15", "type": "Pneumatic", "description": "Cilindro compacto SMC con detector de posicion"},
    {"id": 6, "name": "VALVULA SOLENOIDE 5/2", "part_number": "SY5120-5DZ-01", "quantity": 35, "min_stock": 10, "location": "Almacen Principal C07", "type": "Pneumatic", "description": "Valvula solenoide para control neumatico"},
    {"id": 7, "name": "PC INDUSTRIAL PANEL", "part_number": "IPC-610L", "quantity": 6, "min_stock": 2, "location": "Linea Assembly Estacion 1", "type": "Computer", "description": "PC industrial para estaciones de trabajo"},
    {"id": 8, "name": "LAPTOP TECNICO", "part_number": "DELL-LAT-5520", "quantity": 4, "min_stock": 1, "location": "Oficina Ingenieria", "type": "Computer", "description": "Laptop para programacion de PLC y diagnostico"},
    {"id": 9, "name": "CABLE ETHERNET CAT6", "part_number": "ETN-CAT6-50M", "quantity": 150, "min_stock": 30, "location": "Almacen Principal D01", "type": "Electrical", "description": "Cable Ethernet industrial 50m apantallado"},
    {"id": 10, "name": "FUENTE DE PODER 24V", "part_number": "S8VK-G24024", "quantity": 18, "min_stock": 5, "location": "Almacen Principal D08", "type": "Electrical", "description": "Fuente de poder Omron 240W 24VDC"},
    {"id": 11, "name": "LLAVE ALLEN 5mm", "part_number": "HA-5MM-LONG", "quantity": 25, "min_stock": 8, "location": "Almacen Herramientas H03", "type": "Tool", "description": "Llave hexagonal larga 5mm"},
    {"id": 12, "name": "TORQUIMETRO DIGITAL", "part_number": "TQ-20NM-DIG", "quantity": 4, "min_stock": 1, "location": "Laboratorio Calibracion", "type": "Tool", "description": "Torquimetro digital 2-20 Nm calibrado"},
    {"id": 13, "name": "SENSOR FOTOELECTRICO", "part_number": "E3Z-R61", "quantity": 15, "min_stock": 4, "location": "Almacen Principal A03", "type": "Control", "description": "Sensor fotolectrico Omron tipo reflex"},
    {"id": 14, "name": "HMI PRO-FACE 7", "part_number": "GP-4301TM", "quantity": 2, "min_stock": 1, "location": "Linea Test Estacion 3", "type": "Computer", "description": "Pantalla HMI Pro-face 7 pulgadas"},
]

MOCK_OPERATIONS = [
    {"product_id": 1, "quantity": 2, "type": "ENTRADA", "location": "Almacen Principal A12", "date": "2026-11-01", "operation_type": "COMPRA", "username": "Juan Perez", "notes": "Orden de compra #4421"},
    {"product_id": 3, "quantity": 1, "type": "SALIDA", "location": "Laboratorio Calibracion", "date": "2026-11-05", "operation_type": "PRESTAMO", "username": "Maria Lopez", "notes": "Prestamo para calibracion"},
    {"product_id": 5, "quantity": 5, "type": "ENTRADA", "location": "Almacen Principal C15", "date": "2026-11-10", "operation_type": "COMPRA", "username": "Juan Perez", "notes": "Reposicion stock"},
    {"product_id": 7, "quantity": 1, "type": "SALIDA", "location": "Linea Assembly Estacion 1", "date": "2026-11-12", "operation_type": "INSTALACION", "username": "Carlos Ruiz", "notes": "Instalacion en nueva estacion"},
    {"product_id": 1, "quantity": 1, "type": "SALIDA", "location": "Linea SMT Estacion 2", "date": "2026-11-15", "operation_type": "REPARACION", "username": "Ana Garcia", "notes": "Cambio por falla"},
]


def get_all_products():
    return MOCK_PRODUCTS


def get_product_by_name(name):
    name_lower = name.lower()
    return [p for p in MOCK_PRODUCTS if name_lower in p["name"].lower()]


def get_product_by_code(code):
    code_upper = code.upper()
    return [p for p in MOCK_PRODUCTS if code_upper in p["part_number"].upper()]


def get_product_by_serial(serial):
    return [p for p in MOCK_PRODUCTS if serial.upper() in str(p.get("serial", "")).upper()]


def get_product_by_asset(asset):
    return [p for p in MOCK_PRODUCTS if asset.upper() in str(p.get("asset_label", "")).upper()]


def get_product_by_id(pid):
    for p in MOCK_PRODUCTS:
        if p["id"] == pid:
            return p
    return None


def get_low_stock():
    return [p for p in MOCK_PRODUCTS if p["quantity"] <= p["min_stock"]]


def get_products_by_type(prod_type):
    return [p for p in MOCK_PRODUCTS if p["type"].lower() == prod_type.lower()]


def get_operations_by_product(pid):
    return [o for o in MOCK_OPERATIONS if o["product_id"] == pid]
