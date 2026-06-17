import json
from flask import Flask, render_template, redirect, url_for, request, session, jsonify

app = Flask(__name__)
app.secret_key = "mi_clave_secreta_123"

# 🛒 CARRITO EN MEMORIA
carrito = []
pedidos = []
clientes = []

# 🍽️ PLATOS FIJOS
productos_fijos = {
    1: {"nombre": "Lomo Saltado", "precio": 25, "descripcion": "Delicioso plato criollo", "imagen": "1.jpg"},
    2: {"nombre": "Ceviche", "precio": 30, "descripcion": "Pescado fresco con limón", "imagen": "2.jpg"},
    3: {"nombre": "Arroz con Pollo", "precio": 18, "descripcion": "Tradicional plato peruano", "imagen": "3.jpg"},
    4: {"nombre": "Ají de Gallina", "precio": 22, "descripcion": "Crema de ají amarillo", "imagen": "4.jpg"},
    5: {"nombre": "Chaufa de Pollo", "precio": 21, "descripcion": "Arroz salteado chino-peruano", "imagen": "5.jpg"},
    6: {"nombre": "Tallarines Verdes", "precio": 20, "descripcion": "Pasta con albahaca", "imagen": "6.jpg"},
    7: {"nombre": "Seco de Res", "precio": 26, "descripcion": "Carne guisada", "imagen": "7.jpg"},
    8: {"nombre": "Cau Cau", "precio": 22, "descripcion": "Guiso tradicional", "imagen": "8.jpg"},
    9: {"nombre": "Causa Rellena", "precio": 18, "descripcion": "Papa amarilla rellena", "imagen": "9.jpg"},
}

# ---------------- INICIO ----------------
@app.route('/')
def inicio():
    cantidad = sum(item["cantidad"] for item in carrito)

    return render_template(
        'index.html',
        menu=productos_fijos,
        cantidad=cantidad
    )

# ---------------- MENU ----------------
@app.route('/menu')
def menu_page():
    cantidad = sum(item["cantidad"] for item in carrito)

    return render_template(
        'menu.html',
        menu=productos_fijos,
        cantidad=cantidad
    )
# ---------------- ACERCA ----------------
@app.route('/acerca')
def acerca():
    cantidad = sum(item["cantidad"] for item in carrito)
    return render_template('acerca.html', cantidad=cantidad)

# ---------------- LOGIN ----------------
@app.route('/login', methods=['GET', 'POST'])
def login():

    if request.method == 'POST':

        correo = request.form['correo']
        password = request.form['password']

        for cliente in clientes:

            if cliente["correo"] == correo and cliente["password"] == password:

                session['cliente'] = cliente["nombre"]

                return redirect('/')

        return "❌ Correo o contraseña incorrectos"

    cantidad = sum(item["cantidad"] for item in carrito)

    return render_template(
        'login.html',
        cantidad=cantidad
    )
# ---------------- REGISTRO ----------------
@app.route('/registro', methods=['GET', 'POST'])
def registro():

    if request.method == 'POST':

        nombre = request.form['nombre']
        correo = request.form['correo']
        telefono = request.form['telefono']
        password = request.form['password']

        clientes.append({
            "id": len(clientes) + 1,
            "nombre": nombre,
            "correo": correo,
            "telefono": telefono,
            "password": password
        })

        return redirect('/login')

    cantidad = sum(item["cantidad"] for item in carrito)

    return render_template(
        'registro.html',
        cantidad=cantidad
    )

# ---------------- AGREGAR AL CARRITO ----------------
@app.route('/agregar/<int:id>')
def agregar(id):

    producto = productos_fijos.get(id)

    if not producto:
        return "❌ Producto no existe"

    for item in carrito:
        if item["id"] == id:
            item["cantidad"] += 1
            return redirect(request.referrer or '/')

    carrito.append({
        "id": id,
        "nombre": producto["nombre"],
        "precio": producto["precio"],
        "cantidad": 1
    })

    return redirect(request.referrer or '/')

# ---------------- CARRITO ----------------
@app.route('/carrito')
def ver_carrito():

    total = sum(item["precio"] * item["cantidad"] for item in carrito)
    cantidad = sum(item["cantidad"] for item in carrito)

    return render_template(
        'carrito.html',
        carrito=carrito,
        total=total,
        cantidad=cantidad
    )

# ---------------- SUMAR ----------------
@app.route('/sumar/<int:id>')
def sumar(id):
    for item in carrito:
        if item["id"] == id:
            item["cantidad"] += 1
            break
    return redirect(url_for('ver_carrito'))

# ---------------- RESTAR ----------------
@app.route('/restar/<int:id>')
def restar(id):
    for item in carrito:
        if item["id"] == id:
            item["cantidad"] -= 1
            break

    carrito[:] = [item for item in carrito if item["cantidad"] > 0]

    return redirect(url_for('ver_carrito'))

# ---------------- ELIMINAR ----------------
@app.route('/eliminar/<int:id>')
def eliminar(id):
    global carrito
    carrito = [item for item in carrito if item["id"] != id]
    return redirect(url_for('ver_carrito'))

# ---------------- VACIAR ----------------
@app.route('/vaciar')
def vaciar():
    carrito.clear()
    return redirect(url_for('ver_carrito'))
@app.route('/admin')
def admin():

    if not session.get('admin'):
        return redirect('/admin/login')

    total_productos = len(productos_fijos)
    total_pedidos = len(pedidos)
    total_clientes = len(clientes)

    ventas = sum(p["total"] for p in pedidos)

    # estados para gráfico
    pendientes = sum(1 for p in pedidos if p.get("estado") == "Pendiente")
    preparando = sum(1 for p in pedidos if p.get("estado") == "Preparando")
    entregado = sum(1 for p in pedidos if p.get("estado") == "Entregado")

    data_grafico = {
        "pendientes": pendientes,
        "preparando": preparando,
        "entregado": entregado
    }

    return render_template(
        "admin/dashboard.html",
        total_productos=total_productos,
        total_pedidos=total_pedidos,
        total_clientes=total_clientes,
        ventas=ventas,
        pendientes=pendientes,
        preparando=preparando,
        entregado=entregado,
        productos=productos_fijos,
        pedidos=pedidos,
        clientes=clientes,
        data_grafico=data_grafico
    )
@app.route('/api/dashboard')
def api_dashboard():

    pendientes = sum(1 for p in pedidos if p.get("estado") == "Pendiente")
    preparando = sum(1 for p in pedidos if p.get("estado") == "Preparando")
    entregado = sum(1 for p in pedidos if p.get("estado") == "Entregado")

    return jsonify({
        "pendientes": pendientes,
        "preparando": preparando,
        "entregado": entregado,
        "total_pedidos": len(pedidos),
        "total_productos": len(productos_fijos),
        "total_clientes": len(clientes),
        "ventas": sum(p["total"] for p in pedidos)
    })
@app.route('/admin/login', methods=['GET', 'POST'])
def admin_login():

    error = None

    if request.method == 'POST':
        usuario = request.form['usuario']
        password = request.form['password']

        if usuario == "admin" and password == "1234":
            session['admin'] = True
            return redirect('/admin')

        error = "Usuario o contraseña incorrectos"

    return render_template('admin/login.html', error=error)
@app.route('/admin/logout')
def admin_logout():
    session.clear()
    return redirect('/admin/login')
@app.route('/reset')
def reset():
    session.clear()
    return "Sesión borrada"
#-----------------PRODUCTOS----------------
@app.route('/admin/productos')
def admin_productos():

    if not session.get('admin'):
        return redirect('/admin/login')

    return render_template(
        'admin/productos.html',
        productos=productos_fijos
    )
# -------- CREAR PRODUCTO --------
@app.route('/admin/productos/crear', methods=['GET', 'POST'])
def crear_producto():

    if not session.get('admin'):
        return redirect('/admin/login')

    if request.method == 'POST':

        nuevo_id = max(productos_fijos.keys()) + 1

        productos_fijos[nuevo_id] = {
            "nombre": request.form['nombre'],
            "precio": float(request.form['precio']),
            "descripcion": request.form['descripcion'],
            "imagen": request.form['imagen']
        }

        return redirect('/admin/productos')

    return render_template('admin/crear_producto.html')
# -------- ELIMINAR PRODUCTO --------
@app.route('/admin/productos/eliminar/<int:id>')
def eliminar_producto(id):

    if not session.get('admin'):
        return redirect('/admin/login')

    if id in productos_fijos:
        del productos_fijos[id]

    return redirect('/admin/productos')
@app.route('/admin/productos/editar/<int:id>', methods=['GET', 'POST'])
def editar_producto(id):

    if not session.get('admin'):
        return redirect('/admin/login')

    producto = productos_fijos.get(id)

    if not producto:
        return "Producto no encontrado"

    if request.method == 'POST':

        producto["nombre"] = request.form['nombre']
        producto["precio"] = float(request.form['precio'])
        producto["descripcion"] = request.form['descripcion']
        producto["imagen"] = request.form['imagen']

        return redirect('/admin/productos')

    return render_template(
        'admin/editar_producto.html',
        producto=producto,
        id=id
    )

#-------------PEDIDOS----------------------
@app.route('/admin/pedidos')
def admin_pedidos():

    if not session.get('admin'):
        return redirect('/admin/login')

    return render_template(
        'admin/pedidos.html',
        pedidos=pedidos
    )
@app.route('/admin/pedidos/eliminar/<int:id>')
def eliminar_pedido(id):

    if not session.get('admin'):
        return redirect('/admin/login')

    pedidos.pop(id)

    return redirect('/admin/pedidos')
@app.route('/confirmar_pedido')
def confirmar_pedido():

    if not carrito:
        return redirect('/carrito')

    total = sum(item["precio"] * item["cantidad"] for item in carrito)

    productos = ", ".join(
        f'{item["nombre"]} x{item["cantidad"]}'
        for item in carrito
    )

    nuevo_pedido = {
        "id": len(pedidos) + 1,
        "cliente": session.get("cliente", "Invitado"),
        "productos": productos,
        "total": total,
        "estado": "Pendiente"
    }

    pedidos.append(nuevo_pedido)

    carrito.clear()

    return render_template(
        "confirmar.html",
        total=total,
        productos=productos
    )
@app.route('/admin/pedidos/estado/<int:id>', methods=['POST'])
def cambiar_estado(id):

    if not session.get('admin'):
        return redirect('/admin/login')

    estado = request.form['estado']

    for pedido in pedidos:
        if pedido["id"] == id:
            pedido["estado"] = estado
            break

    return redirect('/admin/pedidos')

#-----------CLIENTES---------------------
@app.route('/admin/clientes')
def admin_clientes():

    if not session.get('admin'):
        return redirect('/admin/login')

    return render_template(
        'admin/clientes.html',
        clientes=clientes
    )
@app.route('/admin/clientes/crear', methods=['POST'])
def crear_cliente():

    nombre = request.form['nombre']
    correo = request.form['correo']
    telefono = request.form['telefono']

    clientes.append({
        "id": len(clientes) + 1,
        "nombre": nombre,
        "correo": correo,
        "telefono": telefono
    })

    return redirect('/admin/clientes')
@app.route('/admin/clientes/editar/<int:id>', methods=['GET', 'POST'])
def editar_cliente(id):

    cliente = None

    for c in clientes:
        if c["id"] == id:
            cliente = c
            break

    if not cliente:
        return "Cliente no encontrado"

    if request.method == 'POST':

        cliente["nombre"] = request.form['nombre']
        cliente["correo"] = request.form['correo']
        cliente["telefono"] = request.form['telefono']

        return redirect('/admin/clientes')

    return render_template(
        'admin/editar_cliente.html',
        cliente=cliente
    )
@app.route('/admin/clientes/eliminar/<int:id>')
def eliminar_cliente(id):

    global clientes
    clientes = [c for c in clientes if c["id"] != id]

    return redirect('/admin/clientes')
# ---------------- EJECUTAR ----------------
if __name__ == '__main__':
    app.run(debug=True)