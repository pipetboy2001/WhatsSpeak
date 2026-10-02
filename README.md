<div align="center">
      <h1> <img src="https://upload.wikimedia.org/wikipedia/commons/thumb/5/5e/WhatsApp_icon.png/640px-WhatsApp_icon.png" width="80px"><br/>WhatsSpeak</h1>
     </div>

**WhatsSpeak** es una herramienta de análisis de mensajes exportados desde WhatsApp. Permite obtener estadísticas detalladas sobre la cantidad de mensajes enviados por cada usuario durante diferentes períodos de tiempo, como el mes actual, el año o desde el inicio hasta el final. Este análisis es útil para conocer patrones de comunicación y el comportamiento de los participantes en un chat de WhatsApp.

# Características

- ✅ Análisis de mensajes por usuario
- ✅ Soporte para rangos de tiempo personalizables (mes, año, todos los tiempos)
- ✅ Visualización del top 20 de usuarios más activos
- ✅ Identificación del usuario menos activo
- ✅ Mapeo automático de contactos (nombres → números de teléfono)
- ✅ Soporte para múltiples archivos CSV de contactos
- ✅ Manejo robusto de encoding UTF-8
- ✅ Tests unitarios incluidos
- ✅ Paquete instalable con `pip`

# Tecnología utilizada
![Python](https://img.shields.io/badge/python-3670A0?style=for-the-badge&logo=python&logoColor=ffdd54)
![License](https://img.shields.io/badge/license-MIT-green)

## Requisitos

- **Python 3.7+**
- pip (gestor de paquetes de Python)

## Instalación

### Paso 1: Clonar el repositorio

```bash
git clone https://github.com/pipetboy2001/WhatsSpeak
cd WhatsSpeak
```

### Paso 2: Instalar dependencias

**Opción A: Instalación en modo desarrollo (recomendado)**
```bash
pip install -e .
```

**Opción B: Instalar solo dependencias**
```bash
pip install -r requirements.txt
```

## Uso

### Opción 1: Comando instalado (más simple)
```bash
whatsapp-speak chat.txt
```

### Opción 2: Como módulo Python
```bash
python -m whatsapp_speak.cli chat.txt
```

### Opción 3: Con variable de entorno
```bash
# Linux/Mac
export CHAT_FILE=chat.txt
whatsapp-speak

# Windows CMD
set CHAT_FILE=chat.txt
whatsapp-speak

# Windows PowerShell
$env:CHAT_FILE = "chat.txt"
whatsapp-speak
```

### Menú interactivo

Una vez que ejecutes el programa, verás un menú con estas opciones:

```
--- Análisis de WhatsApp ---
1. Top de todos los tiempos
2. Top del mes pasado
3. Top del mes actual
4. Top del año actual
5. Top del año pasado
6. Menos hablador (todos los tiempos)
7. Menos hablador (mes pasado)
8. Menos hablador (mes actual)
9. Menos hablador (año actual)
10. Menos hablador (año pasado)
11. Salir
```

## Archivos de entrada

### Chat exportado
El programa requiere un archivo de chat de WhatsApp exportado en formato texto. Formato esperado:

```
[DD/MM/AAAA, HH:MM] - Nombre del remitente: mensaje
[DD/MM/AAAA, HH:MM] - Otro usuario: otro mensaje
```

**Soporta:**
- Múltiples formatos de fecha (DD/MM/YY, DD/MM/YYYY)
- Formatos de hora 12h y 24h
- Mensajes multilínea
- Caracteres especiales y emojis

### Contactos (opcional)
Coloca archivos CSV de contactos en la carpeta `data/contact_files/` para mapear nombres a números de teléfono:

```
data/contact_files/
├── main.csv
├── admins.csv
└── otros.csv
```

Formato CSV esperado:
```
First Name,Last Name,Phone 1 - Value
Juan,Pérez,+34912345678
María,García,+34987654321
```

## Ejemplos

### Ejemplo 1: Análisis básico
```bash
$ whatsapp-speak chat.txt
```
Selecciona opción `1` para ver el top 20 de todos los tiempos.

**Salida esperada:**
```
🏆 Top 20 personas que más han hablado en todos los tiempos:
🥇 Juan: 500 mensajes (15.2%)
🥈 María: 450 mensajes (13.7%)
🥉 Pedro: 400 mensajes (12.2%)
4. Ana: 380 mensajes (11.6%)
...
```

### Ejemplo 2: Análisis por período
```bash
$ whatsapp-speak chat.txt
```
Selecciona opción `3` para ver el top del mes actual.

### Ejemplo 3: Identificar usuario menos activo
```bash
$ whatsapp-speak chat.txt
```
Selecciona opción `6` para ver quién ha hablado menos en todos los tiempos.

## Variables de Entorno

```bash
# Ruta del archivo de chat (default: chat.txt)
CHAT_FILE=Chat de WhatsApp con OTAKUSACH Chat ✨.txt

# Carpeta con múltiples CSVs de contactos (default: data/contact_files/)
CONTACT_FOLDER=data/contact_files/
```

## Estructura del Proyecto

```
WhatsSpeak/
├── src/whatsapp_speak/         # Código fuente principal
│   ├── cli.py                  # Interfaz de línea de comandos
│   ├── core/
│   │   ├── parser.py           # Parsing de chats WhatsApp
│   │   ├── analyzer.py         # Análisis de estadísticas
│   │   └── dates.py            # Manejo de rangos de fechas
│   └── contacts/
│       └── loader.py           # Carga y mapeo de contactos
├── tests/                      # Tests unitarios
├── data/
│   └── contact_files/          # Archivos CSV de contactos
├── pyproject.toml              # Configuración del paquete
├── requirements.txt            # Dependencias
├── CLAUDE.md                   # Documentación técnica detallada
└── README.md                   # Este archivo
```

## FAQ

### ¿Cómo exporto un chat de WhatsApp?

**Android/iPhone:**
1. Abre el chat en WhatsApp
2. Presiona las opciones (3 puntos o menú) → Más → Exportar chat
3. Selecciona "Sin multimedia"
4. Guarda el archivo en tu computadora

### ¿Cómo agrego contactos para mapear nombres a números?

1. Crea un archivo CSV en `data/contact_files/`
2. Usa este formato:
   ```csv
   First Name,Last Name,Phone 1 - Value
   Juan,Pérez,+34912345678
   ```
3. Ejecuta el programa nuevamente

Puedes tener múltiples archivos CSV y se cargarán automáticamente.

### ¿Puedo analizar chats de grupos grandes?

Sí, WhatsSpeak puede manejar chats muy grandes (millones de mensajes) gracias a su uso de generadores que no cargan todo en memoria de una vez.

### ¿Qué pasa si hay mensajes sin remitente identificado?

Se etiquetan como "Desconocido" y se cuentan en las estadísticas. Esto ocurre con mensajes de sistema o cuando WhatsApp no puede identificar al remitente.

### ¿Cómo contribuyo al proyecto?

1. Haz un fork del repositorio
2. Crea una rama para tu feature (`git checkout -b feature/amazing-feature`)
3. Commit tus cambios (`git commit -m 'Add amazing feature'`)
4. Push a la rama (`git push origin feature/amazing-feature`)
5. Abre un Pull Request

## Testing

Ejecuta los tests unitarios:

```bash
pip install -e ".[dev]"
pytest tests/
```

## Licencia

Este proyecto está bajo la licencia MIT. Ver el archivo LICENSE para más detalles.

## Autor

**Pipetboy** - [GitHub](https://github.com/pipetboy2001)

    