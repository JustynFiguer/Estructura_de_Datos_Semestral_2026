"""Sistema de turnos hospitalario - interfaz de consola.

Ejecutar:  python main.py
"""
import os
import shutil

# Colores ANSI para terminales compatibles.
class Color:
    RESET = "\033[0m"
    AZUL = "\033[94m"
    CIAN = "\033[96m"
    VERDE = "\033[92m"
    AMARILLO = "\033[93m"
    ROJO = "\033[91m"
    MAGENTA = "\033[95m"
    NEGRITA = "\033[1m"

def color(texto, codigo):
    return f"{codigo}{texto}{Color.RESET}"

from hospital.sistema import CEDULA_RE, NIVELES, SistemaTurnos, normalizar_cedula

def limpiar_pantalla():
    """Limpia la consola: 'cls' en Windows, 'clear' en Linux/macOS."""
    os.system("cls" if os.name == "nt" else "clear")


def pausar():
    try:
        input("\n  Presiona Enter para volver al menú...")
    except (EOFError, KeyboardInterrupt):
        pass


def pedir_texto(mensaje):
    return input(mensaje).strip()


def pedir_urgencia():
    print(color("  Niveles de urgencia:", Color.CIAN))
    for numero, nombre in NIVELES.items():
        print(color(f"    {numero} = {nombre}", Color.AMARILLO))
    while True:
        valor = pedir_texto("  Urgencia (1-5): ")
        if valor.isdigit() and int(valor) in NIVELES:
            return int(valor)
        print(color("  [!] Ingresa un número del 1 al 5.", Color.ROJO))


def hora(dt):
    return dt.strftime("%H:%M:%S")


def mostrar_paciente(p):
    print(f"  Cédula : {p.cedula}")
    print(f"  Nombre : {p.nombre}")
    print(f"  Urgencia: {p.urgencia} - {NIVELES[p.urgencia]}")
    print(f"  Motivo : {p.motivo or '(no indicado)'}")
    print(f"  Turno  : #{p.turno}   Llegada: {hora(p.hora_llegada)}")
    print(f"  Estado : {p.estado}   Visitas: {p.visitas}")


def registrar(sistema):
    print("\n" + color("--- Registrar paciente ---", Color.AZUL + Color.NEGRITA))
    cedula = pedir_texto("  Cédula (ej. 8-123-456): ")
    if not CEDULA_RE.match(normalizar_cedula(cedula)):
        print("  [!] Cédula inválida. Ejemplos: 8-123-456, PE-12-345, E-8-1234")
        return
    nombre = pedir_texto("  Nombre completo: ")
    motivo = pedir_texto("  Motivo de consulta: ")
    try:
        urgencia = pedir_urgencia()
        p = sistema.registrar(cedula, nombre, urgencia, motivo)
    except ValueError as error:
        print(color(f"  [!] No se pudo registrar: {error}", Color.ROJO))
        return
    print(color(f"  [OK] {p.nombre} registrado con el turno #{p.turno}.", Color.VERDE))


def atender(sistema):
    print("\n" + color("--- Atender siguiente paciente ---", Color.AZUL + Color.NEGRITA))
    atencion = sistema.atender_siguiente()
    if atencion is None:
        print(color("  [!] La sala de espera está vacía. No hay pacientes por atender.", Color.AMARILLO))
        return
    print(f"  Llamando a: {atencion.nombre} (cédula {atencion.cedula})")
    print(f"  Urgencia {atencion.urgencia} - {NIVELES[atencion.urgencia]} | "
          f"Turno #{atencion.turno} | Espera: {atencion.espera_minutos:.1f} min")


def ver_sala(sistema):
    print("\n" + color("--- Sala de espera (orden de atención) ---", Color.AZUL + Color.NEGRITA))
    pacientes = sistema.sala_espera()
    if not pacientes:
        print("  La sala de espera está vacía.")
        return
    print(f"  {'Pos':<4}{'Turno':<7}{'Cédula':<14}{'Nombre':<22}{'Urgencia':<14}")
    for pos, p in enumerate(pacientes, start=1):
        print(f"  {pos:<4}#{p.turno:<6}{p.cedula:<14}{p.nombre[:20]:<22}"
              f"{p.urgencia} {NIVELES[p.urgencia]:<12}")


def buscar(sistema):
    print("\n" + color("--- Buscar paciente por cédula ---", Color.AZUL + Color.NEGRITA))
    cedula = pedir_texto("  Cédula: ")
    p = sistema.buscar(cedula)
    if p is None:
        print(f"  [!] No existe ningún paciente con la cédula '{cedula.upper()}'.")
        return
    mostrar_paciente(p)


def ver_historial(sistema):
    print("\n" + color("--- Historial de pacientes atendidos ---", Color.AZUL + Color.NEGRITA))
    atenciones = sistema.historial()
    if not atenciones:
        print("  Aún no se ha atendido a ningún paciente.")
        return
    cantidad = pedir_texto("  ¿Cuántos mostrar? (Enter = todos): ")
    if cantidad.isdigit() and int(cantidad) > 0:
        atenciones = sistema.historial(int(cantidad))
    print(f"  {'Turno':<7}{'Cédula':<14}{'Nombre':<22}{'Atendido':<10}{'Espera(min)':<12}")
    for a in atenciones:
        print(f"  #{a.turno:<6}{a.cedula:<14}{a.nombre[:20]:<22}"
              f"{hora(a.hora_atencion):<10}{a.espera_minutos:<12.1f}")
    promedio = sistema.espera_promedio_minutos()
    print(f"  Espera promedio general: {promedio:.1f} min")


def clave_apellido(paciente):
    """Ordena por primer apellido (penúltima palabra del nombre completo)."""
    partes = paciente.nombre.casefold().split()
    if not partes:
        return ("", "")
    apellido = partes[-2] if len(partes) >= 3 else partes[-1]
    return (apellido, paciente.nombre.casefold())


def listar_todos(sistema):
    print("\n" + color("--- Todos los pacientes registrados (ordenados alfabéticamente por apellido) ---", Color.AZUL + Color.NEGRITA))
    pacientes = sistema.todos_los_pacientes()
    if not pacientes:
        print("  No hay pacientes registrados.")
        return
    pacientes.sort(key=clave_apellido)
    print(color(f"  {'CÉDULA':<14}{'PACIENTE':<30}{'ESTADO':<13}VISITAS", Color.CIAN + Color.NEGRITA))
    for p in pacientes:
        print(f"  {p.cedula:<14}{p.nombre[:28]:<30}{p.estado:<13}{p.visitas}")


def mostrar_estructuras(sistema):
    r = sistema.resumen()
    print("\n--- Estructuras de datos usadas ---")
    print("  Cola de prioridad : sala de espera  | encolar O(1), desencolar O(1)*")
    print("  Lista enlazada    : historial       | agregar al final O(1), listar O(n)")
    print("  Árbol BST         : registro/cédula | buscar e insertar O(log n) promedio")
    print("  (*) 5 niveles fijos: recorrer los niveles es constante.")
    print(f"\n  Estado actual -> en espera: {r['en_espera']} | atendidos: {r['atendidos']} | "
          f"registrados: {r['registrados']} | altura del BST: {r['altura_arbol']}")


INTEGRANTES = ["Kenneth Castillo", "Karina Morán", "Justiniano Figueroa"]

OPCIONES = [
    "1. Registrar paciente",
    "2. Atender siguiente paciente",
    "3. Ver sala de espera",
    "4. Buscar paciente por cédula",
    "5. Ver historial de atendidos",
    "6. Listar todos los pacientes (orden alfabético por apellido)",
    "7. Ver estructuras de datos y estado",
    "0. Salir",
]


def ancho_terminal():
    return shutil.get_terminal_size((80, 24)).columns


def margen_menu():
    """Espacios a la izquierda para que el bloque de opciones quede centrado."""
    bloque = max(len(o) for o in OPCIONES)
    return max((ancho_terminal() - bloque) // 2, 0)


def mostrar_menu():
    ancho = ancho_terminal()
    linea = "=" * min(62, max(ancho - 2, 10))
    print()
    print(color(linea.center(ancho), Color.AZUL))
    print(color("SISTEMA DE TURNOS HOSPITALARIO".center(ancho), Color.AZUL + Color.NEGRITA))
    print(color(linea.center(ancho), Color.AZUL))
    print(color(("Integrantes: " + " · ".join(INTEGRANTES)).center(ancho), Color.MAGENTA))
    print()
    margen = " " * margen_menu()
    for opcion in OPCIONES:
        numero = opcion.split(".", 1)[0]
        tono = Color.VERDE if numero == "0" else Color.CIAN
        print(color(margen + opcion, tono))
    print()


ACCIONES = {
    "1": registrar, "2": atender, "3": ver_sala, "4": buscar,
    "5": ver_historial, "6": listar_todos, "7": mostrar_estructuras,
}


def main():
    sistema = SistemaTurnos()
    while True:
        limpiar_pantalla()
        mostrar_menu()
        try:
            opcion = pedir_texto(" " * margen_menu() + "Elige una opción: ")
        except (EOFError, KeyboardInterrupt):
            print("\nHasta luego.")
            break
        if opcion == "0":
            limpiar_pantalla()
            print("Proyecto final INF 222 - " + ", ".join(INTEGRANTES))
            print("Hasta luego.")
            break
        accion = ACCIONES.get(opcion)
        if accion is None:
            print(color("  [!] Opción inválida. Elige un número del 0 al 7.", Color.ROJO))
            pausar()
            continue
        limpiar_pantalla()
        try:
            accion(sistema)
        except (EOFError, KeyboardInterrupt):
            print("\n  Operación cancelada.")
        pausar()


if __name__ == "__main__":
    main()
