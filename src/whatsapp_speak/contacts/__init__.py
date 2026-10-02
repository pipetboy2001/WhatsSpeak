"""Contacts module - Contact mapping and resolution"""

from .loader import (
    load_contacts_from_env,
    resolve_remitentes_generator,
    _normalize_name,
    _name_variants,
)

__all__ = [
    "load_contacts_from_env",
    "resolve_remitentes_generator",
    "_normalize_name",
    "_name_variants",
]
