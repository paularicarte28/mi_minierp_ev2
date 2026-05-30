import logging
from django.db.models.signals import post_save
from django.dispatch import receiver

from .models import Pedido, LineaPedido

logger = logging.getLogger(__name__)


@receiver(post_save, sender=LineaPedido)
def recalcular_totales_pedido(sender, instance, **kwargs):
    """
    Cada vez que se guarda una línea de pedido,
    recalcula automáticamente los totales de la cabecera.
    """
    instance.pedido.calcular_totales()


@receiver(post_save, sender=Pedido)
def descontar_stock_al_confirmar(sender, instance, **kwargs):
    """
    Cuando un pedido cambia a estado CONFIRMADO,
    descuenta el stock de cada producto de sus líneas.
    Si no hay stock suficiente, revierte el estado y registra el error.
    """
    if instance.estado.codigo != "CONFIRMADO":
        return

    lineas = instance.lineas.select_related("producto").all()

    # Primero comprobamos que hay stock suficiente para todas las líneas
    errores = []
    for linea in lineas:
        if linea.producto.stock < linea.cantidad:
            errores.append(
                f"Stock insuficiente para '{linea.producto.nombre}': "
                f"disponible {linea.producto.stock}, solicitado {linea.cantidad}."
            )

    if errores:
        # Revertimos el estado a BORRADOR
        from core.models import EstadoPedido
        try:
            estado_borrador = EstadoPedido.objects.get(codigo="BORRADOR")
            Pedido.objects.filter(pk=instance.pk).update(estado=estado_borrador)
        except EstadoPedido.DoesNotExist:
            pass

        mensaje = f"Pedido {instance.numero} — no se pudo confirmar: " + " | ".join(errores)
        logger.error(mensaje)
        return

    # Si hay stock, descontamos
    for linea in lineas:
        linea.producto.stock -= linea.cantidad
        linea.producto.save(update_fields=["stock"])

    logger.info(f"Pedido {instance.numero} confirmado. Stock actualizado correctamente.")
