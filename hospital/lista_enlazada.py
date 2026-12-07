"""Lista enlazada simple con puntero al final (agregar al final en O(1))."""


class _Nodo:
    __slots__ = ("dato", "siguiente")

    def __init__(self, dato):
        self.dato = dato
        self.siguiente = None


class ListaEnlazada:
    def __init__(self):
        self._cabeza = None
        self._cola = None
        self._tamano = 0

    def agregar_final(self, dato):  # O(1)
        nodo = _Nodo(dato)
        if self._cabeza is None:
            self._cabeza = self._cola = nodo
        else:
            self._cola.siguiente = nodo
            self._cola = nodo
        self._tamano += 1

    def ultimos(self, n):  # O(n)
        """Devuelve los últimos n elementos (los más recientes al final)."""
        elementos = list(self)
        return elementos[-n:] if n > 0 else []

    def esta_vacia(self):
        return self._tamano == 0

    def __len__(self):
        return self._tamano

    def __iter__(self):  # O(n)
        actual = self._cabeza
        while actual is not None:
            yield actual.dato
            actual = actual.siguiente
