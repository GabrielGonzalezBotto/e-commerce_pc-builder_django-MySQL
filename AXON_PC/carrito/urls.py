from django.urls import path
from . import views

urlpatterns = [
    path('carrito/', views.ver_carrito, name='ver_carrito'),
    path('agregar_al_carrito/', views.agregar_al_carrito, name='agregar_al_carrito'),
    path('restar_al_carrito/', views.restar_del_carrito, name='restar_al_carrito'),
    path('eliminar_del_carrito/', views.eliminar_del_carrito, name='eliminar_del_carrito'),
    path('limpiar_carrito/', views.limpiar_carrito, name='limpiar_carrito'),
    path('checkout_view/', views.checkout_view, name='checkout_view'),
    path('procesar_compra', views.procesar_compra, name='procesar_compra'),
]