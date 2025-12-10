from fastapi import FastAPI
import json
import os

from bst import Node, crear_producto, buscar_producto

app = FastAPI()

# Archivos JSON
PRODUCTOS_FILE = "productos.json"
PEDIDOS_FILE = "pedidos.json"

root = None

# Lista de pedidos
class PedidoNode:
    def __init__(self, id_pedido, productos):
        self.id_pedido = id_pedido
        self.productos = productos
        self.next = None

pedidos = None

# Insertar pedidos en la lista
def insertar_pedido(head, nuevo):
    nuevo.next = head
    return nuevo

# JSON
def guardar_productos_en_json():
    productos_list = []

    def traverse(node):
        if node:
            productos_list.append({
                "id": node.id_producto,
                "nombre": node.nombre,
                "descripcion": node.descripcion,
                "precio": node.precio
            })
            traverse(node.left)
            traverse(node.right)

    traverse(root)
    with open(PRODUCTOS_FILE, "w", encoding="utf-8") as f:
        json.dump(productos_list, f)

def guardar_pedidos_en_json():
    lista = []
    actual = pedidos
    while actual is not None:
        lista.append({
            "id_pedido": actual.id_pedido,
            "productos": actual.productos
        })
        actual = actual.next
    with open(PEDIDOS_FILE, "w", encoding="utf-8") as f:
        json.dump(lista, f)

def cargar_productos_json():
    global root
    if not os.path.exists(PRODUCTOS_FILE):
        return

    with open(PRODUCTOS_FILE, "r", encoding="utf-8") as f:
        productos_list = json.load(f)
        for p in productos_list:
            nuevo = Node(p["id"], p["nombre"], p["descripcion"], p["precio"])
            root = crear_producto(root, nuevo)

def cargar_pedidos_json():
    global pedidos
    if not os.path.exists(PEDIDOS_FILE):
        return

    with open(PEDIDOS_FILE, "r", encoding="utf-8") as f:
        lista = json.load(f)
        for p in lista:
            nuevo = PedidoNode(p["id_pedido"], p["productos"])
            pedidos = insertar_pedido(pedidos, nuevo)

# Cargar datos al iniciar
cargar_productos_json()
cargar_pedidos_json()

# Crear producto
@app.post("/productos")
def crear_producto_api(id: int, nombre: str, descripcion: str, precio: float):
    global root
    nuevo = Node(id, nombre, descripcion, precio)
    root = crear_producto(root, nuevo)
    guardar_productos_en_json()
    return {"mensaje": "Producto creado", "id": id}

# Consultar producto
@app.get("/productos/{id_producto}")
def get_producto(id_producto: int):
    producto = buscar_producto(root, id_producto)
    if producto is None:
        return {"error": "Producto no encontrado"}
    return {
        "id": producto.id_producto,
        "nombre": producto.nombre,
        "descripcion": producto.descripcion,
        "precio": producto.precio
    }

# Crear pedido
@app.post("/pedido")
def crear_pedido_api(id_pedido: int, productos: str):
    global pedidos
    lista_ids = [int(x) for x in productos.split(",")]
    nuevo = PedidoNode(id_pedido, lista_ids)
    pedidos = insertar_pedido(pedidos, nuevo)
    guardar_pedidos_en_json()
    return {"mensaje": "Pedido creado", "id_pedido": id_pedido, "productos": lista_ids}

# Consultar pedido por ID
@app.get("/pedido/{id_pedido}")
def consultar_pedido(id_pedido: int):
    actual = pedidos
    while actual is not None:
        if actual.id_pedido == id_pedido:
            return {"id_pedido": actual.id_pedido, "productos": actual.productos}
        actual = actual.next
    return {"error": "Pedido no encontrado"}

# Listar todos los pedidos
@app.get("/pedidos")
def listar_pedidos():
    lista = []
    actual = pedidos
    while actual is not None:
        lista.append({"id_pedido": actual.id_pedido, "productos": actual.productos})
        actual = actual.next
    return lista

# Actualizar pedido
@app.put("/pedido/{id_pedido}")
def actualizar_pedido(id_pedido: int, productos: str):
    lista_ids = [int(x) for x in productos.split(",")]
    actual = pedidos
    while actual is not None:
        if actual.id_pedido == id_pedido:
            actual.productos = lista_ids
            guardar_pedidos_en_json()
            return {"mensaje": "Pedido actualizado"}
        actual = actual.next
    return {"error": "Pedido no encontrado"}

# Eliminar pedido
@app.delete("/pedido/{id_pedido}")
def eliminar_pedido(id_pedido: int):
    global pedidos
    if pedidos is None:
        return {"error": "No hay pedidos"}
    if pedidos.id_pedido == id_pedido:
        pedidos = pedidos.next
        guardar_pedidos_en_json()
        return {"mensaje": "Pedido eliminado"}
    actual = pedidos
    while actual.next is not None:
        if actual.next.id_pedido == id_pedido:
            actual.next = actual.next.next
            guardar_pedidos_en_json()
            return {"mensaje": "Pedido eliminado"}
        actual = actual.next
    return {"error": "Pedido no encontrado"}