from rest_framework import serializers
from core.models import Producto


class ProductoSerializer(serializers.ModelSerializer):
    """
    Serializer para el endpoint /api/productos/.
    El campo 'stock' solo se incluye si el usuario está autenticado.
    """
    class Meta:
        model = Producto
        fields = ["id", "sku", "nombre", "descripcion", "precio_unitario", "stock", "activo"]

    def to_representation(self, instance):
        data = super().to_representation(instance)
        request = self.context.get("request")
        # Ocultamos el stock a usuarios no autenticados
        if not request or not request.user.is_authenticated:
            data.pop("stock", None)
        return data
