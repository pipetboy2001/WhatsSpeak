import unittest
from datetime import datetime
from whatsapp_speak.contacts import _normalize_name, _name_variants, resolve_remitentes_generator


class TestNormalizeName(unittest.TestCase):

    def test_normalize_lowercase(self):
        """Probar conversión a minúsculas"""
        result = _normalize_name("JUAN PÉREZ")
        self.assertEqual(result, "juan pérez")

    def test_normalize_remove_parentheses(self):
        """Probar remoción de paréntesis y contenido"""
        result = _normalize_name("Juan (apodo) Pérez")
        self.assertNotIn("apodo", result)
        self.assertNotIn("(", result)
        self.assertNotIn(")", result)

    def test_normalize_multiple_spaces(self):
        """Probar normalización de espacios múltiples"""
        result = _normalize_name("Juan    Pérez")
        self.assertEqual(result, "juan pérez")

    def test_normalize_strip(self):
        """Probar eliminación de espacios al inicio/fin"""
        result = _normalize_name("  Juan Pérez  ")
        self.assertEqual(result, "juan pérez")

    def test_normalize_empty(self):
        """Probar con string vacío"""
        result = _normalize_name("")
        self.assertEqual(result, "")

    def test_normalize_none(self):
        """Probar con None"""
        result = _normalize_name(None)
        self.assertEqual(result, "")


class TestNameVariants(unittest.TestCase):

    def test_name_variants_simple(self):
        """Probar generación de variantes de nombre"""
        row = {
            "First Name": "Juan",
            "Last Name": "Pérez",
        }
        variants = _name_variants(row)
        self.assertIn("juan", variants)
        self.assertIn("pérez", variants)
        self.assertIn("juan pérez", variants)

    def test_name_variants_empty(self):
        """Probar con fila vacía"""
        row = {}
        variants = _name_variants(row)
        self.assertEqual(len(variants), 0)

    def test_name_variants_normaliza(self):
        """Probar que los nombres estén normalizados"""
        row = {
            "First Name": "JUAN",
            "Last Name": "PÉREZ (alias)",
        }
        variants = _name_variants(row)
        self.assertIn("juan", variants)
        self.assertTrue(all(v == v.lower() for v in variants))


class TestResolveRemitentes(unittest.TestCase):

    def test_resolve_con_mapeo(self):
        """Probar reemplazo de remitente cuando existe en mapeo"""
        mensajes = [
            (datetime(2023, 12, 25), "Juan Pérez", "Hola"),
        ]
        contacts_map = {"juan pérez": "+34912345678"}
        resultado = list(resolve_remitentes_generator(iter(mensajes), contacts_map))
        self.assertEqual(resultado[0][1], "+34912345678")

    def test_resolve_sin_mapeo(self):
        """Probar que mantiene nombre si no existe en mapeo"""
        mensajes = [
            (datetime(2023, 12, 25), "Juan Desconocido", "Hola"),
        ]
        contacts_map = {"juan pérez": "+34912345678"}
        resultado = list(resolve_remitentes_generator(iter(mensajes), contacts_map))
        self.assertEqual(resultado[0][1], "Juan Desconocido")

    def test_resolve_case_insensitive(self):
        """Probar que la comparación es case-insensitive"""
        mensajes = [
            (datetime(2023, 12, 25), "JUAN PÉREZ", "Hola"),
        ]
        contacts_map = {"juan pérez": "+34912345678"}
        resultado = list(resolve_remitentes_generator(iter(mensajes), contacts_map))
        self.assertEqual(resultado[0][1], "+34912345678")

    def test_resolve_mapeo_vacio(self):
        """Probar con mapeo vacío"""
        mensajes = [
            (datetime(2023, 12, 25), "Juan", "Hola"),
        ]
        resultado = list(resolve_remitentes_generator(iter(mensajes), {}))
        self.assertEqual(resultado[0][1], "Juan")


if __name__ == "__main__":
    unittest.main()
