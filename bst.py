class Node:
    def __init__(self, id: int, nombre: str, descripcion: str, precio: float):
        self.id_producto = id
        self.nombre = nombre
        self.descripcion = descripcion
        self.precio = precio

        self.left = None
        self.right = None

    def __repr__(self):
        return f"{self.id_producto} - {self.nombre} (${self.precio})"

def crear_producto(root, node):
    if root is None:
        return node

    if node.id_producto < root.id_producto:
        root.left = crear_producto(root.left, node)
    else:
        root.right = crear_producto(root.right, node)

    return root


def buscar_producto(root, id_producto):
    if root is None:
        return None 

    if id_producto == root.id_producto:
        return root
    elif id_producto < root.id_producto:
        return buscar_producto(root.left, id_producto)
    else:
        return buscar_producto(root.right, id_producto)