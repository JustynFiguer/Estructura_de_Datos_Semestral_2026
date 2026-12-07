import unittest
from datetime import datetime, timedelta

from hospital.bst import ArbolBST
from hospital.cola import Cola, ColaPrioridad
from hospital.lista_enlazada import ListaEnlazada
from hospital.sistema import SistemaTurnos, Paciente
from main import clave_apellido


class RelojFalso:
    """Reloj que avanza 1 minuto en cada llamada, para pruebas deterministas."""
    def __init__(self):
        self.t = datetime(2026, 1, 1, 8, 0, 0)

    def __call__(self):
        self.t += timedelta(minutes=1)
        return self.t


class TestCola(unittest.TestCase):
    def test_fifo(self):
        c = Cola()
        for x in (1, 2, 3):
            c.encolar(x)
        self.assertEqual([c.desencolar() for _ in range(3)], [1, 2, 3])

    def test_cola_vacia_lanza_error(self):  # caso borde
        with self.assertRaises(IndexError):
            Cola().desencolar()

    def test_prioridad_y_orden_de_llegada(self):
        c = ColaPrioridad()
        c.encolar("normal1", 5)
        c.encolar("critico", 1)
        c.encolar("normal2", 5)
        self.assertEqual([c.desencolar() for _ in range(3)], ["critico", "normal1", "normal2"])

    def test_prioridad_invalida(self):  # caso borde
        with self.assertRaises(ValueError):
            ColaPrioridad().encolar("x", 9)


class TestListaYBST(unittest.TestCase):
    def test_lista_vacia(self):  # caso borde
        self.assertEqual(list(ListaEnlazada()), [])
        self.assertEqual(ListaEnlazada().ultimos(3), [])

    def test_lista_ultimos(self):
        l = ListaEnlazada()
        for x in range(5):
            l.agregar_final(x)
        self.assertEqual(l.ultimos(2), [3, 4])

    def test_bst_buscar_y_no_encontrado(self):  # caso borde
        a = ArbolBST()
        for k in ("m", "c", "x"):
            a.insertar(k, k.upper())
        self.assertEqual(a.buscar("c"), "C")
        self.assertIsNone(a.buscar("zzz"))
        self.assertIsNone(ArbolBST().buscar("a"))

    def test_bst_inorden_ordenado_y_duplicados(self):
        a = ArbolBST()
        for k in ("m", "c", "x", "a", "c"):
            a.insertar(k, k)
        self.assertEqual([k for k, _ in a.inorden()], ["a", "c", "m", "x"])
        self.assertEqual(len(a), 4)


class TestSistema(unittest.TestCase):
    def setUp(self):
        self.s = SistemaTurnos(reloj=RelojFalso())

    def test_atender_sala_vacia(self):  # caso borde
        self.assertIsNone(self.s.atender_siguiente())

    def test_buscar_no_existente(self):  # caso borde
        self.assertIsNone(self.s.buscar("8-999-999"))

    def test_cedula_invalida(self):  # caso borde: entrada inválida
        with self.assertRaises(ValueError):
            self.s.registrar("abc", "Ana", 3)

    def test_urgencia_invalida(self):  # caso borde
        with self.assertRaises(ValueError):
            self.s.registrar("8-123-456", "Ana", 7)

    def test_nombre_vacio(self):  # caso borde
        with self.assertRaises(ValueError):
            self.s.registrar("8-123-456", "   ", 3)

    def test_duplicado_en_espera(self):
        self.s.registrar("8-123-456", "Ana", 3)
        with self.assertRaises(ValueError):
            self.s.registrar("8-123-456", "Ana", 3)

    def test_orden_de_atencion(self):
        self.s.registrar("8-111-111", "Leve", 5)
        self.s.registrar("8-222-222", "Grave", 1)
        self.s.registrar("8-333-333", "Medio", 3)
        orden = [self.s.atender_siguiente().nombre for _ in range(3)]
        self.assertEqual(orden, ["Grave", "Medio", "Leve"])

    def test_buscar_y_estado(self):
        self.s.registrar("pe-12-345", "John", 2)
        self.assertEqual(self.s.buscar("PE-12-345").estado, "EN ESPERA")
        self.s.atender_siguiente()
        self.assertEqual(self.s.buscar("PE-12-345").estado, "ATENDIDO")

    def test_reingreso(self):
        self.s.registrar("8-123-456", "Ana", 3)
        self.s.atender_siguiente()
        p = self.s.registrar("8-123-456", "Ana", 2)
        self.assertEqual(p.visitas, 2)
        self.assertEqual(len(self.s.todos_los_pacientes()), 1)

    def test_historial_cronologico(self):
        self.s.registrar("8-111-111", "A", 3)
        self.s.registrar("8-222-222", "B", 3)
        self.s.atender_siguiente()
        self.s.atender_siguiente()
        self.assertEqual([a.nombre for a in self.s.historial()], ["A", "B"])
        self.assertEqual([a.nombre for a in self.s.historial(1)], ["B"])


class TestListadoPorApellido(unittest.TestCase):
    def test_orden_alfabetico_por_primer_apellido(self):
        def paciente(nombre):
            return Paciente("8-111-111", nombre, 3, "", 1, datetime(2026, 1, 1))

        pacientes = [
            paciente("Ana Pérez López"),
            paciente("Carlos Díaz Soto"),
            paciente("María Castillo Gómez"),
        ]
        pacientes.sort(key=clave_apellido)
        self.assertEqual(
            [p.nombre for p in pacientes],
            ["María Castillo Gómez", "Carlos Díaz Soto", "Ana Pérez López"],
        )


if __name__ == "__main__":
    unittest.main()
