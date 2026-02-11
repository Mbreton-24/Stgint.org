let productosAPI = [];

// Cargar productos desde el servidor al iniciar
document.addEventListener('DOMContentLoaded', cargarProductos);

async function cargarProductos() {
    try {
        const response = await fetch('/api/productos');
        productosAPI = await response.json();
        renderizarTabla();
    } catch (error) {
        console.error('Error al cargar productos:', error);
    }
}

function renderizarTabla() {
    const tbody = document.querySelector("#tablaProductos tbody");
    tbody.innerHTML = '';
    
    productosAPI.forEach(producto => {
        const fila = tbody.insertRow();
        fila.innerHTML = `
            <td>${producto.codigo}</td>
            <td contenteditable="true" onblur="actualizarProducto('${producto.codigo}', 'descripcion', this.innerText)">${producto.descripcion}</td>
            <td contenteditable="true" onblur="actualizarProducto('${producto.codigo}', 'precio', this.innerText)">${producto.precio.toFixed(2)}</td>
            <td><button class="acciones-btn" onclick="eliminarProducto('${producto.codigo}')">🗑️</button></td>
        `;
    });
}

async function agregarFila() {
    // Generar código nuevo
    const ultimoCodigo = productosAPI.length > 0 
        ? parseInt(productosAPI[productosAPI.length - 1].codigo.replace('P', '')) 
        : 0;
    const nuevoCodigo = `P${String(ultimoCodigo + 1).padStart(3, '0')}`;
    
    const nuevoProducto = {
        codigo: nuevoCodigo,
        descripcion: "Nuevo Producto",
        precio: 0
    };
    
    try {
        const response = await fetch('/api/productos', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(nuevoProducto)
        });
        
        if (response.ok) {
            cargarProductos();
        }
    } catch (error) {
        console.error('Error al agregar producto:', error);
    }
}

async function eliminarProducto(codigo) {
    if (confirm('¿Está seguro de eliminar este producto?')) {
        try {
            const response = await fetch(`/api/productos/${codigo}`, {
                method: 'DELETE'
            });
            
            if (response.ok) {
                cargarProductos();
            }
        } catch (error) {
            console.error('Error al eliminar producto:', error);
        }
    }
}

async function actualizarProducto(codigo, campo, valor) {
    const producto = productosAPI.find(p => p.codigo === codigo);
    if (producto) {
        if (campo === 'precio') {
            producto[campo] = parseFloat(valor) || 0;
        } else {
            producto[campo] = valor;
        }
        
        try {
            await fetch(`/api/productos/${codigo}`, {
                method: 'PUT',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify(producto)
            });
        } catch (error) {
            console.error('Error al actualizar producto:', error);
        }
    }
}

function borrarUltimaFila() {
    let tabla = document.querySelector("#tablaProductos tbody");
    let filas = tabla.rows;
    if (filas.length > 0) {
        let ultimoCodigo = productosAPI[productosAPI.length - 1].codigo;
        eliminarProducto(ultimoCodigo);
    } else {
        alert("No hay productos para borrar");
    }
}

function volverMenu() {
    window.location.href = "index.html";
}
