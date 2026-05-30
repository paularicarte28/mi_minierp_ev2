from django.db import models
from core.models import Cliente


class Oportunidad(models.Model):
    """
    Modelo CRM para gestionar el pipeline de ventas.
    Representa una oportunidad comercial en alguna etapa del embudo.
    """
    ETAPAS = [
        ("PROSPECCION", "Prospección"),
        ("PROPUESTA", "Propuesta"),
        ("NEGOCIACION", "Negociación"),
        ("CERRADA_GANADA", "Cerrada Ganada"),
        ("CERRADA_PERDIDA", "Cerrada Perdida"),
    ]

    titulo = models.CharField(max_length=200)
    cliente = models.ForeignKey(
        Cliente,
        on_delete=models.RESTRICT,
        related_name="oportunidades",
    )
    valor_estimado = models.DecimalField(max_digits=12, decimal_places=2)
    etapa = models.CharField(max_length=20, choices=ETAPAS, default="PROSPECCION")
    fecha_cierre = models.DateField()
    notas = models.TextField(blank=True)
    creada_en = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "Oportunidad"
        verbose_name_plural = "Oportunidades"
        ordering = ["fecha_cierre"]

    def __str__(self):
        return f"{self.titulo} — {self.get_etapa_display()}"
