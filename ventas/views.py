from rest_framework import generics
from rest_framework.permissions import IsAuthenticatedOrReadOnly

from core.models import Producto
from .serializers import ProductoSerializer


class ProductoListAPIView(generics.ListAPIView):
    """
    GET /api/productos/
    Devuelve el listado de productos activos.
    El campo 'stock' solo es visible para usuarios autenticados.
    """
    queryset = Producto.objects.filter(activo=True).order_by("nombre")
    serializer_class = ProductoSerializer
    permission_classes = [IsAuthenticatedOrReadOnly]
