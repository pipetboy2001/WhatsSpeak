# WhatsSpeak - Documentación Técnica

## Descripción General
WhatsSpeak es una herramienta CLI para analizar estadísticas de chats exportados desde WhatsApp. Extrae información sobre patrones de comunicación de los participantes.

## Arquitectura del Proyecto

### Módulos

#### `whatsapp_parser.py`
Responsable del parsing de chats exportados.
- **`normalize_datetime_str(dt_str)`**: Normaliza fechas con caracteres especiales Unicode
- **`parse_datetime(dt_str)`**: Convierte strings a objetos `datetime`. Soporta múltiples formatos
- **`agrupar_mensajes_generator(line_iterable)`**: Generador que agrupa líneas en mensajes completos (maneja mensajes multilínea)
- **Retorna**: tuplas `(fecha, remitente, texto)`

#### `stats.py`
Análisis de estadísticas de mensajes.
- **`contar_por_remitente_from_generator(mensajes_iter, desde=None, hasta=None)`**: Cuenta mensajes por usuario en un rango de fechas
- **`top_n(conteo_usuarios, n=20)`**: Calcula top N usuarios y total de mensajes

#### `contacts.py`
Mapeo de nombres a números de teléfono.
- **`load_contacts_from_env(default_csv, default_folder)`**: Carga contactos desde:
  1. Carpeta `contact_files/` (múltiples CSVs)
  2. Archivo único `contacts.csv`
  - Configurable vía `CONTACT_FOLDER` o `CONTACT_CSV`
- **`resolve_remitentes_generator(mensajes_gen, contacts_map)`**: Reemplaza nombres de remitentes por números de teléfono si existen en el mapeo
- **`_normalize_name(s)`**: Normaliza nombres para comparación (minúsculas, espacios, sin paréntesis)

#### `dates.py`
Manejo de rangos de tiempo.
- **`obtener_rango_fecha(tipo_rango)`**: Calcula inicio/fin de rango según tipo:
  - `'mes_actual'`, `'mes_anterior'`
  - `'año_actual'`, `'año_anterior'`
- **Retorna**: tupla `(inicio_datetime, fin_datetime, nombre_legible)`

#### `main.py`
Flujo principal y UI.
- **`OPCIONES`**: Tabla de mapeo opción → configuración
- **`_procesar_archivo()`**: Función genérica que lee, parsea y cuenta mensajes
- **`mostrar_resultados()`**: Renderiza top 20 con emojis y porcentajes
- **`mostrar_menos_hablador()`**: Renderiza usuario con menor cantidad de mensajes

## Formato de Entrada

### Chat Exportado (`chat.txt`)
Formato esperado de WhatsApp:
```
[DD/MM/AAAA, HH:MM] - Nombre del Usuario: mensaje texto aquí
[DD/MM/AAAA, HH:MM] - Otro Usuario: otro mensaje
```

**Soporta**:
- Mensajes multilínea (continuación sin timestamp)
- Múltiples formatos de fecha (DD/MM/YY, DD/MM/YYYY)
- Formatos de hora 12h (AM/PM) y 24h
- Caracteres especiales y emojis (con manejo de errores)

### Contactos

**Opción 1: Carpeta de múltiples CSVs (Recomendado)**
```
contact_files/
  ├── main.csv
  ├── admins.csv
  └── otros.csv
```
Todos los CSV se cargan automáticamente. Formato flexible (se adapta a exportaciones de distintos servicios):
```
First Name,Last Name,Phone 1 - Value
Juan,Pérez,+34912345678
María,García,+34987654321
```

**Opción 2: Archivo único (Fallback)**
```
contacts.csv (en la raíz)
```

**Campos reconocidos**: First Name, Middle Name, Last Name, Nickname, File As, Phone Value

## Variables de Entorno

```bash
# Nombre del archivo de chat (default: chat.txt)
CHAT_FILE=mi_chat.txt

# Carpeta con múltiples CSVs de contactos (default: contact_files/)
CONTACT_FOLDER=contact_files/

# O archivo único de contactos (fallback si CONTACT_FOLDER no existe)
CONTACT_CSV=mis_contactos.csv
```

O usando `.env`:
```
CHAT_FILE=chat.txt
CONTACT_FOLDER=contact_files/
```

## Instalación y Uso

### Requisitos
- Python 3.7+

### Instalación
```bash
pip install -r requirements.txt
```

### Ejecución
```bash
# Opción 1: Archivo por defecto (chat.txt)
python main.py

# Opción 2: Especificar archivo como argumento
python main.py mi_chat.txt

# Opción 3: Usar variable de entorno
export CHAT_FILE=mi_chat.txt
python main.py
```

## Flujo de Datos

```
chat.txt
    ↓
[agrupar_mensajes_generator]  → tuplas (fecha, remitente, texto)
    ↓
[resolve_remitentes_generator] → reemplaza nombres por teléfono si existe
    ↓
[contar_por_remitente_from_generator] → {remitente: count}
    ↓
[mostrar_resultados / mostrar_menos_hablador] → salida formateada
```

## Manejo de Errores

- **Errores de codificación UTF-8**: Intenta lectura estricta; si falla, reintenta con `errors='replace'` y loguea advertencia
- **Archivo no encontrado**: Mensaje claro y exit code 1
- **CSV corrupto**: Se ignora y continúa sin mapeo de contactos
- **Línea malformada**: Se salta la línea y continúa procesando

## Cómo Extender

### Agregar un nuevo rango de tiempo
1. Agregar función en `dates.py` que retorne `(inicio, fin, nombre)`
2. Registrar en `main.py`, tabla `OPCIONES`

Ejemplo:
```python
# dates.py
elif tipo_rango == 'semana_actual':
    inicio = hoy - timedelta(days=hoy.weekday())
    fin = hoy

# main.py - OPCIONES
"12": ("semana_actual", "semana", "top"),
```

### Agregar nuevo formato de fecha
Agregar formato a la lista en `whatsapp_parser.py:parse_datetime()`:
```python
formatos = [
    '%d/%m/%y, %I:%M %p',
    '%d/%m/%Y, %I:%M %p',
    '%d/%m/%y, %H:%M',
    '%d/%m/%Y, %H:%M',
    # Agregar aquí:
    '%d.%m.%Y, %H:%M',  # Formato alemán
]
```

### Agregar nueva métrica
1. Crear función en `stats.py` que procese generador de mensajes
2. Llamar desde `main.py` después de parsear

## Notas de Rendimiento

- Usa generadores en lugar de cargar todo en memoria → soporta chats grandes
- Una sola pasada sobre el archivo por operación
- Complejidad: O(n) donde n = número de líneas

## Testing

Los módulos están diseñados para ser testables:
```python
from whatsapp_parser import parse_datetime
from stats import contar_por_remitente_from_generator

# Puedes testear cada función en aislamiento
```

## Logs

```bash
# Ver advertencias (default)
python main.py

# Ver información detallada
export LOG_LEVEL=INFO
python main.py
```

Mensajes posibles:
- `WARNING: Algunos caracteres fueron reemplazados...`
- `ERROR: Error de codificación en [archivo]`
