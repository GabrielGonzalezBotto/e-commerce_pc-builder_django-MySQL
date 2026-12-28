from django.shortcuts import render, redirect, get_object_or_404, get_list_or_404
from django.contrib.auth.decorators import login_required
from tienda.models import Producto
from django.contrib import messages

# Create your views here.

# FUNCIONES DEL CARRITO
@login_required
def ver_carrito(request):
    if 'carrito' not in request.session:
        request.session['carrito'] = {}
    carrito = request.session['carrito']
    total_general = 0
    for item in carrito.values():
        total_general += float(item['precio']) * item['cantidad']
    context = {'carrito': carrito, 'total_general': total_general}
    return render(request, 'carrito/carrito.html', context)

@login_required
def agregar_al_carrito(request, producto_id):
    producto = get_object_or_404(Producto, id=producto_id)
    if producto.stock <= 0:
        messages.error(request, f"Lo sentimos, no hay stock disponible de {producto.nombre}.")
        return redirect('tienda')
    if 'carrito' not in request.session:
        request.session['carrito'] = {}
    carrito = request.session['carrito']
    producto_id_str = str(producto.id)
    if producto_id_str in carrito:
        if carrito[producto_id_str]['cantidad'] < producto.stock:
            carrito[producto_id_str]['cantidad'] += 1
        else:
            messages.warning(request, f"Alcanzaste el límite de stock disponibles para {producto.nombre}.")
    else:
        carrito[producto_id_str] = {
            'producto_id': producto.id,
            'nombre': producto.nombre,
            'precio': float(producto.precio),
            'cantidad': 1,
            'imagen': producto.imagen.url if producto.imagen else None,
            'categoria': producto.categoria.nombre,
        }
    request.session['carrito'] = carrito
    request.session.modified = True
    messages.success(request, f"¡{producto.nombre} añadido al carrito!")
    return redirect('ver_carrito')

@login_required
def restar_del_carrito(request, producto_id):
    producto = get_object_or_404(Producto, id=producto_id)
    carrito = request.session.get('carrito', {})
    producto_id_str = str(producto_id)
    if producto_id_str in carrito:
        if carrito[producto_id_str]['cantidad'] > 1:
            carrito[producto_id_str]['cantidad'] -= 1
        else:
            del carrito[producto_id_str]
        request.session['carrito'] = carrito
        request.session.modified = True
        messages.success(request, f"Haz restado el componente {producto.nombre} de tu carrito.")
    return redirect('ver_carrito')

@login_required
def eliminar_del_carrito(request, producto_id):
    carrito = request.session.get('carrito', {})
    producto_id_str = str(producto_id)
    if producto_id_str in carrito:
        del carrito[producto_id_str]
        request.session['carrito'] = carrito
        request.session.modified = True
        messages.info(request, "Componente removido del carrito.")
    return redirect('ver_carrito')

@login_required
def limpiar_carrito(request):
    if 'carrito' in request.session:
        request.session['carrito'] = {}
        request.session.modified = True
    messages.info(request, "Carrito vaciado correctamente.")
    return redirect('ver_carrito')

# PROCESAMIENTO DE COMPRA

@login_required
def checkout_view(request):
    carrito = request.session.get('carrito', {})
    if not carrito:
        messages.warning(request, "Tu carrito está vacío, no podés realizar un checkout.")
        return redirect('ver_carrito')
    total_general = 0
    for item in carrito.values():
        total_general += float(item['precio']) * item['cantidad']
    context = {
        'carrito': carrito,
        'total_general': total_general,
        'usuario': request.user
    }
    return render(request, 'carrito/checkout.html', context)

@login_required
def procesar_compra(request):
    if request.method == 'POST':
        carrito = request.session.get('carrito', {})
        if not carrito:
            return redirect('tienda')

        nombre_cliente = request.POST.get('nombre')
        direccion = request.POST.get('direccion')
        telefono = request.POST.get('telefono')
        email_cliente = request.user.email
        direccion = request.POST.get('direccion')
        postal = request.POST.get('postal')

        for item  in carrito.values():
            prod_id = item['producto_id']
            producto_db = get_object_or_404(Producto, id=prod_id)
            if producto_db.stock < item['cantidad']:
                messages.error(request, f"¡Error de Stock! El producto {producto_db.nombre} se quedó son unidades disponibles.")
                return redirect('ver_carrito')

        for item in carrito.values():
            prod_id = item['producto_id']
            producto_db = get_object_or_404(Producto, id=prod_id)
            producto_db.stock -= item['cantidad']
            producto_db.save()

        total_general = 0
        desglose_productos = ""
        for item in carrito.values():
            subtotal = float(item['precio']) * item['cantidad']
            total_general += subtotal
            desglose_productos += f"- {item['nombre']} x{item['cantidad']} : ${subtotal:.2f} ARS\n"

        print("\n" + "="*60)
        print(" AXON PC - COMPROBANTE DE COMPRA GENERADO ")
        print("="*60)
        print(f"Para: {nombre_cliente} ({email_cliente})")
        print(f"teléfono: {telefono}")
        print(f"Dirección de Envío: {direccion} (CP: {postal})")
        print("-"*60)
        print("DETALLE DEL HARDWARE COMPRADO:")
        print(desglose_productos)
        print("-"*60)
        print(f"TOTAL ABONADO: ${total_general:.2f} ARS")
        print("ESTADO DEL PAGO: APROBADO (Simulación Pasarela Exitosa)")
        print("="*60 + "\n")

        request.session['carrito'] = {}
        request.session.modified = True

        messages.success(request, f"¡Gracias por tu compra, {nombre_cliente}! El pedido fue procesado. Revisá la terminal para ver el comprobante simulado.")
        return redirect('tienda')

    return redirect('ver_carrito')