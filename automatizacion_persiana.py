import time
import network
from machine import Pin
from umqtt.simple import MQTTClient
from machine import reset

# Configuración de los relés de la persiana
relay_cerrar = Pin(16, Pin.OUT)
relay_cerrar.value(1) # Apagado por defecto
relay_abrir = Pin(17, Pin.OUT)
relay_abrir.value(1)  # Apagado por defecto

## Conexión a WiFi ##
wifi_ssid = "<tu_red>"
wifi_password = "<tu_pwd>"

wlan = network.WLAN(network.STA_IF)
wlan.active(True)
wlan.connect(wifi_ssid, wifi_password)

n = 0
while wlan.isconnected() == False:
    if n < 10:
        print(f'Waiting for connection...{n}')
        time.sleep(2)
    else:
        print("Reiniciando por falta de WiFi...")
        reset()
    n = n + 1

print("Conectado a WiFi")

## Conexión a MQTT ##
mqtt_host = "<servidor_mqtt>"
mqtt_username = "<usuario_mqtt>"  
mqtt_password = "<pwd_mqtt>"  
mqtt_receive_topic = "persiana"  
mqtt_client_id = "<id_cliente_mqtt>"

mqtt_client = MQTTClient(
        client_id=mqtt_client_id,
        server=mqtt_host,
        user=mqtt_username,
        password=mqtt_password)

# Función que ejecuta las órdenes de la persiana
def mqtt_subscription_callback(topic, message):
    print(f'Topic {topic} mensaje recibido {message}')

    # Recibe mensaje cerrar
    if b'cerrar' in message:
        print("Cerrando persiana")
        relay_cerrar.value(0)  # Activa el relé de bajada
        time.sleep(.8)         # Pulso de 0.8 segundos
        relay_cerrar.value(1)  # Desactiva el relé
    
    # Recibe mensaje abrir
    if b'abrir' in message:
        print("Abriendo persiana")
        relay_abrir.value(0)   # Activa el relé de subida
        time.sleep(.8)         # Pulso de 0.8 segundos
        relay_abrir.value(1)   # Desactiva el relé

# Suscripción al topic
mqtt_client.set_callback(mqtt_subscription_callback)
mqtt_client.connect()
mqtt_client.subscribe(mqtt_receive_topic)
print("Conectado a MQTT y listo para mover la persiana")

# Bucle principal de espera
try:
    while True:
        mqtt_client.wait_msg()  # Se queda esperando un comando ('abrir' o 'cerrar')
        
except Exception as e:
    print(f'Error en el bucle MQTT: {e}')
finally:
    mqtt_client.disconnect()