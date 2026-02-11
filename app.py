from flask import Flask, request, jsonify, send_from_directory
import sqlite3
from datetime import datetime

app = Flask(__name__)
DB_NAME = "suarez_tax_group.db"

# ==================== DATABASE ====================
def init_db():
    """Inicializar la base de datos con las tablas necesarias"""
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    
    # Tabla de clientes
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
    
    # Tabla de productos
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS productos (
            codigo TEXT PRIMARY KEY,
            descripcion TEXT NOT NULL,
            precio REAL NOT NULL
        )
    ''')
    
    # Tabla de facturas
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
    
    # Tabla de detalles de factura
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
    
    # Insertar datos de ejemplo si no existen
    cursor.execute("SELECT COUNT(*) FROM clientes")
    if cursor.fetchone()[0] == 0:
        clientes_ejemplo = [
            (100, "Joe Luis Martinez", "2900 N 26 Th Ave Apt 520", "Hollywood, FL", "786-250-2000", ""),
            (101, "Christofer Miguel Andubar", "Av. 90, Calle 3, Bloc 1", "Santo Domingo", "809-455-2542", "cjmicuel@gmail.com")
        ]
        cursor.executemany("INSERT OR IGNORE INTO clientes VALUES (?, ?, ?, ?, ?, ?)", clientes_ejemplo)
    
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
    
    conn.commit()
    conn.close()

def get_db_connection():
    """Obtener conexión a la base de datos"""
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    return conn

# ==================== RUTAS DE ARCHIVOS ESTÁTICOS ====================
@app.route('/')
def index():
    return send_from_directory('.', 'index.html')

@app.route('/<path:filename>')
def static_files(filename):
    return send_from_directory('.', filename)

# ==================== API CLIENTES ====================
@app.route('/api/clientes', methods=['GET'])
def get_clientes():
    """Obtener todos los clientes"""
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM clientes")
    clientes = [dict(row) for row in cursor.fetchall()]
    conn.close()
    return jsonify(clientes)

@app.route('/api/clientes', methods=['POST'])
def add_cliente():
    """Agregar un nuevo cliente"""
    data = request.get_json()
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute('''
        INSERT INTO clientes (nombre, direccion, ciudad, telefono, email)
        VALUES (?, ?, ?, ?, ?)
    ''', (data['nombre'], data.get('direccion', ''), data.get('ciudad', ''), 
          data.get('telefono', ''), data.get('email', '')))
    conn.commit()
    conn.close()
    return jsonify({"message": "Cliente agregado exitosamente"}), 201

@app.route('/api/clientes/<int:id>', methods=['DELETE'])
def delete_cliente(id):
    """Eliminar un cliente"""
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM clientes WHERE id = ?", (id,))
    conn.commit()
    conn.close()
    return jsonify({"message": "Cliente eliminado exitosamente"})

# ==================== API PRODUCTOS ====================
@app.route('/api/productos', methods=['GET'])
def get_productos():
    """Obtener todos los productos"""
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM productos")
    productos = [dict(row) for row in cursor.fetchall()]
    conn.close()
    return jsonify(productos)

@app.route('/api/productos', methods=['POST'])
def add_producto():
    """Agregar un nuevo producto"""
    data = request.get_json()
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute('''
        INSERT INTO productos (codigo, descripcion, precio)
        VALUES (?, ?, ?)
    ''', (data['codigo'], data['descripcion'], data['precio']))
    conn.commit()
    conn.close()
    return jsonify({"message": "Producto agregado exitosamente"}), 201

@app.route('/api/productos/<string:codigo>', methods=['DELETE'])
def delete_producto(codigo):
    """Eliminar un producto"""
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM productos WHERE codigo = ?", (codigo,))
    conn.commit()
    conn.close()
    return jsonify({"message": "Producto eliminado exitosamente"})

# ==================== API FACTURAS ====================
@app.route('/api/facturas', methods=['GET'])
def get_facturas():
    """Obtener todas las facturas"""
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM facturas ORDER BY numero DESC")
    facturas = [dict(row) for row in cursor.fetchall()]
    conn.close()
    return jsonify(facturas)

@app.route('/api/facturas/<int:numero>', methods=['GET'])
def get_factura(numero):
    """Obtener una factura específica con sus detalles"""
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM facturas WHERE numero = ?", (numero,))
    factura = dict(cursor.fetchone()) if cursor.fetchone() else None
    
    if factura:
        cursor.execute("SELECT * FROM detalle_factura WHERE numero_factura = ?", (numero,))
        detalles = [dict(row) for row in cursor.fetchall()]
        factura['detalles'] = detalles
    
    conn.close()
    return jsonify(factura)

@app.route('/api/facturas', methods=['POST'])
def create_factura():
    """Crear una nueva factura"""
    data = request.get_json()
    conn = get_db_connection()
    cursor = conn.cursor()
    
    # Insertar factura principal
    cursor.execute('''
        INSERT INTO facturas (fecha, id_cliente, nombre_cliente, direccion, ciudad, telefono, email, subtotal, impuesto, total, valido_hasta)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    ''', (data['fecha'], data.get('id_cliente'), data.get('nombre_cliente'), 
          data.get('direccion'), data.get('ciudad'), data.get('telefono'), 
          data.get('email'), data['subtotal'], data.get('impuesto', 0), 
          data['total'], data.get('valido_hasta')))
    
    numero_factura = cursor.lastrowid
    
    # Insertar detalles
    for item in data.get('detalles', []):
        cursor.execute('''
            INSERT INTO detalle_factura (numero_factura, codigo_producto, descripcion, cantidad, precio, subtotal)
            VALUES (?, ?, ?, ?, ?, ?)
        ''', (numero_factura, item['codigo'], item['descripcion'], 
              item['cantidad'], item['precio'], item['subtotal']))
    
    conn.commit()
    conn.close()
    return jsonify({"message": "Factura creada exitosamente", "numero": numero_factura}), 201

@app.route('/api/facturas/<int:numero>', methods=['DELETE'])
def delete_factura(numero):
    """Eliminar una factura"""
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM detalle_factura WHERE numero_factura = ?", (numero,))
    cursor.execute("DELETE FROM facturas WHERE numero = ?", (numero,))
    conn.commit()
    conn.close()
    return jsonify({"message": "Factura eliminada exitosamente"})

@app.route('/api/facturas/ultimo-numero', methods=['GET'])
def get_ultimo_numero():
    """Obtener el último número de factura"""
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT MAX(numero) as ultimo FROM facturas")
    resultado = cursor.fetchone()
    conn.close()
    ultimo = resultado['ultimo'] if resultado['ultimo'] else 0
    return jsonify({"ultimo_numero": ultimo + 1})

if __name__ == '__main__':
    init_db()
    app.run(debug=True, port=5000)
