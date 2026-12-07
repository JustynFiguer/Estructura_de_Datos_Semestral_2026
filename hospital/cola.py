"""Cola FIFO y Cola con prioridad, implementadas con nodos enlazados.

No se usa list.pop(0) ni collections.deque: la cola es propia para poder
explicar (y demostrar) que encolar y desencolar son O(1).
"""


class _Nodo:
    __slots__ = ("dato", "siguiente")

    def __init__(self, dato):
        self.dato = dato
        self.siguiente = None


class Cola:
    """Cola FIFO: el primero en llegar es el primero en salir."""

    def __init__(self):
        self._frente = None
        self._final = None
        self._tamano = 0

    def encolar(self, dato):  # O(1)
        nodo = _Nodo(dato)
        if self._final is None:
            self._frente = self._final = nodo
        else:
            self._final.siguiente = nodo
            self._final = nodo
        self._tamano += 1

    def desencolar(self):  # O(1)
        if self._frente is None:
            raise IndexError("La cola está vacía")
        nodo = self._frente
        self._frente = nodo.siguiente
        if self._frente is None:
            self._final = None
        self._tamano -= 1
        return nodo.dato

    def ver_frente(self):  # O(1)
        if self._frente is None:
            raise IndexError("La cola está vacía")
        return self._frente.dato

    def esta_vacia(self):
        return self._tamano == 0

    def __len__(self):
        return self._tamano

    def __iter__(self):  # O(n), no consume la cola
        actual = self._frente
        while actual is not None:
            yield actual.dato
            actual = actual.siguiente


class ColaPrioridad:
    """Una Cola FIFO por cada nivel de urgencia (1 = más urgente).

    - encolar: O(1)
    - desencolar: O(k), con k = número de niveles (constante, 5) => O(1)
    Dentro del mismo nivel se respeta el orden de llegada.
    """

    def __init__(self, niveles=5):
        self._niveles = niveles
        self._colas = [Cola() for _ in range(niveles)]

    def encolar(self, dato, prioridad):
        if not 1 <= prioridad <= self._niveles:
            raise ValueError(f"La prioridad debe estar entre 1 y {self._niveles}")
        self._colas[prioridad - 1].encolar(dato)

    def desencolar(self):
        for cola in self._colas:
            if not cola.esta_vacia():
                return cola.desencolar()
        raise IndexError("La cola está vacía")

    def esta_vacia(self):
        return len(self) == 0

    def __len__(self):
        return sum(len(c) for c in self._colas)

    def __iter__(self):
        """Recorre en el orden en que serán atendidos."""
        for cola in self._colas:
            yield from cola
