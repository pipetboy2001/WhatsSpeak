import unittest
from datetime import datetime
from whatsapp_speak.core import parse_datetime, normalize_datetime_str, agrupar_mensajes_generator


class TestDatetimeParsing(unittest.TestCase):

    def test_parse_datetime_24h_format(self):
        """Probar formato 24h: DD/MM/YYYY, HH:MM"""
        result = parse_datetime("25/12/2023, 14:30")
        self.assertEqual(result.year, 2023)
        self.assertEqual(result.month, 12)
        self.assertEqual(result.day, 25)
        self.assertEqual(result.hour, 14)
        self.assertEqual(result.minute, 30)

    def test_parse_datetime_12h_format(self):
        """Probar formato 12h: DD/MM/YYYY, HH:MM AM/PM"""
        result = parse_datetime("25/12/2023, 02:30 PM")
        self.assertEqual(result.hour, 14)
        self.assertEqual(result.minute, 30)

    def test_parse_datetime_short_year(self):
        """Probar formato con año corto (YY)"""
        result = parse_datetime("25/12/23, 14:30")
        self.assertEqual(result.year, 2023)

    def test_parse_datetime_invalid(self):
        """Probar que retorna None para formato inválido"""
        result = parse_datetime("invalid date")
        self.assertIsNone(result)

    def test_normalize_datetime_removes_unicode(self):
        """Probar normalización de caracteres especiales Unicode"""
        # Non-breaking space y otros caracteres problemáticos
        result = normalize_datetime_str("25/12/2023, 14:30")
        self.assertNotIn(' ', result)
        self.assertIn('25/12/2023', result)

    def test_normalize_datetime_am_pm_variations(self):
        """Probar normalización de AM/PM con variaciones"""
        cases = [
            "02:30 a.m.",
            "02:30 a.m",
            "02:30 a.M.",
            "02:30 am",
        ]
        for case in cases:
            result = normalize_datetime_str(case)
            self.assertIn("AM", result)


class TestMensajesGrouping(unittest.TestCase):

    def test_agrupar_mensajes_simple(self):
        """Probar agrupación de un mensaje simple"""
        lines = ["[25/12/2023, 14:30] - Juan: Hola mundo"]
        mensajes = list(agrupar_mensajes_generator(lines))
        self.assertEqual(len(mensajes), 1)
        fecha, remitente, texto = mensajes[0]
        self.assertEqual(remitente, "Juan")
        self.assertEqual(texto, "Hola mundo")

    def test_agrupar_mensajes_multilinea(self):
        """Probar agrupación de mensaje multilínea"""
        lines = [
            "[25/12/2023, 14:30] - Juan: Primera línea",
            "Segunda línea",
            "Tercera línea",
        ]
        mensajes = list(agrupar_mensajes_generator(lines))
        self.assertEqual(len(mensajes), 1)
        fecha, remitente, texto = mensajes[0]
        self.assertIn("Primera línea", texto)
        self.assertIn("Segunda línea", texto)
        self.assertIn("Tercera línea", texto)

    def test_agrupar_mensajes_multiple(self):
        """Probar agrupación de múltiples mensajes"""
        lines = [
            "[25/12/2023, 14:30] - Juan: Mensaje 1",
            "[25/12/2023, 14:31] - María: Mensaje 2",
        ]
        mensajes = list(agrupar_mensajes_generator(lines))
        self.assertEqual(len(mensajes), 2)
        self.assertEqual(mensajes[0][1], "Juan")
        self.assertEqual(mensajes[1][1], "María")

    def test_agrupar_mensajes_sin_remitente(self):
        """Probar que se ignoren líneas sin remitente válido"""
        lines = [
            "[25/12/2023, 14:30] - Juan: Mensaje válido",
            "[25/12/2023, 14:31] Línea sin remitente",
            "[25/12/2023, 14:32] - María: Otro válido",
        ]
        mensajes = list(agrupar_mensajes_generator(lines))
        self.assertEqual(len(mensajes), 2)
        self.assertEqual(mensajes[0][1], "Juan")
        self.assertEqual(mensajes[1][1], "María")


if __name__ == "__main__":
    unittest.main()
