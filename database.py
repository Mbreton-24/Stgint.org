"""
Database module for SQLite connection and operations
Created for Suárez Tax Group application
"""

import sqlite3
from datetime import datetime
from typing import List, Dict, Any, Optional, Tuple

DB_NAME = "suarez_tax_group.db"


def init_database() -> None:
    """Initialize the database with all required tables"""
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    
    # Create clientes table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS clientes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nombre TEXT NOT NULL,
            direccion TEXT,
            ciudad TEXT,
            telefono TEXT,
            email TEXT
        )
    ''')
    
    # Create productos table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS productos (
            codigo TEXT PRIMARY KEY,
            descripcion TEXT NOT NULL,
            precio REAL NOT NULL
        )
    ''')
    
    # Create facturas table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS facturas (
            numero INTEGER PRIMARY KEY AUTOINCREMENT,
            fecha TEXT NOT NULL,
            id_cliente INTEGER,
            nombre_cliente TEXT,
            direccion TEXT,
            ciudad TEXT,
            telefono TEXT,
            email TEXT,
            subtotal REAL,
            impuesto REAL,
            total REAL,
            valido_hasta TEXT,
            FOREIGN KEY (id_cliente) REFERENCES clientes(id)
        )
    ''')
    
    # Create detalle_factura table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS detalle_factura (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            numero_factura INTEGER,
            codigo_producto TEXT,
            descripcion TEXT,
            cantidad INTEGER,
            precio REAL,
            subtotal REAL,
            FOREIGN KEY (numero_factura) REFERENCES facturas(numero),
            FOREIGN KEY (codigo_producto) REFERENCES productos(codigo)
        )
    ''')
    
    # Insert sample data if tables are empty
    insert_sample_data(cursor)
    
    conn.commit()
    conn.close()
    print("✅ Database initialized successfully!")


def insert_sample_data(cursor: sqlite3.Cursor) -> None:
    """Insert sample data into the database"""
    # Insert sample clientes
    cursor.execute("SELECT COUNT(*) FROM clientes")
    if cursor.fetchone()[0] == 0:
        clientes_ejemplo = [
            (100, "Joe Luis Martinez", "2900 N 26 Th Ave Apt 520", "Hollywood, FL", "786-250-2000", ""),
            (101, "Christofer Miguel Andubar", "Av. 90, Calle 3, Bloc 1", "Santo Domingo", "809-455-2542", "cjmicuel@gmail.com")
        ]
        cursor.executemany("INSERT OR IGNORE INTO clientes VALUES (?, ?, ?, ?, ?, ?)", clientes_ejemplo)
        print("✅ Sample clientes inserted")
    
    # Insert sample productos
    cursor.execute("SELECT COUNT(*) FROM productos")
    if cursor.fetchone()[0] == 0:
        productos_ejemplo = [
            ("P001", "Servicio de Tax Return 2024", 150.00),
            ("P002", "Consultoría Fiscal", 75.00),
            ("P003", "Preparación de LLC", 300.00),
            ("P004", "Renewal de LLC", 150.00),
            ("P005", "Certificado de Nacimiento", 50.00)
        ]
        cursor.executemany("INSERT OR IGNORE INTO productos VALUES (?, ?, ?)", productos_ejemplo)
        print("✅ Sample productos inserted")


def get_connection() -> sqlite3.Connection:
    """Get a database connection"""
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    return conn


# ==================== CLIENTES OPERATIONS ====================

def get_all_clientes() -> List[Dict[str, Any]]:
    """Get all clients from the database"""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM clientes")
    clientes = [dict(row) for row in cursor.fetchall()]
    conn.close()
    return clientes


def add_cliente(nombre: str, direccion: str = "", ciudad: str = "", telefono: str = "", email: str = "") -> int:
    """Add a new client to the database"""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute('''
        INSERT INTO clientes (nombre, direccion, ciudad, telefono, email)
        VALUES (?, ?, ?, ?, ?)
    ''', (nombre, direccion, ciudad, telefono, email))
    client_id = cursor.lastrowid
    conn.commit()
    conn.close()
    return client_id


def delete_cliente(cliente_id: int) -> bool:
    """Delete a client from the database"""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM clientes WHERE id = ?", (cliente_id,))
    rows_affected = cursor.rowcount
    conn.commit()
    conn.close()
    return rows_affected > 0


# ==================== PRODUCTOS OPERATIONS ====================

def get_all_productos() -> List[Dict[str, Any]]:
    """Get all products from the database"""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM productos")
    productos = [dict(row) for row in cursor.fetchall()]
    conn.close()
    return productos


def add_producto(codigo: str, descripcion: str, precio: float) -> None:
    """Add a new product to the database"""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute('''
        INSERT INTO productos (codigo, descripcion, precio)
        VALUES (?, ?, ?)
    ''', (codigo, descripcion, precio))
    conn.commit()
    conn.close()


def delete_producto(codigo: str) -> bool:
    """Delete a product from the database"""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM productos WHERE codigo = ?", (codigo,))
    rows_affected = cursor.rowcount
    conn.commit()
    conn.close()
    return rows_affected > 0


# ==================== FACTURAS OPERATIONS ====================

def get_all_facturas() -> List[Dict[str, Any]]:
    """Get all invoices from the database"""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM facturas ORDER BY numero DESC")
    facturas = [dict(row) for row in cursor.fetchall()]
    conn.close()
    return facturas


def get_factura(numero: int) -> Optional[Dict[str, Any]]:
    """Get a specific invoice with its details"""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM facturas WHERE numero = ?", (numero,))
    row = cursor.fetchone()
    
    if not row:
        conn.close()
        return None
    
    factura = dict(row)
    cursor.execute("SELECT * FROM detalle_factura WHERE numero_factura = ?", (numero,))
    factura['detalles'] = [dict(detail) for detail in cursor.fetchall()]
    
    conn.close()
    return factura


def create_factura(
    fecha: str,
    nombre_cliente: str,
    direccion: str = "",
    ciudad: str = "",
    telefono: str = "",
    email: str = "",
    subtotal: float = 0,
    impuesto: float = 0,
    total: float = 0,
    valido_hasta: str = "",
    detalles: List[Dict[str, Any]] = None
) -> int:
    """Create a new invoice"""
    conn = get_connection()
    cursor = conn.cursor()
    
    cursor.execute('''
        INSERT INTO facturas (fecha, id_cliente, nombre_cliente, direccion, ciudad, telefono, email, subtotal, impuesto, total, valido_hasta)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    ''', (fecha, None, nombre_cliente, direccion, ciudad, telefono, email, subtotal, impuesto, total, valido_hasta))
    
    numero_factura = cursor.lastrowid
    
    # Insert invoice details
    if detalles:
        for item in detalles:
            cursor.execute('''
                INSERT INTO detalle_factura (numero_factura, codigo_producto, descripcion, cantidad, precio, subtotal)
                VALUES (?, ?, ?, ?, ?, ?)
            ''', (numero_factura, item.get('codigo'), item.get('descripcion'), 
                  item.get('cantidad', 1), item.get('precio'), item.get('subtotal')))
    
    conn.commit()
    conn.close()
    return numero_factura


def delete_factura(numero: int) -> bool:
    """Delete an invoice"""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM detalle_factura WHERE numero_factura = ?", (numero,))
    cursor.execute("DELETE FROM facturas WHERE numero = ?", (numero,))
    rows_affected = cursor.rowcount
    conn.commit()
    conn.close()
    return rows_affected > 0


def get_next_factura_numero() -> int:
    """Get the next invoice number"""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT MAX(numero) as ultimo FROM facturas")
    resultado = cursor.fetchone()
    conn.close()
    ultimo = resultado['ultimo'] if resultado['ultimo'] else 0
    return ultimo + 1


# ==================== UTILITY FUNCTIONS ====================

def execute_query(query: str, params: Tuple = None) -> List[Dict[str, Any]]:
    """Execute a custom SELECT query"""
    conn = get_connection()
    cursor = conn.cursor()
    if params:
        cursor.execute(query, params)
    else:
        cursor.execute(query)
    results = [dict(row) for row in cursor.fetchall()]
    conn.close()
    return results


def execute_update(query: str, params: Tuple = None) -> int:
    """Execute a custom INSERT, UPDATE, or DELETE query"""
    conn = get_connection()
    cursor = conn.cursor()
    if params:
        cursor.execute(query, params)
    else:
        cursor.execute(query)
    conn.commit()
    rows_affected = cursor.rowcount
    conn.close()
    return rows_affected


def show_tables() -> None:
    """Display all tables in the database"""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
    tables = cursor.fetchall()
    print("\n📊 Database Tables:")
    for table in tables:
        print(f"  - {table['name']}")
    conn.close()


def show_table_contents(table_name: str) -> None:
    """Display contents of a specific table"""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(f"SELECT * FROM {table_name}")
    rows = cursor.fetchall()
    print(f"\n📋 Contents of '{table_name}' table:")
    for row in rows:
        print(f"  {dict(row)}")
    conn.close()


# ==================== MAIN ====================

if __name__ == "__main__":
    # Initialize the database
    init_database()
    
    # Show tables
    show_tables()
    
    # Example queries
    print("\n📋 All clientes:")
    for cliente in get_all_clientes():
        print(f"  {cliente}")
    
    print("\n📋 All productos:")
    for producto in get_all_productos():
        print(f"  {producto}")
