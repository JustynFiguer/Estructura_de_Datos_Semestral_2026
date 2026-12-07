"""Árbol binario de búsqueda (BST) iterativo, sin balanceo.

Promedio: insertar/buscar O(log n). Peor caso (claves ya ordenadas): O(n).
"""


class _NodoBST:
    __slots__ = ("clave", "valor", "izq", "der")

    def __init__(self, clave, valor):
        self.clave = clave
        self.valor = valor
        self.izq = None
        self.der = None


class ArbolBST:
    def __init__(self):
        self._raiz = None
        self._tamano = 0

    def insertar(self, clave, valor):
        """Inserta o reemplaza. Devuelve True si la clave era nueva."""
        if self._raiz is None:
            self._raiz = _NodoBST(clave, valor)
            self._tamano = 1
            return True
        actual = self._raiz
        while True:
            if clave == actual.clave:
                actual.valor = valor
                return False
            lado = "izq" if clave < actual.clave else "der"
            siguiente = getattr(actual, lado)
            if siguiente is None:
                setattr(actual, lado, _NodoBST(clave, valor))
                self._tamano += 1
                return True
            actual = siguiente

    def buscar(self, clave):
        """Devuelve el valor asociado o None si no existe."""
        actual = self._raiz
        while actual is not None:
            if clave == actual.clave:
                return actual.valor
            actual = actual.izq if clave < actual.clave else actual.der
        return None

    def inorden(self):
        """Genera (clave, valor) en orden ascendente de clave. O(n)."""
        pila, actual = [], self._raiz
        while pila or actual is not None:
            while actual is not None:
                pila.append(actual)
                actual = actual.izq
            actual = pila.pop()
            yield actual.clave, actual.valor
            actual = actual.der

    def altura(self):
        if self._raiz is None:
            return 0
        maxima, pila = 0, [(self._raiz, 1)]
        while pila:
            nodo, nivel = pila.pop()
            maxima = max(maxima, nivel)
            if nodo.izq:
                pila.append((nodo.izq, nivel + 1))
            if nodo.der:
                pila.append((nodo.der, nivel + 1))
        return maxima

    def __len__(self):
        return self._tamano
