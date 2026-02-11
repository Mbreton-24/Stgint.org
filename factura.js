let clientesAPI = [];
let productosAPI = [];

// Cargar datos desde el servidor al iniciar
document.addEventListener('DOMContentLoaded', async function() {
    await cargarDatos();
    
    // Auto-llenar la fecha actual
    const fechaInput = document.getElementById('fecha');
    if (fechaInput) {
        const hoy = new Date();
        const año = hoy.getFullYear();
        const mes = String(hoy.getMonth() + 1).padStart(2, '0');
        const dia = String(hoy.getDate()).padStart(2, '0');
        fechaInput.value = `${año}-${mes}-${dia}`;
    }
    
    // Auto-generar número de factura
    await generarNumeroFactura();
});

async function cargarDatos() {
    try {
        // Cargar clientes
        const responseClientes = await fetch('/api/clientes');
        clientesAPI = await responseClientes.json();
        
        // Cargar productos
        const responseProductos = await fetch('/api/productos');
        productosAPI = await responseProductos.json();
        
    } catch (error) {
        console.error('Error al cargar datos:', error);
    }
}

async function generarNumeroFactura() {
    try {
        const response = await fetch('/api/facturas/ultimo-numero');
        const data = await response.json();
        const numeroFacturaInput = document.getElementById('numeroFactura');
        if (numeroFacturaInput) {
            numeroFacturaInput.value = data.ultimo_numero;
        }
    } catch (error) {
        console.error('Error al generar número de factura:', error);
    }
}

function agregarFila() {
    let tabla = document.getElementById("tabla-body");
    let fila = tabla.insertRow();

    fila.innerHTML = `
        <td><input type="text" onclick="buscarProductoFila(this)" placeholder="Buscar..."></td>
        <td><input type="text"></td>
        <td><input type="number" value="1" onchange="calcular()"></td>
        <td><input type="number" value="0" onchange="calcular()"></td>
        <td class="subtotal">$0</td>
        <td class="total">$0</td>
        <td><button onclick="borrarFila(this)" class="btn-delete">❌</button></td>
    `;
}

function buscarProductoFila(input) {
    // Abrir modal de productos
    buscarProducto();
}

function calcular() {
    let filas = document.querySelectorAll("#tabla-body tr");
    let subtotalGeneral = 0;

    filas.forEach(fila => {
        let cant = fila.cells[2].children[0].value;
        let precio = fila.cells[3].children[0].value;
        let subtotal = cant * precio;

        fila.querySelector(".subtotal").innerText = `${subtotal}`;
        fila.querySelector(".total").innerText = `${subtotal}`;

        subtotalGeneral += subtotal;
    });

    document.getElementById("subtotal").innerText = subtotalGeneral;
    document.getElementById("impuesto").innerText = 0;
    document.getElementById("total").innerText = subtotalGeneral;
}

// Calcular fecha válida por 2 meses
function calcularValidoHasta() {
    const hoy = new Date();
    hoy.setMonth(hoy.getMonth() + 2);
    const año = hoy.getFullYear();
    const mes = String(hoy.getMonth() + 1).padStart(2, '0');
    const dia = String(hoy.getDate()).padStart(2, '0');
    return `${año}-${mes}-${dia}`;
}

function borrarTodo() {
    if (confirm("¿Borrar toda la factura?")) {
        location.reload();
    }
}

function borrarFila(boton) {
    let fila = boton.closest('tr');
    let tabla = document.getElementById("tabla-body");
    if (tabla.rows.length > 1) {
        fila.remove();
        calcular();
    } else {
        alert("Debe haber al menos una fila en la tabla");
    }
}

async function imprimirFactura() {
    // Actualizar el número de factura y guardarlo
    const numeroFactura = document.getElementById('numeroFactura').value;
    
    // Recopilar datos de la factura
    const facturaData = {
        fecha: document.getElementById('fecha').value,
        nombre_cliente: document.getElementById('nombre').value,
        direccion: document.getElementById('direccion').value,
        ciudad: document.getElementById('ciudad').value,
        telefono: document.getElementById('telefono').value,
        email: document.getElementById('email').value,
        subtotal: parseFloat(document.getElementById("subtotal").innerText),
        impuesto: parseFloat(document.getElementById("impuesto").innerText),
        total: parseFloat(document.getElementById("total").innerText),
        valido_hasta: calcularValidoHasta(),
        detalles: []
    };
    
    // Recopilar detalles de los productos
    let filas = document.querySelectorAll("#tabla-body tr");
    filas.forEach(fila => {
        facturaData.detalles.push({
            codigo: fila.cells[0].children[0].value,
            descripcion: fila.cells[1].children[0].value,
            cantidad: parseInt(fila.cells[2].children[0].value),
            precio: parseFloat(fila.cells[3].children[0].value),
            subtotal: parseFloat(fila.querySelector(".subtotal").innerText)
        });
    });
    
    try {
        // Guardar factura en el servidor
        const response = await fetch('/api/facturas', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(facturaData)
        });
        
        if (response.ok) {
            const data = await response.json();
            console.log('Factura guardada:', data);
        }
    } catch (error) {
        console.error('Error al guardar factura:', error);
    }
    
    // Actualizar la fecha válida hasta (2 meses)
    const validoHastaInput = document.getElementById('validoHasta');
    if (validoHastaInput) {
        validoHastaInput.value = calcularValidoHasta();
    }
    
    window.print();
}

function volverMenu() {
    window.location.href = "index.html";
}

// ==================== FUNCIONES CLIENTES ====================
function buscarCliente() {
    const modal = document.getElementById('modalCliente');
    if (modal) {
        modal.style.display = 'block';
        filtrarClientes();
    }
}

function cerrarModal() {
    const modal = document.getElementById('modalCliente');
    if (modal) {
        modal.style.display = 'none';
    }
}

function filtrarClientes() {
    const input = document.getElementById('buscarClienteInput');
    const filtro = input.value.toLowerCase();
    const tbody = document.getElementById('tablaBusquedaBody');
    
    tbody.innerHTML = '';
    
    clientesAPI.forEach(cliente => {
        if (cliente.nombre.toLowerCase().includes(filtro) || 
            cliente.id.toString().includes(filtro)) {
            const fila = tbody.insertRow();
            fila.innerHTML = `
                <td>${cliente.id}</td>
                <td>${cliente.nombre}</td>
                <td>${cliente.direccion}</td>
                <td>${cliente.ciudad}</td>
                <td>${cliente.telefono}</td>
                <td>${cliente.email}</td>
                <td><button class="btn-seleccionar" onclick="seleccionarCliente(${cliente.id})">Seleccionar</button></td>
            `;
        }
    });
}

function seleccionarCliente(id) {
    const cliente = clientesAPI.find(c => c.id === id);
    if (cliente) {
        document.getElementById('nombre').value = cliente.nombre;
        document.getElementById('email').value = cliente.email;
        document.getElementById('direccion').value = cliente.direccion;
        document.getElementById('ciudad').value = cliente.ciudad;
        document.getElementById('telefono').value = cliente.telefono;
        
        cerrarModal();
    }
}

// ==================== FUNCIONES PRODUCTOS ====================
function buscarProducto() {
    const modal = document.getElementById('modalProducto');
    if (modal) {
        modal.style.display = 'block';
        filtrarProductos();
    }
}

function cerrarModalProducto() {
    const modal = document.getElementById('modalProducto');
    if (modal) {
        modal.style.display = 'none';
    }
}

function filtrarProductos() {
    const input = document.getElementById('buscarProductoInput');
    const filtro = input.value.toLowerCase();
    const tbody = document.getElementById('tablaBusquedaProductoBody');
    
    tbody.innerHTML = '';
    
    productosAPI.forEach(producto => {
        if (producto.codigo.toLowerCase().includes(filtro) || 
            producto.descripcion.toLowerCase().includes(filtro)) {
            const fila = tbody.insertRow();
            fila.innerHTML = `
                <td>${producto.codigo}</td>
                <td>${producto.descripcion}</td>
                <td>${producto.precio.toFixed(2)}</td>
                <td><button class="btn-seleccionar" onclick="seleccionarProducto('${producto.codigo}')">Seleccionar</button></td>
            `;
        }
    });
}

function seleccionarProducto(codigo) {
    const producto = productosAPI.find(p => p.codigo === codigo);
    if (producto) {
        let filas = document.querySelectorAll("#tabla-body tr");
        let filaEncontrada = false;
        
        for (let fila of filas) {
            let codigoInput = fila.cells[0].children[0];
            let descripcionInput = fila.cells[1].children[0];
            let precioInput = fila.cells[3].children[0];
            
            if (!codigoInput.value || !descripcionInput.value) {
                codigoInput.value = producto.codigo;
                descripcionInput.value = producto.descripcion;
                precioInput.value = producto.precio;
                calcular();
                filaEncontrada = true;
                break;
            }
        }
        
        if (!filaEncontrada) {
            agregarFila();
            let ultimaFila = document.querySelectorAll("#tabla-body tr")[document.querySelectorAll("#tabla-body tr").length - 1];
            ultimaFila.cells[0].children[0].value = producto.codigo;
            ultimaFila.cells[1].children[0].value = producto.descripcion;
            ultimaFila.cells[3].children[0].value = producto.precio;
            calcular();
        }
        
        cerrarModalProducto();
    }
}

// Cerrar el modal al hacer clic fuera de él
window.onclick = function(event) {
    const modalCliente = document.getElementById('modalCliente');
    const modalProducto = document.getElementById('modalProducto');
    if (event.target === modalCliente) {
        modalCliente.style.display = 'none';
    }
    if (event.target === modalProducto) {
        modalProducto.style.display = 'none';
    }
}
