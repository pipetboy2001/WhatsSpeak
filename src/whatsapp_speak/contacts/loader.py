import os
import csv
import re
import logging
from pathlib import Path

logger = logging.getLogger(__name__)


def _normalize_name(s):
    if not s:
        return ''
    s = s.strip()
    # remover paréntesis y su contenido
    s = re.sub(r"\(.*?\)", "", s)
    # normalizar espacios y minusculas
    s = re.sub(r"\s+", " ", s).strip().lower()
    return s


def _extract_phone_from_row(row):
    # Buscar columnas que contengan 'Phone' y 'Value' en su nombre
    for k, v in row.items():
        if k and 'phone' in k.lower() and 'value' in k.lower():
            if v and v.strip():
                # algunos teléfonos están separados por ':::' u otros separadores
                parts = re.split(r":::+|,|;", v)
                for p in parts:
                    p = p.strip()
                    if p:
                        return p
    return None


def _name_variants(row):
    # Generar variantes probables del nombre a partir de distintos campos
    fields = []
    for key in ('First Name', 'Middle Name', 'Last Name', 'Nickname', 'File As'):
        val = row.get(key)
        if val and val.strip():
            fields.append(val.strip())

    variants = set()
    # agregar combinaciones
    if fields:
        # raw joined
        joined = ' '.join(fields)
        variants.add(joined)
        # componentes individuales
        for f in fields:
            variants.add(f)
    # también intentar con la primera columna sin modificaciones
    first = row.get('First Name') or ''
    if first:
        variants.add(first)
    # limpiar y normalizar
    return {_normalize_name(v) for v in variants if v}


def _load_csv_file(path):
    """Cargar contactos de un archivo CSV individual."""
    mapping = {}
    try:
        with open(path, encoding='utf-8', newline='') as f:
            reader = csv.DictReader(f)
            if not reader.fieldnames:
                logger.warning(f"CSV '{path}' vacío o sin encabezados")
                return {}

            row_count = 0
            valid_count = 0
            for row in reader:
                row_count += 1
                if not row:
                    continue
                phone = _extract_phone_from_row(row)
                if not phone:
                    continue
                valid_count += 1
                for name in _name_variants(row):
                    if name and name not in mapping:
                        mapping[name] = phone

            if row_count > 0 and valid_count == 0:
                logger.warning(f"CSV '{path}' contiene {row_count} fila(s) pero ninguna con teléfono válido")
    except Exception as e:
        logger.error(f"Error al cargar CSV '{path}': {e}")
    return mapping


def load_contacts_from_env(default_csv='contacts.csv', default_folder='contact_files'):
    """Cargar contactos desde carpeta de CSVs o archivo individual.

    Prioridad:
    1. CONTACT_FOLDER env var (carpeta con múltiples CSVs)
    2. CONTACT_CSV env var (archivo único)
    3. Carpeta default 'contacts'
    4. Archivo default 'contacts.csv'
    """
    mapping = {}

    # Intentar cargar desde carpeta primero
    folder = os.environ.get('CONTACT_FOLDER', default_folder)
    if os.path.isdir(folder):
        logger.debug(f"Cargando contactos desde carpeta: {folder}")
        csv_files = list(Path(folder).glob('*.csv'))
        if csv_files:
            for csv_file in sorted(csv_files):
                logger.debug(f"Procesando: {csv_file}")
                file_mapping = _load_csv_file(str(csv_file))
                mapping.update(file_mapping)
            if mapping:
                logger.info(f"Cargados {len(mapping)} contactos desde {len(csv_files)} archivo(s)")
            return mapping

    # Fallback a archivo único
    file_path = os.environ.get('CONTACT_CSV', default_csv)
    if os.path.isfile(file_path):
        logger.debug(f"Cargando contactos desde archivo: {file_path}")
        mapping = _load_csv_file(file_path)
        if mapping:
            logger.info(f"Cargados {len(mapping)} contactos desde archivo")
        return mapping

    logger.debug(f"No se encontraron contactos (ni carpeta '{folder}' ni archivo '{file_path}')")
    return {}


def resolve_remitentes_generator(mensajes_gen, contacts_map):
    """Toma un generador de tuplas (fecha, remitente, texto) y reemplaza
    `remitente` por el número si el nombre aparece en contacts_map.
    La comparación es case-insensitive y normaliza paréntesis y espacios.
    """
    for fecha, remitente, texto in mensajes_gen:
        resolved = remitente
        if remitente:
            key = _normalize_name(remitente)
            if key in contacts_map:
                resolved = contacts_map[key]
        yield (fecha, resolved, texto)
