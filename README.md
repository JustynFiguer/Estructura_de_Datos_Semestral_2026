# 🏥 Sistema de Turnos Hospitalario

**INF 222 · Estructura de Datos · Semestre 2026-2**
Universidad de Panamá · FIEC · Licenciatura en Desarrollo de Aplicaciones Tecnológicas
Proyecto final — Tema 6 (Bloque B)

## 👥 Integrantes

- Kenneth Castillo
- Karina Morán
- Justiniano Figueroa 8-473-150

---

## 1. Descripción del problema

En la sala de espera de urgencias de un hospital hay que atender **primero a quien está más grave** y, entre pacientes con la misma gravedad, respetar el **orden de llegada**. Además, el personal necesita **encontrar rápido a un paciente por su cédula** y **consultar a quién ya se atendió**.

Esta aplicación de **consola** (Python estándar, sin librerías externas) lo resuelve con un menú interactivo:

| Opción | Función |
|---|---|
| 1 | Registrar paciente (cédula, nombre, motivo, urgencia 1–5) |
| 2 | Atender al siguiente paciente |
| 3 | Ver la sala de espera en el orden exacto de atención |
| 4 | Buscar paciente por cédula |
| 5 | Ver historial de atendidos y espera promedio |
| 6 | Listar todos los pacientes en orden alfabético por apellido |
| 7 | Ver estructuras de datos usadas y estado del sistema |
| 0 | Salir |

Niveles de urgencia: **1 Crítico · 2 Emergencia · 3 Urgente · 4 Menos urgente · 5 No urgente**.

## 2. Cómo ejecutar

Requisito: **Python 3.8 o superior** (no se instala nada más).

```bash
git clone <URL-DEL-REPOSITORIO>
cd turnos-hospitalarios
python main.py          # en Linux/macOS: python3 main.py
```

El programa limpia la pantalla con `cls` (Windows) o `clear` (Linux/macOS), centra el menú según el ancho de la terminal y utiliza secuencias ANSI para mostrar títulos, opciones y mensajes con distintos colores en terminales compatibles.

Pruebas automáticas (incluyen los casos borde):

```bash
python -m unittest discover -s tests -t . -v
```

> Para probar el sistema, registra pacientes desde la opción **1** y luego consulta la sala de espera, atiende pacientes y revisa el historial.

## 3. Las tres estructuras de datos y por qué se eligieron

### 3.1 Cola de prioridad → sala de espera
*(`hospital/cola.py`: una cola FIFO enlazada por cada nivel de urgencia)*

**Qué hace:** guarda a los pacientes en espera y entrega siempre primero al más urgente; a igual urgencia, al que llegó antes.

**Por qué ésta:** el problema exige dos reglas a la vez: *gravedad primero* y *orden de llegada* dentro de cada gravedad. Una cola de prioridad las cumple de forma natural. Al tener una cola FIFO por cada nivel, el orden de llegada se conserva sin trabajo extra, y atender es una operación constante.

**Por qué no otra:**

| Alternativa | Por qué no |
|---|---|
| Cola simple (FIFO) | Ignora la gravedad: un paciente crítico esperaría detrás de uno con un control de rutina. Inaceptable en un hospital. |
| Lista simple ordenada | Cada atención requeriría buscar al más urgente en O(n), o reordenar toda la lista al insertar. |
| Pila (LIFO) | Atiende al último que llegó: es injusto y rompe el orden de llegada. |
| Heap binario | Funciona en O(log n), pero **no garantiza el orden de llegada** entre pacientes con la misma urgencia sin añadir un contador extra. Más complejo de lo necesario con solo 5 niveles. |

**Big-O:** encolar O(1) · desencolar O(1)* (recorre 5 niveles fijos) · listar O(n).

### 3.2 Lista enlazada → historial de atendidos
*(`hospital/lista_enlazada.py`, con puntero al final)*

**Qué hace:** registra, en orden cronológico, a cada paciente atendido (turno, hora de llegada y de atención, espera).

**Por qué ésta:** el historial **solo crece por el final** y se lee **en orden de atención**. Con un puntero al último nodo, agregar es O(1) y no hace falta saber el tamaño de antemano.

**Por qué no otra:**

| Alternativa | Por qué no |
|---|---|
| Arreglo / lista de Python | Agregar al final es barato, pero el arreglo reserva y copia memoria al crecer; la lista enlazada crece nodo a nodo sin copiar nada. |
| Cola | Desencolar *borraría* los registros, y el historial debe conservarse. |
| BST | No hace falta ordenar ni buscar en el historial: solo agregar y recorrer. Un árbol añadiría complejidad sin beneficio. |
| Pila | Mostraría primero al último atendido; el historial se consulta de más antiguo a más reciente. |

**Big-O:** agregar al final O(1) · listar O(n).

### 3.3 Árbol binario de búsqueda (BST) → registro por cédula
*(`hospital/bst.py`)*

**Qué hace:** guarda a todos los pacientes registrados con la **cédula como clave**. Permite buscar a cualquiera sin recorrer todos y listar todos; la pantalla de listado los ordena alfabéticamente por apellido.

**Por qué éste:** buscar a un paciente por su cédula es la consulta más frecuente del personal. En una cola o lista habría que revisar paciente por paciente (O(n)); en un BST se descarta la mitad de las opciones en cada comparación (O(log n) en promedio). El BST conserva la cédula como clave para búsquedas; el listado general aplica un ordenamiento alfabético por apellido para facilitar la consulta.

**Por qué no otra segun usted nos pidio profesor**

| Alternativa | Por qué no |
|---|---|
| Lista o cola | Buscar por cédula sería O(n). |
| Arreglo ordenado | Buscar es O(log n), pero insertar obliga a desplazar elementos: O(n). |
| Diccionario / tabla hash | Busca en O(1), pero **no mantiene un orden por clave** y no es una estructura del curso que se pueda explicar y justificar desde cero. |
| AVL (árbol balanceado) | Garantizaría O(log n) siempre, pero es más complejo. Para esta app, un BST simple es suficiente; el AVL queda como mejora futura. |

**Big-O:** insertar O(log n) prom. · buscar O(log n) prom. · inorden O(n); ordenar el listado por apellido O(n log n). **Peor caso O(n)** si las cédulas llegan ya ordenadas, porque el árbol no se autobalancea.

### 3.4 Cómo trabajan juntas

```
 registrar ──► BST (registro por cédula)     ← búsqueda O(log n)
     │             ▲ comparten el mismo objeto Paciente
     └────────► Cola de prioridad (sala de espera)
                       │ atender
                       ▼
               estado = ATENDIDO (visible en el BST)
                       │
                       ▼
               Lista enlazada (historial cronológico)
```

Cada estructura resuelve **una necesidad distinta**: *orden de atención* (cola de prioridad), *registro cronológico* (lista enlazada) y *búsqueda rápida* (BST). Si se quitara cualquiera, la app perdería esa capacidad.

### 3.5 Complejidad de las operaciones clave

| Operación | Big-O |
|---|---|
| Registrar paciente | O(log n) (BST) + O(1) (encolar) |
| Atender siguiente | O(1) + O(1) (agregar al historial) |
| Buscar por cédula | O(log n) promedio |
| Ver sala de espera | O(n) |
| Ver historial | O(n) |
| Listar todos ordenados | O(n) |

## 4. Casos borde probados

Están en `tests/test_hospital.py` y se pueden probar a mano desde el menú:

- Atender con la sala de espera vacía.
- Desencolar de una cola vacía (`IndexError`).
- Buscar una cédula que no existe.
- Cédula con formato inválido, nombre vacío, urgencia fuera de rango o no numérica.
- Registrar a un paciente que ya está en espera (duplicado).
- Reingreso de un paciente ya atendido (mismo registro, aumenta `visitas`).
- Historial y listas vacías.

## 5. Estructura del repositorio

```
turnos-hospitalarios/
├── main.py                  # menú de consola (centrado, con cls/clear)
├── hospital/
│   ├── cola.py              # Cola FIFO + Cola de prioridad
│   ├── lista_enlazada.py    # Lista enlazada (historial)
│   ├── bst.py               # Árbol binario de búsqueda
│   └── sistema.py           # Lógica del sistema (sin entrada/salida)
├── tests/test_hospital.py   # Pruebas unitarias
└── README.md
```

## 6. Declaración de uso de IA

> **Completar por el equipo antes de entregar. Debe ser honesta y verificable.**

- **Herramienta usada:** Claude (Anthropic). Profesor se utilizo ejemplos 
- **Para qué se usó:** Ayudar a generar el código base osea la estructura basica, las pruebas unitarias y axiliar de redaccion del Readmi como guia del proyecto.
- **Qué hizo el equipo:** El equipo trabajo de la logica del proyecto y de que forma abordarlo, plasmar las 3 estructura de datos que fueron pedidas por usted profesor, individualmente buscar ejemplos de algoritmos paea desarrollar, con la mejor calidad estructural de la App.
- **Cómo se verificó la salida:** [Ej.: se ejecutaron las pruebas; se probó cada opción del menú; cada integrante explicó una estructura sin ayuda; se revisó el Big-O].
- **Qué se corrigió o rechazó de lo que sugirió la IA:** [Completar].

## 7. Frases para la sustentación (inglés)

- "We use a **priority queue** for the waiting room because the most urgent patient must be served first, and patients with the same urgency follow arrival order (FIFO)."
- "We use a **linked list** for the history because we only append at the end, which is O(1), and we read it in chronological order."
- "We use a **binary search tree** to find a patient by ID number in O(log n) on average. With a plain list it would be O(n)."
- "The tree is not self-balancing, so the worst case is O(n) if the keys arrive sorted."
