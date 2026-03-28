#!/usr/bin/env python3

#Cliente TCP que simula un sensor.



import socket
import time
import random

host = "192.168.0.18"  # IP del servidor
port = 5000

# Crear socket TCP
sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
sock.connect((host, port))

# Identificador del sensor 
sensor_id = "temp01"

try:
    while True:
        # Generar un valor aleatorio para la temperatura
        valor = round(random.uniform(20, 45), 2)

        # Crear mensaje en formato requerido
        mensaje = f"{sensor_id},{valor}\n"

        # Enviar datos al servidor
        sock.sendall(mensaje.encode())

        print("Enviado:", mensaje.strip())

        # Esperar 2 segundos antes de enviar el siguiente dato
        time.sleep(2)

except KeyboardInterrupt:
    print("Sensor detenido manualmente")

finally:
    sock.close()