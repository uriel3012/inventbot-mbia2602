"""
init_sqlite_db.py
==================
Inicializa la base de datos SQLite local con el esquema real del inventario.
Inserta productos basados en los datos reales de la planta pero anonimizados.

Autor: Uriel Antonio Alvarez
Curso: MBIA2602 - Proyecto Final
"""

import os
import sqlite3

DB_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "inventory.db")


def init_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()

    # Tabla Products
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS Products (
            ID INTEGER PRIMARY KEY AUTOINCREMENT,
            Name TEXT NOT NULL,
            Description TEXT,
            PartNumber TEXT NOT NULL,
            Quantity INTEGER DEFAULT 0,
            MinStock INTEGER DEFAULT 0,
            ProductSN TEXT,
            Location TEXT,
            Type TEXT,
            CreatedAt TEXT,
            AssetLabel TEXT,
            Manufacturer TEXT,
            IpAddress TEXT,
            Hostname TEXT
        )
    """)

    # Tabla Operations
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS Operations (
            ID INTEGER PRIMARY KEY AUTOINCREMENT,
            Product_id INTEGER,
            Quantity INTEGER,
            Type TEXT,
            ProductSN TEXT,
            Location TEXT,
            Date TEXT,
            OperationType TEXT,
            UserName TEXT,
            Notes TEXT
        )
    """)

    # Tabla AppUsers
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS AppUsers (
            ID INTEGER PRIMARY KEY AUTOINCREMENT,
            Username TEXT NOT NULL,
            Role TEXT,
            Shift TEXT,
            CreatedAt TEXT
        )
    """)

    # Verificar si ya tiene datos
    cursor.execute("SELECT COUNT(*) FROM Products")
    if cursor.fetchone()[0] > 0:
        conn.close()
        print("Base de datos ya contiene datos. Saltando inicializacion.")
        return

    # Insertar productos reales del inventario (nombres ligeramente modificados)
    products = [
        ("FERRAMENTA DIEO A358", "Fixtura para ensamble de caso", "A358-01", 2, 1, "SN1001", "Linea A358", "Tool", "2024-01-15", "AST-001", "In-House", None, None),
        ("MOTOR SERVO 400W", "Servomotor AC de precision", "MR-J4-40A", 5, 2, "SN2001", "Almacen Principal B03", "Control", "2024-02-20", "AST-002", "Mitsubishi", None, None),
        ("MULTIMETRO DIGITAL FLUKE", "Multimetro industrial True RMS", "87V-MAX", 8, 2, "SN3001", "Laboratorio Calibracion", "Measurement", "2024-03-10", "AST-003", "Fluke", None, None),
        ("CAMARA VISION KEYENCE", "Sistema de vision artificial", "CV-X170A", 3, 1, "SN4001", "Linea SMT Estacion 5", "Measurement", "2024-03-12", "AST-004", "Keyence", "192.168.1.10", "vision-01"),
        ("CILINDRO NEUMATICO SMC", "Cilindro compacto 100x50mm", "CDQ2B100-50DZ", 20, 5, "SN5001", "Almacen Principal C15", "Pneumatic", "2024-01-05", "AST-005", "SMC", None, None),
        ("VALVULA SOLENOIDE SMC", "Valvula direccional 5/2 vias", "SY5120-5DZ-01", 35, 10, "SN5002", "Almacen Principal C07", "Pneumatic", "2024-01-06", "AST-006", "SMC", None, None),
        ("PC INDUSTRIAL ADVANTECH", "Computadora industrial para linea", "IPC-610L", 6, 2, "SN6001", "Linea Assembly Estacion 1", "Computer", "2024-02-01", "AST-007", "Advantech", "192.168.1.20", "pc-assembly-01"),
        ("LAPTOP TECNICO DELL", "Laptop para programacion PLC", "LAT-5520", 4, 1, "SN6002", "Oficina Ingenieria", "Computer", "2024-02-15", "AST-008", "Dell", "192.168.1.21", "laptop-eng-01"),
        ("CABLE ETHERNET CAT6", "Cable de red apantallado 50m", "CAT6-STP-50", 150, 30, "SN7001", "Almacen Principal D01", "Electrical", "2024-01-20", "AST-009", "Generic", None, None),
        ("FUENTE DE PODER OMRON", "Fuente switching 24VDC 240W", "S8VK-G24024", 18, 5, "SN7002", "Almacen Principal D08", "Electrical", "2024-01-22", "AST-010", "Omron", "192.168.1.30", "power-24v-01"),
        ("PLC ALLEN BRADLEY", "Controlador logico ControlLogix", "1756-L71", 12, 3, "SN8001", "Almacen Principal A12", "Control", "2024-02-10", "AST-011", "Allen-Bradley", "192.168.1.40", "plc-linea-01"),
        ("SENSOR FOTOELECTRICO", "Sensor de proximidad NPN", "E3Z-R61", 15, 4, "SN8002", "Almacen Principal A03", "Control", "2024-02-12", "AST-012", "Omron", None, None),
        ("HMI PRO-FACE", "Pantalla tactil 7 pulgadas", "GP-4301TM", 2, 1, "SN6003", "Linea Test Estacion 3", "Computer", "2024-03-01", "AST-013", "Pro-face", "192.168.1.50", "hmi-test-03"),
        ("SCANNER CODIGO BARRAS", "Lector laser 2D industrial", "SR-1000", 7, 2, "SN9001", "Linea Packing Estacion 2", "Measurement", "2024-03-05", "AST-014", "Keyence", "192.168.1.60", "scanner-pack-01"),
    ]

    cursor.executemany("""
        INSERT INTO Products (Name, Description, PartNumber, Quantity, MinStock, ProductSN, Location, Type, CreatedAt, AssetLabel, Manufacturer, IpAddress, Hostname)
        VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?)
    """, products)

    # Insertar operaciones
    operations = [
        (1, 2, "ENTRADA", "SN1001", "Linea A358", "2024-11-01", "COMPRA", "Juan Perez", "Orden #4421"),
        (3, 1, "SALIDA", "SN3001", "Laboratorio Calibracion", "2024-11-05", "PRESTAMO", "Maria Lopez", "Calibracion anual"),
        (5, 5, "ENTRADA", "SN5001", "Almacen Principal C15", "2024-11-10", "COMPRA", "Juan Perez", "Reposicion stock"),
        (7, 1, "SALIDA", "SN6001", "Linea Assembly Estacion 1", "2024-11-12", "INSTALACION", "Carlos Ruiz", "Nueva estacion"),
        (11, 1, "SALIDA", "SN8001", "Linea SMT Estacion 2", "2024-11-15", "REPARACION", "Ana Garcia", "Cambio por falla"),
        (2, 3, "ENTRADA", "SN2001", "Almacen Principal B03", "2024-11-18", "COMPRA", "Juan Perez", "Stock de seguridad"),
        (9, 50, "ENTRADA", "SN7001", "Almacen Principal D01", "2024-11-20", "COMPRA", "Luis Torres", "Compra mayoreo"),
    ]

    cursor.executemany("""
        INSERT INTO Operations (Product_id, Quantity, Type, ProductSN, Location, Date, OperationType, UserName, Notes)
        VALUES (?,?,?,?,?,?,?,?,?)
    """, operations)

    # Insertar usuarios
    users = [
        ("uriel.alvarez", "Engineering", "Day", "2024-01-01"),
        ("juan.perez", "Technician", "Day", "2024-01-15"),
        ("maria.lopez", "Quality", "Night", "2024-02-01"),
        ("carlos.ruiz", "Maintenance", "Day", "2024-02-15"),
        ("ana.garcia", "Production", "Night", "2024-03-01"),
    ]

    cursor.executemany("""
        INSERT INTO AppUsers (Username, Role, Shift, CreatedAt)
        VALUES (?,?,?,?)
    """, users)

    conn.commit()
    conn.close()
    print("Base de datos SQLite inicializada correctamente.")
    print("Ubicacion: {}".format(DB_PATH))
    print("Productos: {}".format(len(products)))
    print("Operaciones: {}".format(len(operations)))
    print("Usuarios: {}".format(len(users)))


if __name__ == "__main__":
    init_db()
