"""
db_access.py
============
Acceso a datos con SQLite (base de datos local real).
Reemplaza mock_inventory.py con consultas SQL reales.

Autor: Uriel Antonio Alvarez
Curso: MBIA2602 - Proyecto Final
"""

import os
import sqlite3

DB_PATH = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "inventory.db")


def _get_conn():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def get_all_products():
    conn = _get_conn()
    rows = conn.execute("SELECT * FROM Products").fetchall()
    conn.close()
    return [_row_to_dict(r) for r in rows]


def get_product_by_name(name):
    conn = _get_conn()
    rows = conn.execute(
        "SELECT * FROM Products WHERE Name LIKE ?",
        ("%" + name + "%",)
    ).fetchall()
    conn.close()
    return [_row_to_dict(r) for r in rows]


def get_product_by_code(code):
    conn = _get_conn()
    rows = conn.execute(
        "SELECT * FROM Products WHERE PartNumber LIKE ? OR ProductSN LIKE ? OR AssetLabel LIKE ?",
        ("%" + code + "%", "%" + code + "%", "%" + code + "%")
    ).fetchall()
    conn.close()
    return [_row_to_dict(r) for r in rows]


def get_product_by_id(pid):
    conn = _get_conn()
    row = conn.execute("SELECT * FROM Products WHERE ID = ?", (pid,)).fetchone()
    conn.close()
    return _row_to_dict(row) if row else None


def get_low_stock():
    conn = _get_conn()
    rows = conn.execute("SELECT * FROM Products WHERE Quantity <= MinStock").fetchall()
    conn.close()
    return [_row_to_dict(r) for r in rows]


def get_products_by_type(prod_type):
    conn = _get_conn()
    rows = conn.execute("SELECT * FROM Products WHERE Type = ?", (prod_type.title(),)).fetchall()
    conn.close()
    return [_row_to_dict(r) for r in rows]


def get_operations_by_product(pid):
    conn = _get_conn()
    rows = conn.execute(
        "SELECT * FROM Operations WHERE Product_id = ? ORDER BY Date DESC",
        (pid,)
    ).fetchall()
    conn.close()
    return [_row_to_dict(r) for r in rows]


def get_product_count():
    conn = _get_conn()
    count = conn.execute("SELECT COUNT(*) FROM Products").fetchone()[0]
    conn.close()
    return count


def get_user_count():
    conn = _get_conn()
    count = conn.execute("SELECT COUNT(*) FROM AppUsers").fetchone()[0]
    conn.close()
    return count


def _row_to_dict(row):
    """Convierte sqlite3.Row a diccionario con keys normalizadas."""
    if row is None:
        return None
    mapping = {
        "id": "id", "name": "name", "description": "description",
        "partnumber": "part_number", "quantity": "quantity",
        "minstock": "min_stock", "productsn": "productsn",
        "location": "location", "type": "type",
        "createdat": "createdat", "assetlabel": "assetlabel",
        "manufacturer": "manufacturer", "ipaddress": "ipaddress",
        "hostname": "hostname",
        "product_id": "product_id", "operationtype": "operation_type",
        "username": "username", "notes": "notes", "date": "date",
        "shift": "shift", "role": "role"
    }
    result = {}
    for k in row.keys():
        key = mapping.get(k.lower(), k.lower())
        result[key] = row[k]
    return result


if __name__ == "__main__":
    print("Productos en BD: {}".format(get_product_count()))
    print("Usuarios en BD: {}".format(get_user_count()))
    p = get_product_by_name("PLC")
    print("Buscar 'PLC': {} resultado(s)".format(len(p)))
