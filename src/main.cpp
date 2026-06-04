#include <Arduino.h>
#include <ESP8266WiFi.h>
#include <PubSubClient.h>
#include "config.h"

// LED interno do NodeMCU (pino D4 = GPIO2, active LOW)
#define LED_PIN LED_BUILTIN

WiFiClient   wifiClient;
PubSubClient mqttClient(wifiClient);

// ─── Conexão Wi-Fi ───────────────────────────────────────────────────────────
void connectWiFi() {
  Serial.print("Conectando ao Wi-Fi");
  WiFi.begin(WIFI_SSID, WIFI_PASSWORD);

  while (WiFi.status() != WL_CONNECTED) {
    delay(500);
    Serial.print(".");
  }

  Serial.println("\nWi-Fi conectado!");
  Serial.print("IP: ");
  Serial.println(WiFi.localIP());
}

// ─── Callback: mensagem MQTT recebida ────────────────────────────────────────
void onMessage(char* topic, byte* payload, unsigned int length) {
  String msg;
  for (unsigned int i = 0; i < length; i++) {
    msg += (char)payload[i];
  }

  Serial.printf("Mensagem recebida [%s]: %s\n", topic, msg.c_str());

  if (String(topic) == TOPIC_LED_CMD) {
    if (msg == "1") {
      digitalWrite(LED_PIN, LOW);   // LED_BUILTIN é active LOW
      mqttClient.publish(TOPIC_LED_STATUS, "ligado");
      Serial.println("LED LIGADO");
    } else if (msg == "0") {
      digitalWrite(LED_PIN, HIGH);
      mqttClient.publish(TOPIC_LED_STATUS, "desligado");
      Serial.println("LED DESLIGADO");
    }
  }
}

// ─── Conexão MQTT ─────────────────────────────────────────────────────────────
void connectMQTT() {
  while (!mqttClient.connected()) {
    Serial.print("Conectando ao Broker MQTT...");

    bool connected = (strlen(MQTT_USER) > 0)
      ? mqttClient.connect(MQTT_CLIENT_ID, MQTT_USER, MQTT_PASSWORD,
                           TOPIC_STATUS, 1, true, "offline")
      : mqttClient.connect(MQTT_CLIENT_ID,
                           nullptr, nullptr,
                           TOPIC_STATUS, 1, true, "offline");

    if (connected) {
      Serial.println(" conectado!");

      // Publica status online com retain
      mqttClient.publish(TOPIC_STATUS, "online", true);

      // Publica o IP
      String ip = WiFi.localIP().toString();
      mqttClient.publish(TOPIC_IP, ip.c_str(), true);

      // Inscreve no tópico de comando do LED
      mqttClient.subscribe(TOPIC_LED_CMD);
      Serial.printf("Inscrito em: %s\n", TOPIC_LED_CMD);

    } else {
      Serial.printf(" falhou (rc=%d). Tentando em 5s...\n",
                    mqttClient.state());
      delay(5000);
    }
  }
}

// ─── Setup ───────────────────────────────────────────────────────────────────
void setup() {
  Serial.begin(115200);
  pinMode(LED_PIN, OUTPUT);
  digitalWrite(LED_PIN, HIGH); // LED começa desligado (active LOW)

  connectWiFi();

  mqttClient.setServer(MQTT_BROKER, MQTT_PORT);
  mqttClient.setCallback(onMessage);

  connectMQTT();
}

// ─── Loop ────────────────────────────────────────────────────────────────────
void loop() {
  if (!mqttClient.connected()) {
    connectMQTT();
  }

  mqttClient.loop();

  // Publica uptime a cada 30 segundos
  static unsigned long lastUptime = 0;
  if (millis() - lastUptime >= 30000) {
    lastUptime = millis();
    unsigned long uptimeSec = millis() / 1000;
    mqttClient.publish(TOPIC_UPTIME, String(uptimeSec).c_str());
    Serial.printf("Uptime publicado: %lu s\n", uptimeSec);
  }
}