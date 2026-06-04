"""
bridge.py — Ponte MQTT → PostgreSQL
Assina os tópicos do NodeMCU e persiste as mensagens no banco.

Uso:
  1. Copie .env.example para .env e preencha seus dados
  2. pip install -r requirements.txt
  3. python bridge.py
"""

import os
import json
import logging
from datetime import datetime

import paho.mqtt.client as mqtt
import psycopg2
from dotenv import load_dotenv

# ── Configuração de logging ───────────────────────────────────────────────────
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S"
)
log = logging.getLogger(__name__)

# ── Carrega variáveis do .env ─────────────────────────────────────────────────
load_dotenv()

MQTT_BROKER   = os.getenv("MQTT_BROKER", "localhost")
MQTT_PORT     = int(os.getenv("MQTT_PORT", 1883))
MQTT_USER     = os.getenv("MQTT_USER", "")
MQTT_PASSWORD = os.getenv("MQTT_PASSWORD", "")

DB_HOST     = os.getenv("DB_HOST", "localhost")
DB_PORT     = int(os.getenv("DB_PORT", 5432))
DB_NAME     = os.getenv("DB_NAME", "mqtt_nodemcu")
DB_USER     = os.getenv("DB_USER", "postgres")
DB_PASSWORD = os.getenv("DB_PASSWORD", "1234")

# Tópicos para assinar (# = wildcard, pega tudo abaixo)
TOPIC_ALL      = "casa-bernardo/nodemcu/#"
TOPIC_LED_CMD  = "casa-bernardo/nodemcu/led"
TOPIC_LED_STATUS = "casa-bernardo/nodemcu/status/led"
TOPIC_IP       = "casa-bernardo/nodemcu/ip"
TOPIC_STATUS   = "casa-bernardo/nodemcu/status"
TOPIC_UPTIME   = "casa-bernardo/nodemcu/uptime"

# ── Conexão com PostgreSQL ────────────────────────────────────────────────────
def get_db_connection():
    return psycopg2.connect(
        host=DB_HOST,
        port=DB_PORT,
        dbname=DB_NAME,
        user=DB_USER,
        password=DB_PASSWORD
    )

def salvar_log(conn, topic: str, payload: str):
    """Salva qualquer mensagem na tabela mqtt_logs."""
    with conn.cursor() as cur:
        cur.execute(
            "INSERT INTO mqtt_logs (topic, payload) VALUES (%s, %s)",
            (topic, payload)
        )
    conn.commit()

def salvar_comando_led(conn, command: str, status: str):
    """Salva o comando e o status do LED na tabela led_commands."""
    with conn.cursor() as cur:
        cur.execute(
            "INSERT INTO led_commands (command, status) VALUES (%s, %s)",
            (command, status)
        )
    conn.commit()

def salvar_status_device(conn, ip=None, status=None, uptime=None):
    """Salva o estado do dispositivo na tabela device_status."""
    with conn.cursor() as cur:
        cur.execute(
            """INSERT INTO device_status (ip, status, uptime_sec)
               VALUES (%s, %s, %s)""",
            (ip, status, uptime)
        )
    conn.commit()

# ── Callbacks MQTT ────────────────────────────────────────────────────────────
def on_connect(client, userdata, flags, rc):
    if rc == 0:
        log.info(f"Conectado ao Broker MQTT ({MQTT_BROKER}:{MQTT_PORT})")
        client.subscribe(TOPIC_ALL)
        log.info(f"Inscrito em: {TOPIC_ALL}")
    else:
        log.error(f"Falha ao conectar no Broker. Código: {rc}")

def on_disconnect(client, userdata, rc):
    log.warning("Desconectado do Broker MQTT. Reconectando...")

def on_message(client, userdata, msg):
    topic   = msg.topic
    payload = msg.payload.decode("utf-8").strip()
    conn    = userdata["db"]

    log.info(f"Mensagem recebida → [{topic}]: {payload}")

    try:
        # 1. Salva tudo no log geral
        salvar_log(conn, topic, payload)

        # 2. Processa tópicos específicos
        if topic == TOPIC_LED_CMD:
            status_led = "ligado" if payload == "1" else "desligado"
            salvar_comando_led(conn, command=payload, status=status_led)
            log.info(f"  → LED: {status_led} salvo em led_commands")

        elif topic == TOPIC_STATUS:
            salvar_status_device(conn, status=payload)
            log.info(f"  → Status '{payload}' salvo em device_status")

        elif topic == TOPIC_IP:
            salvar_status_device(conn, ip=payload)
            log.info(f"  → IP '{payload}' salvo em device_status")

        elif topic == TOPIC_UPTIME:
            salvar_status_device(conn, uptime=int(payload))
            log.info(f"  → Uptime {payload}s salvo em device_status")

    except Exception as e:
        log.error(f"Erro ao salvar no banco: {e}")
        conn.rollback()

# ── Main ──────────────────────────────────────────────────────────────────────
def main():
    log.info("Iniciando bridge MQTT → PostgreSQL...")

    # Conecta ao banco
    try:
        db_conn = get_db_connection()
        log.info(f"Conectado ao PostgreSQL ({DB_HOST}:{DB_PORT}/{DB_NAME})")
    except Exception as e:
        log.error(f"Erro ao conectar no PostgreSQL: {e}")
        return

    # Configura cliente MQTT
    client = mqtt.Client(userdata={"db": db_conn})
    client.on_connect    = on_connect
    client.on_disconnect = on_disconnect
    client.on_message    = on_message

    if MQTT_USER:
        client.username_pw_set(MQTT_USER, MQTT_PASSWORD)

    try:
        client.connect(MQTT_BROKER, MQTT_PORT, keepalive=60)
        log.info("Bridge rodando. Pressione Ctrl+C para parar.")
        client.loop_forever()
    except KeyboardInterrupt:
        log.info("Bridge encerrado pelo usuário.")
    except Exception as e:
        log.error(f"Erro de conexão MQTT: {e}")
    finally:
        db_conn.close()
        client.disconnect()

if __name__ == "__main__":
    main()
