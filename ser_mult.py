#!/usr/bin/env python3

#Servidor TCP tipo sistema de monitoreo de sensores.



import socket
import selectors
import types
import time

# Selector principal del sistema
sel = selectors.DefaultSelector()

# Almacenar sensores activos
sensores = {}

# Tiempo máximo permitido sin actividad (en segundos)
TIMEOUT = 10

#Función que acepta nuevas conexiones de sensores.
def accept(sock, mask):

    conn, addr = sock.accept()  # Acepta la conexión entrante
    print("Conexión aceptada de", addr)

    conn.setblocking(False)  # Configura el socket como no bloqueante

    # Se crea una estructura para almacenar datos del sensor
    data = types.SimpleNamespace(
        addr=addr,
        last_active=time.time(),  # Tiempo del último mensaje recibido
        buffer=b""  # Buffer para almacenar datos incompletos
    )

    # Registrar el nuevo socket en el selector
    sel.register(conn, selectors.EVENT_READ, data)

    # Agregar a la lista de sensores activos
    sensores[conn] = data

    print("Sensores activos:", len(sensores))

#Función que maneja la comunicaion con un sensor conectado
def service_connection(key, mask):
    
    sock = key.fileobj
    data = key.data

    if mask & selectors.EVENT_READ:
        recv_data = sock.recv(1024)  # Leer datos 

        if recv_data:
            # Agregar datos al buffer
            data.buffer += recv_data

            # Actualizar última actividad
            data.last_active = time.time()

            # Procesar mensajes 
            while b"\n" in data.buffer:
                line, data.buffer = data.buffer.split(b"\n", 1)
                procesar_sensor(line.decode().strip())
        else:
            # Si no hay datos, el cliente se desconectó
            cerrar_conexion(sock)

#Procesa el mensaje recibido de un sensor.
def procesar_sensor(mensaje):
   
    try:
        sensor_id, valor = mensaje.split(",")
        print(f"Sensor {sensor_id} reporta: {valor}")
    except ValueError:
        print("Formato inválido:", mensaje)

#Cierra la conexión de un sensor y lo elimina del sistema.
def cerrar_conexion(sock):
   
    print("Sensor desconectado:", sock)

    # Eliminar del selector
    sel.unregister(sock)

    # Cerrar socket
    sock.close()

    # Eliminar de la lista de sensores
    if sock in sensores:
        del sensores[sock]

    print("Sensores activos:", len(sensores))

#Verifica sensores inactivos y los elimina si superan el tiempo límite.
def verificar_timeouts():
    
    ahora = time.time()

    for sock in list(sensores.keys()):
        data = sensores[sock]

        # Si el sensor no ha enviado datos se elimina
        if ahora - data.last_active > TIMEOUT:
            print("Sensor inactivo eliminado:", data.addr)
            cerrar_conexion(sock)


# MAIN

host = "0.0.0.0"  
port = 5000

# Crear socket TCP
sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
sock.bind((host, port))
sock.listen()
sock.setblocking(False)

# Registrar socket servidor en el selector
sel.register(sock, selectors.EVENT_READ, accept)

print("Servidor iniciado en", (host, port))

try:
    while True:
        # Esperar eventos
        events = sel.select(timeout=1)

        for key, mask in events:
            if key.data == accept:
                # Nueva conexión
                callback = key.data
                callback(key.fileobj, mask)
            else:
                # Comunicación con sensor
                service_connection(key, mask)

        # Revisar sensores inactivos
        verificar_timeouts()

except KeyboardInterrupt:
    print("Servidor detenido manualmente")

finally:
    sel.close()