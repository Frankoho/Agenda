import hashlib
import hmac
import secrets

def huella(clave, sal):
    return hashlib.scrypt(clave.encode(), salt=sal.encode(), n=2**14, r=8, p=5).hex()

def proteger(clave):
    sal = secrets.token_hex(16)
    return sal + "$" + huella(clave, sal)

def revisar(clave, guardado):
    sal, original = guardado.split("$")
    nueva = huella(clave, sal)
    return hmac.compare_digest(nueva, original)

if __name__ == "__main__":
    guardado = proteger("mate123")
    print(guardado)
    print(revisar("mate123", guardado))
    print(revisar("cafe456", guardado))