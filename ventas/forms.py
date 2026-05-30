from django import forms
from .models import Pedido, LineaPedido
from core.models import Cliente, Producto


class ProductoForm(forms.ModelForm):
    """
    Formulario para crear/editar Productos.
    Valida que el stock no sea negativo.
    """
    class Meta:
        model = Producto
        fields = ["sku", "nombre", "descripcion", "precio_unitario", "stock", "activo"]

    def clean_stock(self):
        stock = self.cleaned_data.get("stock")
        if stock is not None and stock < 0:
            raise forms.ValidationError("El stock no puede ser inferior a 0.")
        return stock


class ClienteForm(forms.ModelForm):
    """
    Formulario para crear/editar Clientes.
    Valida que el NIF sea único y que el email tenga dominio corporativo.
    """
    DOMINIOS_CORPORATIVOS = ["@empresa.com", "@sonatex.com", "@corp.es"]

    class Meta:
        model = Cliente
        fields = ["nif", "nombre", "email", "telefono", "direccion", "activo"]

    def clean_nif(self):
        nif = self.cleaned_data.get("nif")
        qs = Cliente.objects.filter(nif=nif)
        # Excluir el propio objeto si estamos editando
        if self.instance.pk:
            qs = qs.exclude(pk=self.instance.pk)
        if qs.exists():
            raise forms.ValidationError("Ya existe un cliente con este NIF.")
        return nif

    def clean_email(self):
        email = self.cleaned_data.get("email")
        if email:
            tiene_dominio_corp = any(
                email.endswith(dominio) for dominio in self.DOMINIOS_CORPORATIVOS
            )
            if not tiene_dominio_corp:
                raise forms.ValidationError(
                    f"El email debe tener un dominio corporativo "
                    f"({', '.join(self.DOMINIOS_CORPORATIVOS)})."
                )
        return email
