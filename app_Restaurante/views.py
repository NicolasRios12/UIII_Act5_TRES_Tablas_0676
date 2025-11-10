from django.shortcuts import render, redirect, get_object_or_404
from .models import Menu,Pedido, Reservacion
from django.utils import timezone

def inicio_Restaurante(request):
    return render(request, 'inicio.html')

def agregar_Menu(request):
    if request.method == 'POST':
        imagen = request.FILES.get('imagen')

        Menu.objects.create(
            nombre=request.POST['nombre'],
            descripcion=request.POST['descripcion'],
            precio=request.POST['precio'],
            categoria=request.POST['categoria'],
            disponible=request.POST.get('disponible', False),
            imagen=imagen
        )
        return redirect('ver_Menu')
    return render(request, 'Menu/agregar_Menu.html')

def ver_Menu(request):
    menus = Menu.objects.all()
    return render(request, 'Menu/ver_Menu.html', {'menus': menus})

def actualizar_Menu(request, id):
    menu = get_object_or_404(Menu, id=id)
    return render(request, 'Menu/actualizar_Menu.html', {'menu': menu})

def realizar_actualizacion_Menu(request, id):
    if request.method == 'POST':
        menu = get_object_or_404(Menu, id=id)
        menu.nombre = request.POST['nombre']
        menu.descripcion = request.POST['descripcion']
        menu.precio = request.POST['precio']
        menu.categoria = request.POST['categoria']
        menu.disponible = request.POST.get('disponible', False)
        nueva_imagen = request.FILES.get('imagen')
        if nueva_imagen:
            menu.imagen = nueva_imagen
        menu.save()
        return redirect('ver_Menu')
    return redirect('ver_Menu')

def borrar_Menu(request, id):
    menu = get_object_or_404(Menu, id=id)
    if request.method == 'POST':
        menu.delete()
        return redirect('ver_Menu')
    return render(request, 'Menu/borrar_Menu.html', {'menu': menu})

# ==========================================
# VISTAS PARA PEDIDOS
# ==========================================

def agregar_pedido(request):
    if request.method == 'POST':
        try:
            menu_id = request.POST['menu']
            menu = Menu.objects.get(id=menu_id)
            cantidad = int(request.POST['cantidad'])
            total = float(menu.precio) * cantidad
            
            Pedido.objects.create(
                menu=menu,
                nombre_cliente=request.POST['nombre_cliente'],
                cantidad=cantidad,
                total=total,
                metodo_pago=request.POST['metodo_pago'],
                entregado=request.POST.get('entregado', False)
            )
            return redirect('ver_pedido')
        except Exception as e:
            # Manejar error
            return render(request, 'pedido/agregar_pedido.html', {
                'menus': Menu.objects.all(),
                'error': f"Error al crear pedido: {str(e)}"
            })
    
    menus = Menu.objects.all()
    return render(request, 'pedido/agregar_pedido.html', {'menus': menus})

def ver_pedido(request):
    pedidos = Pedido.objects.all().order_by('-fecha_pedido')
    return render(request, 'pedido/ver_pedido.html', {'pedidos': pedidos})

def actualizar_pedido(request, id):
    pedido = get_object_or_404(Pedido, id=id)
    menus = Menu.objects.all()
    return render(request, 'pedido/actualizar_pedido.html', {
        'pedido': pedido,
        'menus': menus
    })

def realizar_actualizacion_pedido(request, id):
    if request.method == 'POST':
        try:
            pedido = get_object_or_404(Pedido, id=id)
            menu_id = request.POST['menu']
            menu = Menu.objects.get(id=menu_id)
            cantidad = int(request.POST['cantidad'])
            total = float(menu.precio) * cantidad
            
            pedido.menu = menu
            pedido.nombre_cliente = request.POST['nombre_cliente']
            pedido.cantidad = cantidad
            pedido.total = total
            pedido.metodo_pago = request.POST['metodo_pago']
            pedido.entregado = request.POST.get('entregado', False)
            pedido.save()
            
            return redirect('ver_pedido')
        except Exception as e:
            # Manejar error
            pedido = get_object_or_404(Pedido, id=id)
            menus = Menu.objects.all()
            return render(request, 'pedido/actualizar_pedido.html', {
                'pedido': pedido,
                'menus': menus,
                'error': f"Error al actualizar pedido: {str(e)}"
            })
    
    return redirect('ver_pedido')

def borrar_pedido(request, id):
    pedido = get_object_or_404(Pedido, id=id)
    if request.method == 'POST':
        pedido.delete()
        return redirect('ver_pedido')
    return render(request, 'pedido/borrar_pedido.html', {'pedido': pedido})


# ==========================================
# VISTAS PARA RESERVACIONES
# ==========================================

def agregar_reservacion(request):
    if request.method == 'POST':
        try:
            # Crear la reservación primero
            reservacion = Reservacion.objects.create(
                nombre_cliente=request.POST['nombre_cliente'],
                correo=request.POST['correo'],
                telefono=request.POST['telefono'],
                fecha_reservacion=request.POST['fecha_reservacion'],
                hora=request.POST['hora'],
                numero_personas=request.POST['numero_personas'],
                notas=request.POST.get('notas', '')
            )
            
            # Agregar los menús seleccionados (relación muchos a muchos)
            menus_seleccionados = request.POST.getlist('menus')
            for menu_id in menus_seleccionados:
                menu = Menu.objects.get(id=menu_id)
                reservacion.menus.add(menu)
            
            return redirect('ver_reservacion')
        except Exception as e:
            menus = Menu.objects.all()
            return render(request, 'reservacion/agregar_reservacion.html', {
                'menus': menus,
                'error': f"Error al crear reservación: {str(e)}"
            })
    
    menus = Menu.objects.all()
    return render(request, 'reservacion/agregar_reservacion.html', {'menus': menus})

def ver_reservacion(request):
    reservaciones = Reservacion.objects.all().order_by('-fecha_reservacion', '-hora')
    return render(request, 'reservacion/ver_reservacion.html', {'reservaciones': reservaciones})

def actualizar_reservacion(request, id):
    reservacion = get_object_or_404(Reservacion, id=id)
    menus = Menu.objects.all()
    menus_seleccionados = reservacion.menus.all()
    
    return render(request, 'reservacion/actualizar_reservacion.html', {
        'reservacion': reservacion,
        'menus': menus,
        'menus_seleccionados': menus_seleccionados
    })

def realizar_actualizacion_reservacion(request, id):
    if request.method == 'POST':
        try:
            reservacion = get_object_or_404(Reservacion, id=id)
            
            # Actualizar campos básicos
            reservacion.nombre_cliente = request.POST['nombre_cliente']
            reservacion.correo = request.POST['correo']
            reservacion.telefono = request.POST['telefono']
            reservacion.fecha_reservacion = request.POST['fecha_reservacion']
            reservacion.hora = request.POST['hora']
            reservacion.numero_personas = request.POST['numero_personas']
            reservacion.notas = request.POST.get('notas', '')
            reservacion.save()
            
            # Actualizar menús (relación muchos a muchos)
            reservacion.menus.clear()  # Limpiar menús actuales
            menus_seleccionados = request.POST.getlist('menus')
            for menu_id in menus_seleccionados:
                menu = Menu.objects.get(id=menu_id)
                reservacion.menus.add(menu)
            
            return redirect('ver_reservacion')
        except Exception as e:
            reservacion = get_object_or_404(Reservacion, id=id)
            menus = Menu.objects.all()
            menus_seleccionados = reservacion.menus.all()
            
            return render(request, 'reservacion/actualizar_reservacion.html', {
                'reservacion': reservacion,
                'menus': menus,
                'menus_seleccionados': menus_seleccionados,
                'error': f"Error al actualizar reservación: {str(e)}"
            })
    
    return redirect('ver_reservacion')

def borrar_reservacion(request, id):
    reservacion = get_object_or_404(Reservacion, id=id)
    if request.method == 'POST':
        reservacion.delete()
        return redirect('ver_reservacion')
    return render(request, 'reservacion/borrar_reservacion.html', {'reservacion': reservacion})