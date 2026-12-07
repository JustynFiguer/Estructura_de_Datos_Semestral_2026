"""Lógica del sistema de turnos (sin entrada/salida por consola).

Estructuras usadas y por qué:
- ColaPrioridad -> sala de espera: atiende por urgencia y, a igual urgencia, por llegada.
- ListaEnlazada -> historial de atendidos en orden cronológico.
- ArbolBST      -> registro de pacientes indexado por cédula: búsqueda O(log n).
"""
import re
from dataclasses import dataclass
from datetime import datetime

from .bst import ArbolBST
from .cola import ColaPrioridad
from .lista_enlazada import ListaEnlazada

NIVELES = {
    1: "Crítico",
    2: "Emergencia",
    3: "Urgente",
    4: "Menos urgente",
    5: "No urgente",
}

# Formatos panameños comunes: 8-123-456, 8-AV-123-456 (simplificado), PE-12-345, E-8-1234, N-12-345
CEDULA_RE = re.compile(r"^(?:PE|E|N|\d{1,2}(?:AV|PI)?)-\d{1,4}-\d{1,6}$")

EN_ESPERA = "EN ESPERA"
ATENDIDO = "ATENDIDO"


@dataclass
class Paciente:
    cedula: str
    nombre: str
    urgencia: int
    motivo: str
    turno: int
    hora_llegada: datetime
    estado: str = EN_ESPERA
    visitas: int = 1


@dataclass(frozen=True)
class Atencion:
    turno: int
    cedula: str
    nombre: str
    urgencia: int
    hora_llegada: datetime
    hora_atencion: datetime

    @property
    def espera_minutos(self):
        return (self.hora_atencion - self.hora_llegada).total_seconds() / 60


def normalizar_cedula(texto):
    return texto.strip().upper()


class SistemaTurnos:
    def __init__(self, reloj=datetime.now):
        self._reloj = reloj
        self._espera = ColaPrioridad(niveles=len(NIVELES))
        self._historial = ListaEnlazada()
        self._registro = ArbolBST()
        self._contador_turnos = 0

    # ---------- operaciones principales ----------
    def registrar(self, cedula, nombre, urgencia, motivo=""):
        """Registra un paciente y lo encola. Lanza ValueError si los datos son inválidos."""
        cedula = normalizar_cedula(cedula)
        nombre = nombre.strip()
        if not CEDULA_RE.match(cedula):
            raise ValueError("Cédula inválida. Ejemplos: 8-123-456, PE-12-345, E-8-1234")
        if not nombre:
            raise ValueError("El nombre no puede estar vacío")
        if urgencia not in NIVELES:
            raise ValueError("La urgencia debe ser un número del 1 al 5")

        existente = self._registro.buscar(cedula)  # O(log n)
        if existente is not None and existente.estado == EN_ESPERA:
            raise ValueError(f"El paciente {cedula} ya está en la sala de espera")

        self._contador_turnos += 1
        if existente is not None:  # reingreso de un paciente ya atendido antes
            existente.nombre, existente.urgencia = nombre, urgencia
            existente.motivo = motivo.strip()
            existente.turno = self._contador_turnos
            existente.hora_llegada = self._reloj()
            existente.estado = EN_ESPERA
            existente.visitas += 1
            paciente = existente
        else:
            paciente = Paciente(cedula, nombre, urgencia, motivo.strip(),
                                self._contador_turnos, self._reloj())
            self._registro.insertar(cedula, paciente)  # O(log n)
        self._espera.encolar(paciente, urgencia)  # O(1)
        return paciente

    def atender_siguiente(self):
        """Atiende al siguiente paciente. Devuelve None si la sala está vacía."""
        if self._espera.esta_vacia():
            return None
        paciente = self._espera.desencolar()
        paciente.estado = ATENDIDO
        atencion = Atencion(paciente.turno, paciente.cedula, paciente.nombre,
                            paciente.urgencia, paciente.hora_llegada, self._reloj())
        self._historial.agregar_final(atencion)  # O(1)
        return atencion

    def buscar(self, cedula):
        """Busca por cédula. Devuelve el Paciente o None."""
        return self._registro.buscar(normalizar_cedula(cedula))  # O(log n)

    # ---------- consultas ----------
    def sala_espera(self):
        return list(self._espera)

    def historial(self, ultimos=None):
        return self._historial.ultimos(ultimos) if ultimos else list(self._historial)

    def todos_los_pacientes(self):
        return [p for _, p in self._registro.inorden()]

    def espera_promedio_minutos(self):
        atenciones = list(self._historial)
        if not atenciones:
            return None
        return sum(a.espera_minutos for a in atenciones) / len(atenciones)

    def resumen(self):
        return {
            "en_espera": len(self._espera),
            "atendidos": len(self._historial),
            "registrados": len(self._registro),
            "altura_arbol": self._registro.altura(),
        }
