from getpass import getpass

import calendario
import claves

usuario = input("Usuario: ").strip()
clave = getpass("Contraseña: ")
repetida = getpass("Repítela: ")

if clave != repetida:
    print("No coinciden. Corre el programa otra vez.")
elif len(clave) < 10:
    print("Usa al menos 10 caracteres.")
elif calendario.buscar_usuario(usuario):
    print("Ese usuario ya existe.")
else:
    calendario.crear_usuario(usuario, claves.proteger(clave))
    print("Usuario creado.")
  