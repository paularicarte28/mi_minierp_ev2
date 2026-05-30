from decimal import Decimal
from django.db import models
from django.db.models import CheckConstraint, Q, Sum, F

from core.models import Cliente, EstadoPedido, Producto


class Pedido(models.Model):
    """
    TRANSACCIONAL — cabecera del pedido de venta.
    Incluye campos calculados: base_imponible, iva, total.
    """
    numero = models.CharField(max_length=30, unique=True)
    cliente = models.ForeignKey(
        Cliente,
        on_delete=models.RESTRICT,
        related_name="pedidos",
    )
    estado = models.ForeignKey(
        EstadoPedido,
        on_delete=models.RESTRICT,
        related_name="pedidos",
    )
    fecha_pedido = models.DateField(auto_now_add=True)
    fecha_entrega = models.DateField(null=True, blank=True)
    observaciones = models.TextField(blank=True)

    # Campos calculados — se actualizan al guardar cada línea
    base_imponible = models.DecimalField(max_digits=12, decimal_places=2, default=Decimal("0.00"))
    iva = models.DecimalField(max_digits=12, decimal_places=2, default=Decimal("0.00"))
    total = models.DecimalField(max_digits=12, decimal_places=2, default=Decimal("0.00"))

    class Meta:
        verbose_name = "Pedido"
        verbose_name_plural = "Pedidos"
        ordering = ["-fecha_pedido", "numero"]

    def __str__(self):
        return f"Pedido {self.numero} — {self.cliente}"

    def calcular_totales(self):
        """
        Recalcula base, IVA y total a partir de las líneas del pedido.
        Usa Decimal para evitar errores de coma flotante.
        Se llama desde la signal post_save de LineaPedido.
        """
        resultado = self.lineas.aggregate(
            base=Sum(F("cantidad") * F("precio_unitario"))
        )
        base = resultado["base"] or Decimal("0.00")
        iva = (base * Decimal("0.21")).quantize(Decimal("0.01"))
        total = base + iva

        self.base_imponible = base
        self.iva = iva
        self.total = total
        # Usamos update_fields para no disparar signals innecesarias
        Pedido.objects.filter(pk=self.pk).update(
            base_imponible=base,
            iva=iva,
            total=total,
        )


class LineaPedido(models.Model):
    """
    TRANSACCIONAL — detalle / línea de un pedido.
    Al guardar dispara el recálculo de totales del pedido.
    """
    pedido = models.ForeignKey(
        Pedido,
        on_delete=models.CASCADE,
        related_name="lineas",
    )
    producto = models.ForeignKey(
        Producto,
        on_delete=models.RESTRICT,
        related_name="lineas_pedido",
    )
    cantidad = models.IntegerField()
    precio_unitario = models.DecimalField(max_digits=10, decimal_places=2)

    class Meta:
        verbose_name = "Línea de Pedido"
        verbose_name_plural = "Líneas de Pedido"
        constraints = [
            CheckConstraint(
                condition=Q(cantidad__gt=0),
                name="linea_cantidad_positiva",
            )
        ]

    def __str__(self):
        return f"{self.pedido.numero} — {self.producto.sku} x{self.cantidad}"

    @property
    def subtotal(self):
        return self.cantidad * self.precio_unitario
