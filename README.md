# MiniERP — Django · SGE 2SIO 25/26 · 2º Trimestre

Continuación del proyecto del primer trimestre. En esta fase he añadido lógica de negocio real, automatización con signals, un módulo CRM y dockerización.

---

## Novedades respecto al 1er trimestre

- `ventas/forms.py` — validaciones en formularios de Producto y Cliente
- `ventas/signals.py` — automatización: recálculo de totales y descuento de stock
- `ventas/serializers.py` + `views.py` — endpoint REST `/api/productos/`
- `crm/` — nueva app con el modelo Oportunidad para el pipeline de ventas
- `Dockerfile` + `docker-compose.yml` — despliegue con PostgreSQL
- `.env.example` — variables de entorno

---

## Fase 1 — Lógica de Negocio y UI

### 1.1 Formularios y Validación

**ProductoForm** (`ventas/forms.py`): valida que el stock no sea negativo. Si alguien intenta poner -5 en el campo, el formulario lo rechaza antes de llegar a la base de datos.

**ClienteForm**: valida dos cosas:
- Que el NIF no esté repetido (aunque el modelo ya tiene UNIQUE, es mejor dar un mensaje claro en el formulario)
- Que el email tenga un dominio corporativo. He puesto `@empresa.com` y `@sonatex.com` como ejemplos, se puede ampliar fácilmente añadiendo más dominios a la lista `DOMINIOS_CORPORATIVOS`.

### 1.2 Cálculos Automáticos

He añadido `calcular_totales()` al modelo `Pedido`. Calcula:

```
Base = Σ (precio_unitario × cantidad) de todas las líneas
IVA  = Base × 0.21
Total = Base + IVA
```

Uso `Decimal` en todo el cálculo para evitar errores de redondeo con coma flotante. El método se llama automáticamente desde una signal cada vez que se guarda una línea, así los totales siempre están actualizados sin tener que hacer nada manualmente.

---

## Fase 2 — Automatización y CRM

### 2.1 Señales (Signals)

He implementado dos signals en `ventas/signals.py`:

**`recalcular_totales_pedido`** — `post_save` en `LineaPedido`  
Cada vez que se crea o modifica una línea, llama a `calcular_totales()` en el pedido correspondiente. Así la cabecera siempre refleja el estado real de sus líneas.

**`descontar_stock_al_confirmar`** — `post_save` en `Pedido`  
Cuando un pedido cambia a estado `CONFIRMADO`:
1. Comprueba si hay stock suficiente para todas las líneas
2. Si falta stock en algún producto, revierte el pedido a `BORRADOR` y registra el error en los logs
3. Si todo va bien, descuenta las cantidades del stock de cada producto

Para que las signals se conecten al arrancar Django, las importo en `ventas/apps.py` dentro del método `ready()`.

### 2.2 Pipeline de CRM

Nueva app `crm` con el modelo `Oportunidad`. Las etapas del embudo son:

```
Prospección → Propuesta → Negociación → Cerrada Ganada
                                      → Cerrada Perdida
```

#### KPI: Tasa de Conversión

La tasa de conversión mide qué porcentaje de oportunidades acaban en venta cerrada.

**Definición:**
```
Tasa de Conversión = (Oportunidades "Cerrada Ganada" / Total Oportunidades) × 100
```

**Cómo calcularlo con los datos del modelo:**

```python
from crm.models import Oportunidad

total = Oportunidad.objects.count()
ganadas = Oportunidad.objects.filter(etapa="CERRADA_GANADA").count()

tasa = (ganadas / total * 100) if total > 0 else 0
print(f"Tasa de conversión: {tasa:.1f}%")
```

También se puede calcular el valor total de las oportunidades ganadas:
```python
from django.db.models import Sum
valor_ganado = Oportunidad.objects.filter(etapa="CERRADA_GANADA").aggregate(
    total=Sum("valor_estimado")
)["total"]
```

---

## Fase 3 — API e Implantación

### 3.1 API con Django REST Framework

Endpoint disponible en: `GET /api/productos/`

- Devuelve el listado de productos activos en JSON
- El campo `stock` **solo es visible para usuarios autenticados**
- Usuarios anónimos ven el catálogo pero sin información de stock

Ejemplo de respuesta autenticada:
```json
[
  {
    "id": 1,
    "sku": "PROD-001",
    "nombre": "Producto ejemplo",
    "descripcion": "...",
    "precio_unitario": "12.50",
    "stock": 100,
    "activo": true
  }
]
```

### 3.2 Docker

El `docker-compose.yml` levanta dos servicios:
- **db**: PostgreSQL 16
- **web**: la aplicación Django

Las credenciales y configuración se leen del fichero `.env` (nunca subir el `.env` real a GitHub, solo el `.env.example`).

Para arrancar:
```bash
cp .env.example .env
# Editar .env con los valores reales
docker-compose up --build
```

---

## Instalación sin Docker

```bash
pip install -r requirements.txt

# Añadir a INSTALLED_APPS en settings.py:
# 'rest_framework', 'core', 'ventas', 'crm'

# Añadir a urls.py:
# path('api/', include('ventas.urls'))

python manage.py makemigrations core ventas crm
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

---

## Estructura de ficheros

```
mi_minierp/
├── core/
│   ├── models.py          ← Cliente, Producto, EstadoPedido
│   └── admin.py
├── ventas/
│   ├── models.py          ← Pedido (con calcular_totales), LineaPedido
│   ├── forms.py           ← ProductoForm, ClienteForm (NUEVO)
│   ├── signals.py         ← recálculo totales + descuento stock (NUEVO)
│   ├── serializers.py     ← ProductoSerializer (NUEVO)
│   ├── views.py           ← ProductoListAPIView (NUEVO)
│   ├── urls.py            ← /api/productos/ (NUEVO)
│   └── apps.py            ← conecta signals en ready()
├── crm/
│   ├── models.py          ← Oportunidad (NUEVO)
│   └── admin.py
├── Dockerfile             ← (NUEVO)
├── docker-compose.yml     ← (NUEVO)
├── .env.example           ← (NUEVO)
├── requirements.txt       ← (NUEVO)
└── README.md
```
