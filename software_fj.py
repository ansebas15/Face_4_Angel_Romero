from abc import ABC, abstractmethod
from datetime import datetime
from typing import Optional
import logging
import re


# ============================================================
# CONFIGURACIÓN DEL SISTEMA DE LOGS
# ============================================================

logging.basicConfig(
    filename="software_fj.log",
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s",
    encoding="utf-8"
)

logger = logging.getLogger("SoftwareFJ")


# ============================================================
# EXCEPCIONES PERSONALIZADAS
# ============================================================

class SoftwareFJError(Exception):
    """Excepción general del sistema."""


class ValidacionError(SoftwareFJError):
    """Se lanza cuando un dato no cumple las validaciones."""


class ClienteNoEncontradoError(SoftwareFJError):
    """Se lanza cuando no existe un cliente."""


class ServicioNoEncontradoError(SoftwareFJError):
    """Se lanza cuando no existe un servicio."""


class ServicioNoDisponibleError(SoftwareFJError):
    """Se lanza cuando un servicio no está disponible."""


class ReservaError(SoftwareFJError):
    """Se lanza cuando una reserva no puede ser procesada."""


class EstadoReservaError(SoftwareFJError):
    """Se lanza cuando se intenta modificar una reserva en un estado inválido."""


# ============================================================
# CLASE ABSTRACTA GENERAL
# ============================================================

class EntidadBase(ABC):
    """
    Clase abstracta que representa una entidad general del sistema.
    """

    def __init__(self, identificador: int):
        if not isinstance(identificador, int) or identificador <= 0:
            raise ValidacionError(
                "El identificador debe ser un número entero positivo."
            )

        self._id = identificador
        self._fecha_creacion = datetime.now()

    @property
    def id(self) -> int:
        return self._id

    @property
    def fecha_creacion(self) -> datetime:
        return self._fecha_creacion

    @abstractmethod
    def mostrar_informacion(self) -> str:
        pass


# ============================================================
# CLASE CLIENTE
# ============================================================

class Cliente(EntidadBase):
    """
    Representa un cliente de Software FJ.
    Sus atributos se mantienen encapsulados.
    """

    def __init__(
        self,
        identificador: int,
        nombre: str,
        correo: str,
        telefono: str
    ):
        super().__init__(identificador)

        self.nombre = nombre
        self.correo = correo
        self.telefono = telefono

    @property
    def nombre(self) -> str:
        return self._nombre

    @nombre.setter
    def nombre(self, valor: str):
        if not isinstance(valor, str) or not valor.strip():
            raise ValidacionError("El nombre no puede estar vacío.")

        if len(valor.strip()) < 3:
            raise ValidacionError(
                "El nombre debe tener al menos tres caracteres."
            )

        self._nombre = valor.strip()

    @property
    def correo(self) -> str:
        return self._correo

    @correo.setter
    def correo(self, valor: str):
        if not isinstance(valor, str):
            raise ValidacionError("El correo debe ser texto.")

        patron = r"^[\w\.-]+@[\w\.-]+\.\w+$"

        if not re.match(patron, valor):
            raise ValidacionError("El correo electrónico no es válido.")

        self._correo = valor.lower().strip()

    @property
    def telefono(self) -> str:
        return self._telefono

    @telefono.setter
    def telefono(self, valor: str):
        if not isinstance(valor, str):
            raise ValidacionError("El teléfono debe ser texto.")

        telefono_limpio = valor.replace(" ", "").replace("-", "")

        if not telefono_limpio.isdigit():
            raise ValidacionError(
                "El teléfono solo puede contener números."
            )

        if len(telefono_limpio) < 7:
            raise ValidacionError(
                "El teléfono debe tener al menos siete dígitos."
            )

        self._telefono = telefono_limpio

    def mostrar_informacion(self) -> str:
        return (
            f"Cliente #{self.id} | "
            f"Nombre: {self.nombre} | "
            f"Correo: {self.correo} | "
            f"Teléfono: {self.telefono}"
        )

    def __str__(self) -> str:
        return self.mostrar_informacion()


# ============================================================
# CLASE ABSTRACTA SERVICIO
# ============================================================

class Servicio(EntidadBase, ABC):
    """
    Clase abstracta para cualquier tipo de servicio.
    """

    def __init__(
        self,
        identificador: int,
        nombre: str,
        tarifa_base: float
    ):
        super().__init__(identificador)

        if not isinstance(nombre, str) or not nombre.strip():
            raise ValidacionError(
                "El nombre del servicio no puede estar vacío."
            )

        if not isinstance(tarifa_base, (int, float)) or tarifa_base <= 0:
            raise ValidacionError(
                "La tarifa base debe ser un número positivo."
            )

        self._nombre = nombre.strip()
        self._tarifa_base = float(tarifa_base)
        self._disponible = True

    @property
    def nombre(self) -> str:
        return self._nombre

    @property
    def tarifa_base(self) -> float:
        return self._tarifa_base

    @property
    def disponible(self) -> bool:
        return self._disponible

    def cambiar_disponibilidad(self, disponible: bool):
        if not isinstance(disponible, bool):
            raise ValidacionError(
                "La disponibilidad debe ser verdadera o falsa."
            )

        self._disponible = disponible
        logger.info(
            "Servicio %s cambió disponibilidad a %s.",
            self.id,
            disponible
        )

    @abstractmethod
    def calcular_costo(self, duracion: int, descuento: float = 0) -> float:
        pass

    @abstractmethod
    def validar_parametros(self, duracion: int):
        pass

    @abstractmethod
    def describir_servicio(self) -> str:
        pass

    def mostrar_informacion(self) -> str:
        estado = "Disponible" if self.disponible else "No disponible"

        return (
            f"Servicio #{self.id} | {self.nombre} | "
            f"Tarifa: ${self.tarifa_base:.2f} | Estado: {estado}"
        )


# ============================================================
# SERVICIO DE RESERVA DE SALA
# ============================================================

class ReservaSala(Servicio):
    def __init__(
        self,
        identificador: int,
        nombre: str,
        tarifa_base: float,
        capacidad: int
    ):
        super().__init__(identificador, nombre, tarifa_base)

        if not isinstance(capacidad, int) or capacidad <= 0:
            raise ValidacionError(
                "La capacidad debe ser un entero positivo."
            )

        self.capacidad = capacidad

    def validar_parametros(self, duracion: int):
        if not isinstance(duracion, int) or duracion <= 0:
            raise ValidacionError(
                "La duración debe ser un número entero positivo."
            )

        if duracion > 12:
            raise ValidacionError(
                "Una sala no puede reservarse por más de 12 horas."
            )

    def calcular_costo(
        self,
        duracion: int,
        descuento: float = 0
    ) -> float:
        """
        Método que acepta diferentes variantes:

        calcular_costo(3)
        calcular_costo(3, 10)
        """
        self.validar_parametros(duracion)

        if descuento < 0 or descuento > 100:
            raise ValidacionError(
                "El descuento debe estar entre 0 y 100."
            )

        subtotal = self.tarifa_base * duracion
        valor_descuento = subtotal * (descuento / 100)
        total = subtotal - valor_descuento

        return round(total, 2)

    def describir_servicio(self) -> str:
        return (
            f"Sala '{self.nombre}' con capacidad para "
            f"{self.capacidad} personas."
        )


# ============================================================
# SERVICIO DE ALQUILER DE EQUIPOS
# ============================================================

class AlquilerEquipo(Servicio):
    def __init__(
        self,
        identificador: int,
        nombre: str,
        tarifa_base: float,
        tipo_equipo: str
    ):
        super().__init__(identificador, nombre, tarifa_base)

        if not isinstance(tipo_equipo, str) or not tipo_equipo.strip():
            raise ValidacionError(
                "El tipo de equipo es obligatorio."
            )

        self.tipo_equipo = tipo_equipo.strip()

    def validar_parametros(self, duracion: int):
        if not isinstance(duracion, int) or duracion <= 0:
            raise ValidacionError(
                "La duración debe ser un número entero positivo."
            )

        if duracion > 30:
            raise ValidacionError(
                "El alquiler no puede superar los 30 días."
            )

    def calcular_costo(
        self,
        duracion: int,
        descuento: float = 0
    ) -> float:
        self.validar_parametros(duracion)

        if descuento < 0 or descuento > 100:
            raise ValidacionError(
                "El descuento debe estar entre 0 y 100."
            )

        subtotal = self.tarifa_base * duracion

        # El alquiler de equipos incluye un recargo del 5 %
        # por mantenimiento y seguro.
        subtotal += subtotal * 0.05

        valor_descuento = subtotal * (descuento / 100)
        total = subtotal - valor_descuento

        return round(total, 2)

    def describir_servicio(self) -> str:
        return (
            f"Alquiler de equipo tipo '{self.tipo_equipo}'."
        )


# ============================================================
# SERVICIO DE ASESORÍA ESPECIALIZADA
# ============================================================

class AsesoriaEspecializada(Servicio):
    def __init__(
        self,
        identificador: int,
        nombre: str,
        tarifa_base: float,
        especialidad: str
    ):
        super().__init__(identificador, nombre, tarifa_base)

        if not isinstance(especialidad, str) or not especialidad.strip():
            raise ValidacionError(
                "La especialidad es obligatoria."
            )

        self.especialidad = especialidad.strip()

    def validar_parametros(self, duracion: int):
        if not isinstance(duracion, int) or duracion <= 0:
            raise ValidacionError(
                "La duración debe ser un número entero positivo."
            )

        if duracion > 8:
            raise ValidacionError(
                "Una asesoría no puede superar las 8 horas."
            )

    def calcular_costo(
        self,
        duracion: int,
        descuento: float = 0
    ) -> float:
        self.validar_parametros(duracion)

        if descuento < 0 or descuento > 100:
            raise ValidacionError(
                "El descuento debe estar entre 0 y 100."
            )

        subtotal = self.tarifa_base * duracion

        # Las asesorías tienen un impuesto del 19 %.
        subtotal += subtotal * 0.19

        valor_descuento = subtotal * (descuento / 100)
        total = subtotal - valor_descuento

        return round(total, 2)

    def describir_servicio(self) -> str:
        return (
            f"Asesoría especializada en '{self.especialidad}'."
        )


# ============================================================
# CLASE RESERVA
# ============================================================

class Reserva(EntidadBase):
    """
    Integra un cliente, un servicio, una duración y un estado.
    """

    ESTADOS_VALIDOS = {
        "PENDIENTE",
        "CONFIRMADA",
        "CANCELADA",
        "PROCESADA"
    }

    def __init__(
        self,
        identificador: int,
        cliente: Cliente,
        servicio: Servicio,
        duracion: int,
        descuento: float = 0
    ):
        super().__init__(identificador)

        if not isinstance(cliente, Cliente):
            raise ValidacionError(
                "La reserva debe asociarse a un cliente válido."
            )

        if not isinstance(servicio, Servicio):
            raise ValidacionError(
                "La reserva debe asociarse a un servicio válido."
            )

        servicio.validar_parametros(duracion)

        if descuento < 0 or descuento > 100:
            raise ValidacionError(
                "El descuento debe estar entre 0 y 100."
            )

        self.cliente = cliente
        self.servicio = servicio
        self.duracion = duracion
        self.descuento = descuento
        self._estado = "PENDIENTE"
        self._costo = 0.0

    @property
    def estado(self) -> str:
        return self._estado

    @property
    def costo(self) -> float:
        return self._costo

    def confirmar(self):
        if self.estado != "PENDIENTE":
            raise EstadoReservaError(
                "Solo se pueden confirmar reservas pendientes."
            )

        if not self.servicio.disponible:
            raise ServicioNoDisponibleError(
                "El servicio seleccionado no está disponible."
            )

        try:
            self._costo = self.servicio.calcular_costo(
                self.duracion,
                self.descuento
            )
        except Exception as error:
            logger.exception(
                "Error calculando el costo de la reserva %s.",
                self.id
            )

            raise ReservaError(
                "No fue posible calcular el costo de la reserva."
            ) from error

        self._estado = "CONFIRMADA"

        logger.info(
            "Reserva %s confirmada por un valor de $%.2f.",
            self.id,
            self.costo
        )

    def cancelar(self):
        if self.estado in {"CANCELADA", "PROCESADA"}:
            raise EstadoReservaError(
                "La reserva no puede cancelarse en su estado actual."
            )

        self._estado = "CANCELADA"

        logger.info(
            "Reserva %s cancelada correctamente.",
            self.id
        )

    def procesar(self):
        if self.estado != "CONFIRMADA":
            raise EstadoReservaError(
                "Solo pueden procesarse reservas confirmadas."
            )

        self._estado = "PROCESADA"

        logger.info(
            "Reserva %s procesada correctamente.",
            self.id
        )

    def mostrar_informacion(self) -> str:
        return (
            f"Reserva #{self.id} | "
            f"Cliente: {self.cliente.nombre} | "
            f"Servicio: {self.servicio.nombre} | "
            f"Duración: {self.duracion} | "
            f"Estado: {self.estado} | "
            f"Costo: ${self.costo:.2f}"
        )

    def __str__(self) -> str:
        return self.mostrar_informacion()


# ============================================================
# CLASE PRINCIPAL DEL SISTEMA
# ============================================================

class SistemaSoftwareFJ:
    """
    Administra clientes, servicios y reservas utilizando listas.
    No utiliza base de datos.
    """

    def __init__(self):
        self._clientes = []
        self._servicios = []
        self._reservas = []

        logger.info("Sistema Software FJ iniciado.")

    def registrar_cliente(self, cliente: Cliente):
        if any(c.id == cliente.id for c in self._clientes):
            raise ValidacionError(
                f"Ya existe un cliente con ID {cliente.id}."
            )

        self._clientes.append(cliente)

        logger.info(
            "Cliente %s registrado correctamente.",
            cliente.id
        )

    def registrar_servicio(self, servicio: Servicio):
        if any(s.id == servicio.id for s in self._servicios):
            raise ValidacionError(
                f"Ya existe un servicio con ID {servicio.id}."
            )

        self._servicios.append(servicio)

        logger.info(
            "Servicio %s registrado correctamente.",
            servicio.id
        )

    def buscar_cliente(self, identificador: int) -> Cliente:
        for cliente in self._clientes:
            if cliente.id == identificador:
                return cliente

        raise ClienteNoEncontradoError(
            f"No existe un cliente con ID {identificador}."
        )

    def buscar_servicio(self, identificador: int) -> Servicio:
        for servicio in self._servicios:
            if servicio.id == identificador:
                return servicio

        raise ServicioNoEncontradoError(
            f"No existe un servicio con ID {identificador}."
        )

    def crear_reserva(
        self,
        identificador: int,
        id_cliente: int,
        id_servicio: int,
        duracion: int,
        descuento: float = 0
    ) -> Reserva:
        """
        Método con parámetros opcionales.

        Ejemplo:

        crear_reserva(1, 1, 10, 3)
        crear_reserva(2, 1, 10, 3, 15)
        """

        try:
            cliente = self.buscar_cliente(id_cliente)
            servicio = self.buscar_servicio(id_servicio)

            reserva = Reserva(
                identificador,
                cliente,
                servicio,
                duracion,
                descuento
            )

        except (ClienteNoEncontradoError,
                ServicioNoEncontradoError,
                ValidacionError) as error:

            logger.exception(
                "No fue posible crear la reserva %s.",
                identificador
            )

            raise ReservaError(
                "Los datos suministrados para la reserva son inválidos."
            ) from error

        else:
            self._reservas.append(reserva)

            logger.info(
                "Reserva %s creada correctamente.",
                reserva.id
            )

            return reserva

    def buscar_reserva(self, identificador: int) -> Reserva:
        for reserva in self._reservas:
            if reserva.id == identificador:
                return reserva

        raise ReservaError(
            f"No existe una reserva con ID {identificador}."
        )

    def mostrar_clientes(self):
        print("\n--- CLIENTES ---")

        if not self._clientes:
            print("No existen clientes registrados.")
            return

        for cliente in self._clientes:
            print(cliente)

    def mostrar_servicios(self):
        print("\n--- SERVICIOS ---")

        if not self._servicios:
            print("No existen servicios registrados.")
            return

        for servicio in self._servicios:
            print(servicio)
            print(f"  Descripción: {servicio.describir_servicio()}")

    def mostrar_reservas(self):
        print("\n--- RESERVAS ---")

        if not self._reservas:
            print("No existen reservas registradas.")
            return

        for reserva in self._reservas:
            print(reserva)


# ============================================================
# FUNCIÓN AUXILIAR PARA EJECUTAR OPERACIONES SEGURAS
# ============================================================

def ejecutar_operacion(descripcion: str, operacion):
    """
    Demuestra try/except/finally.

    La aplicación continúa funcionando aunque una operación falle.
    """

    print(f"\n{descripcion}")

    try:
        resultado = operacion()

    except SoftwareFJError as error:
        print(f"ERROR CONTROLADO: {error}")
        logger.error("%s | Error: %s", descripcion, error)

    except Exception as error:
        print(f"ERROR INESPERADO: {error}")
        logger.exception(
            "%s | Error inesperado.",
            descripcion
        )

    else:
        print("OPERACIÓN EXITOSA")

        if resultado is not None:
            print(resultado)

    finally:
        print("La operación ha finalizado y el sistema continúa activo.")


# ============================================================
# PRUEBAS DEL SISTEMA
# ============================================================

def ejecutar_pruebas():
    sistema = SistemaSoftwareFJ()

    # --------------------------------------------------------
    # OPERACIÓN 1: Registrar cliente válido
    # --------------------------------------------------------
    ejecutar_operacion(
        "1. Registrar cliente válido",
        lambda: sistema.registrar_cliente(
            Cliente(
                1,
                "Ana Martínez",
                "ana.martinez@correo.com",
                "3001234567"
            )
        )
    )

    # --------------------------------------------------------
    # OPERACIÓN 2: Registrar otro cliente válido
    # --------------------------------------------------------
    ejecutar_operacion(
        "2. Registrar segundo cliente válido",
        lambda: sistema.registrar_cliente(
            Cliente(
                2,
                "Carlos Gómez",
                "carlos.gomez@correo.com",
                "3119876543"
            )
        )
    )

    # --------------------------------------------------------
    # OPERACIÓN 3: Registrar cliente inválido
    # --------------------------------------------------------
    ejecutar_operacion(
        "3. Registrar cliente con correo inválido",
        lambda: sistema.registrar_cliente(
            Cliente(
                3,
                "Cliente Incorrecto",
                "correo-no-valido",
                "3001112233"
            )
        )
    )

    # --------------------------------------------------------
    # OPERACIÓN 4: Registrar sala
    # --------------------------------------------------------
    ejecutar_operacion(
        "4. Registrar servicio de sala",
        lambda: sistema.registrar_servicio(
            ReservaSala(
                101,
                "Sala Ejecutiva",
                80000,
                12
            )
        )
    )

    # --------------------------------------------------------
    # OPERACIÓN 5: Registrar alquiler de equipo
    # --------------------------------------------------------
    ejecutar_operacion(
        "5. Registrar servicio de alquiler de equipo",
        lambda: sistema.registrar_servicio(
            AlquilerEquipo(
                102,
                "Proyector HD",
                50000,
                "Proyector"
            )
        )
    )

    # --------------------------------------------------------
    # OPERACIÓN 6: Registrar asesoría
    # --------------------------------------------------------
    ejecutar_operacion(
        "6. Registrar servicio de asesoría",
        lambda: sistema.registrar_servicio(
            AsesoriaEspecializada(
                103,
                "Asesoría de software",
                120000,
                "Arquitectura de software"
            )
        )
    )

    # --------------------------------------------------------
    # OPERACIÓN 7: Crear reserva válida
    # --------------------------------------------------------
    ejecutar_operacion(
        "7. Crear reserva válida",
        lambda: sistema.crear_reserva(
            1001,
            1,
            101,
            3,
            10
        )
    )

    # --------------------------------------------------------
    # OPERACIÓN 8: Confirmar reserva
    # --------------------------------------------------------
    ejecutar_operacion(
        "8. Confirmar reserva",
        lambda: sistema.buscar_reserva(1001).confirmar()
    )

    # --------------------------------------------------------
    # OPERACIÓN 9: Procesar reserva
    # --------------------------------------------------------
    ejecutar_operacion(
        "9. Procesar reserva confirmada",
        lambda: sistema.buscar_reserva(1001).procesar()
    )

    # --------------------------------------------------------
    # OPERACIÓN 10: Crear reserva con cliente inexistente
    # --------------------------------------------------------
    ejecutar_operacion(
        "10. Crear reserva con cliente inexistente",
        lambda: sistema.crear_reserva(
            1002,
            999,
            101,
            2
        )
    )

    # --------------------------------------------------------
    # OPERACIÓN 11: Crear reserva con duración inválida
    # --------------------------------------------------------
    ejecutar_operacion(
        "11. Crear reserva con duración inválida",
        lambda: sistema.crear_reserva(
            1003,
            1,
            101,
            50
        )
    )

    # --------------------------------------------------------
    # OPERACIÓN 12: Deshabilitar servicio
    # --------------------------------------------------------
    ejecutar_operacion(
        "12. Deshabilitar servicio de asesoría",
        lambda: sistema.buscar_servicio(103).cambiar_disponibilidad(False)
    )

    # --------------------------------------------------------
    # OPERACIÓN 13: Intentar reservar servicio no disponible
    # --------------------------------------------------------
    ejecutar_operacion(
        "13. Intentar usar servicio no disponible",
        lambda: reservar_servicio_no_disponible(sistema)
    )

    # --------------------------------------------------------
    # OPERACIÓN 14: Intentar cancelar reserva procesada
    # --------------------------------------------------------
    ejecutar_operacion(
        "14. Intentar cancelar reserva procesada",
        lambda: sistema.buscar_reserva(1001).cancelar()
    )

    # --------------------------------------------------------
    # OPERACIÓN 15: Mostrar información
    # --------------------------------------------------------
    ejecutar_operacion(
        "15. Mostrar clientes",
        sistema.mostrar_clientes
    )

    ejecutar_operacion(
        "16. Mostrar servicios",
        sistema.mostrar_servicios
    )

    ejecutar_operacion(
        "17. Mostrar reservas",
        sistema.mostrar_reservas
    )


def reservar_servicio_no_disponible(sistema: SistemaSoftwareFJ):
    reserva = sistema.crear_reserva(
        1004,
        2,
        103,
        2
    )

    reserva.confirmar()


# ============================================================
# PROGRAMA PRINCIPAL
# ============================================================

if __name__ == "__main__":
    try:
        ejecutar_pruebas()

    except Exception as error:
        logger.exception(
            "Error crítico en la ejecución principal."
        )

        print(
            "\nSe presentó un error crítico, pero fue registrado "
            "en el archivo de logs."
        )

    finally:
        print("\nPrograma finalizado correctamente.")
        print("Revise el archivo software_fj.log para consultar los eventos.")
