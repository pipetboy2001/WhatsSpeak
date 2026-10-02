import unittest
from datetime import datetime
from whatsapp_speak.core import contar_por_remitente_from_generator, top_n


class TestContarPorRemitente(unittest.TestCase):

    def test_contar_simple(self):
        """Probar conteo simple sin filtro de fechas"""
        mensajes = [
            (datetime(2023, 12, 25, 14, 30), "Juan", "Hola"),
            (datetime(2023, 12, 25, 14, 31), "María", "Hola"),
            (datetime(2023, 12, 25, 14, 32), "Juan", "Qué tal"),
        ]
        conteo = contar_por_remitente_from_generator(iter(mensajes))
        self.assertEqual(conteo["Juan"], 2)
        self.assertEqual(conteo["María"], 1)

    def test_contar_con_rango_fecha(self):
        """Probar conteo filtrando por rango de fechas"""
        mensajes = [
            (datetime(2023, 12, 24, 14, 30), "Juan", "Antes"),
            (datetime(2023, 12, 25, 14, 30), "Juan", "Dentro"),
            (datetime(2023, 12, 26, 14, 30), "María", "Después"),
        ]
        desde = datetime(2023, 12, 25, 0, 0)
        hasta = datetime(2023, 12, 25, 23, 59)
        conteo = contar_por_remitente_from_generator(iter(mensajes), desde, hasta)
        self.assertEqual(conteo["Juan"], 1)
        self.assertNotIn("María", conteo)

    def test_contar_ignora_sin_remitente(self):
        """Probar que se ignoren mensajes sin remitente"""
        mensajes = [
            (datetime(2023, 12, 25, 14, 30), "Juan", "Hola"),
            (datetime(2023, 12, 25, 14, 31), None, "Sin remitente"),
            (datetime(2023, 12, 25, 14, 32), "Juan", "Qué tal"),
        ]
        conteo = contar_por_remitente_from_generator(iter(mensajes))
        self.assertEqual(conteo["Juan"], 2)
        self.assertNotIn(None, conteo)

    def test_contar_sin_fecha(self):
        """Probar que se procesen mensajes sin fecha cuando no hay filtro"""
        mensajes = [
            (None, "Juan", "Sin fecha"),
            (datetime(2023, 12, 25, 14, 30), "María", "Con fecha"),
        ]
        conteo = contar_por_remitente_from_generator(iter(mensajes))
        self.assertEqual(conteo["Juan"], 1)
        self.assertEqual(conteo["María"], 1)


class TestTopN(unittest.TestCase):

    def test_top_n_simple(self):
        """Probar cálculo de top N"""
        conteo = {"Juan": 50, "María": 30, "Pedro": 20}
        resultado, total = top_n(conteo, n=2)
        self.assertEqual(len(resultado), 2)
        self.assertEqual(resultado[0][0], "Juan")
        self.assertEqual(resultado[1][0], "María")
        self.assertEqual(total, 100)

    def test_top_n_menos_que_n(self):
        """Probar cuando hay menos usuarios que N"""
        conteo = {"Juan": 50, "María": 30}
        resultado, total = top_n(conteo, n=5)
        self.assertEqual(len(resultado), 2)

    def test_top_n_vacio(self):
        """Probar con conteo vacío"""
        conteo = {}
        resultado, total = top_n(conteo, n=20)
        self.assertEqual(len(resultado), 0)
        self.assertEqual(total, 0)


if __name__ == "__main__":
    unittest.main()
