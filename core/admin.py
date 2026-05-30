from django.contrib import admin
from .models import Cliente, Producto, EstadoPedido

@admin.register(Cliente)
class ClienteAdmin(admin.ModelAdmin):
    list_display = ("nombre", "nif", "email", "activo")
    search_fields = ("nombre", "nif")

@admin.register(Producto)
class ProductoAdmin(admin.ModelAdmin):
    list_display = ("sku", "nombre", "precio_unitario", "stock", "activo")
    search_fields = ("sku", "nombre")

@admin.register(EstadoPedido)
class EstadoPedidoAdmin(admin.ModelAdmin):
    list_display = ("codigo", "descripcion")