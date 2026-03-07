import pika
import sys
import os

def main():
    
    credentials = pika.PlainCredentials('admin', 'password123')
    
    connection = pika.BlockingConnection(
        pika.ConnectionParameters(
            host='127.0.0.1', 
            port=5672, 
            credentials=credentials
        )
    )
    channel = connection.channel()

   
    channel.queue_declare(queue='unachlidts', durable=True)

    def callback(ch, method, properties, body):
        mensaje = body.decode()
        print(f" [x] Recibido: {mensaje}")
        # Guardar en el archivo de texto
        with open("mensajes_recibidos.txt", "a") as f:
            f.write(mensaje + "\n")

    channel.basic_consume(
        queue='unachlidts', 
        on_message_callback=callback, 
        auto_ack=True
    )

    print(' [*] Esperando mensajes. Presione CTRL+C para salir')
    channel.start_consuming()

if __name__ == '__main__':  
    try:
        main()
    except KeyboardInterrupt:
        print('Interrumpido por el usuario')
        try:
            sys.exit(0)
        except SystemExit:
            os._exit(0)