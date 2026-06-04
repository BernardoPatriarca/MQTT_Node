// include/config.example.h
// Copie este arquivo para config.h e preencha com seus dados reais.
// NUNCA envie config.h ao GitHub.

#ifndef CONFIG_H
#define CONFIG_H

// Configurações Wi-Fi
#define WIFI_SSID "SEU_SSID_AQUI"
#define WIFI_PASSWORD "SUA_SENHA_WIFI_AQUI"

// Configurações do Broker MQTT
#define MQTT_BROKER "IP_DO_BROKER_AQUI" // ex: 192.168.0.10
#define MQTT_PORT 1883
#define MQTT_USER "SEU_USUARIO_MQTT"   // deixe "" se não usar
#define MQTT_PASSWORD "SUA_SENHA_MQTT" // deixe "" se não usar
#define MQTT_CLIENT_ID "nodemcu-sala"

// Tópicos MQTT
#define TOPIC_LED_CMD "casa/nodemcu/led"
#define TOPIC_LED_STATUS "casa/nodemcu/status/led"
#define TOPIC_IP "casa/nodemcu/ip"
#define TOPIC_STATUS "casa/nodemcu/status"
#define TOPIC_UPTIME "casa/nodemcu/uptime"

#endif