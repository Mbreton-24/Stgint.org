let clientesAPI = [];

// Cargar clientes desde el servidor al iniciar
document.addEventListener('DOMContentLoaded', cargarClientes);

async function cargarClientes() {
    try {
        const response = await fetch('/api/clientes');
        clientesAPI = await response.json();
        renderizarTabla();
    } catch (error) {
        console.error('Error al cargar clientes:', error);
    }
}

function renderizarTabla() {
    const tbody = document.querySelector("#tablaClientes tbody");
    tbody.innerHTML = '';
    
    clientesAPI.forEach(cliente => {
        const fila = tbody.insertRow();
        fila.innerHTML = `
            <td>${cliente.id}</td>
            <td contenteditable="true" onblur="actualizarCliente(${cliente.id}, 'nombre', this.innerText)">${cliente.nombre}</td>
            <td contenteditable="true" onblur="actualizarCliente(${cliente.id}, 'direccion', this.innerText)">${cliente.direccion}</td>
            <td contenteditable="true" onblur="actualizarCliente(${cliente.id}, 'ciudad', this.innerText)">${cliente.ciudad}</td>
            <td contenteditable="true" onblur="actualizarCliente(${cliente.id}, 'telefono', this.innerText)">${cliente.telefono}</td>
            <td contenteditable="true" onblur="actualizarCliente(${cliente.id}, 'email', this.innerText)">${cliente.email}</td>
            <td><button class="acciones-btn" onclick="eliminarCliente(${cliente.id})">🗑️</button></td>
        `;
    });
}

async function agregarFila() {
    const nuevoCliente = {
        nombre: "Nuevo Cliente",
        direccion: "",
        ciudad: "",
        telefono: "",
        email: ""
    };
    
    try {
        const response = await fetch('/api/clientes', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(nuevoCliente)
        });
        
        if (response.ok) {
            cargarClientes();
        }
    } catch (error) {
        console.error('Error al agregar cliente:', error);
    }
}

async function eliminarCliente(id) {
    if (confirm('¿Está seguro de eliminar este cliente?')) {
        try {
            const response = await fetch(`/api/clientes/${id}`, {
                method: 'DELETE'
            });
            
            if (response.ok) {
                cargarClientes();
            }
        } catch (error) {
            console.error('Error al eliminar cliente:', error);
        }
    }
}

async function actualizarCliente(id, campo, valor) {
    // Primero obtener el cliente actual
    const cliente = clientesAPI.find(c => c.id === id);
    if (cliente) {
        cliente[campo] = valor;
        
        try {
            await fetch(`/api/clientes/${id}`, {
                method: 'PUT',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify(cliente)
            });
        } catch (error) {
            console.error('Error al actualizar cliente:', error);
        }
    }
}

function borrarUltimaFila() {
    let tabla = document.querySelector("#tablaClientes tbody");
    let filas = tabla.rows;
    if (filas.length > 0) {
        let ultimoId = clientesAPI[clientesAPI.length - 1].id;
        eliminarCliente(ultimoId);
    } else {
        alert("No hay clientes para borrar");
    }
}

function volverMenu() {
    window.location.href = "index.html";
}
