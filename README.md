## 👥 Grupo

| | |
|---|---|
| 👤 | Bernardo Patriarca |
| 👤 | Matheus Henrique Braun Nunes |
| 👤 | Lucas Pansera |

# 🔌 mqtt-nodemcu

Integração entre **NodeMCU ESP8266** e um **Broker MQTT**, permitindo controle remoto de um LED físico via mensagens MQTT e monitoramento do dispositivo em tempo real.

## 📐 Arquitetura

```
[MQTT Explorer / mosquitto_pub]
           |
           | publica comando (0 ou 1)
           ▼
  [Mosquitto Broker :1883]
           |
           | repassa para quem está inscrito
           ▼
  [NodeMCU ESP8266]
     • Liga/desliga LED
     • Publica IP, status e uptime
```

## ✅ Funcionalidades

- Recebe comandos remotos via MQTT para ligar/desligar o LED
- Publica confirmação após executar o comando
- Publica IP local do dispositivo ao conectar
- Publica status `online` / `offline` (Last Will Testament)
- Publica `uptime` (segundos desde o boot) a cada 30 segundos

---

## 📦 Dependências

- [PlatformIO](https://platformio.org/) com extensão no VS Code
- Biblioteca: [`knolleary/PubSubClient`](https://github.com/knolleary/pubsubclient) (instalada automaticamente via `platformio.ini`)
- [Mosquitto MQTT Broker](https://mosquitto.org/download/) rodando localmente ou em rede
- [MQTT Explorer](https://mqtt-explorer.com/) (opcional, para visualização)

---

## 🗂️ Estrutura do Projeto

```
mqtt-nodemcu/
├── src/
│   └── main.cpp              # Código principal do NodeMCU
├── include/
│   ├── config.h              # ⚠️ Suas credenciais reais (NÃO vai ao GitHub)
│   └── config.example.h     # Template de configuração (vai ao GitHub)
├── platformio.ini            # Configuração do PlatformIO
├── .gitignore                # Garante que config.h não seja enviado
└── README.md
```

---

## ⚙️ Como Configurar

### 1. Clone o repositório

```bash
git clone https://github.com/usuario-exemplo/mqtt-nodemcu.git
cd mqtt-nodemcu
```

### 2. Crie o arquivo de configuração

Copie o arquivo de exemplo:

```bash
# Linux / Mac
cp include/config.example.h include/config.h

# Windows (PowerShell)
copy include\config.example.h include\config.h
```

### 3. Edite o `include/config.h` com seus dados reais

```cpp
#ifndef MQTT_NODE_CONFIG_H
#define MQTT_NODE_CONFIG_H

// Configurações Wi-Fi
#define WIFI_SSID     "MinhaRedeWiFi"       // Nome da sua rede 2.4GHz
#define WIFI_PASSWORD "minha-senha-wifi"    // Senha do Wi-Fi

// Configurações do Broker MQTT
#define MQTT_BROKER    "192.168.1.100"      // IP do PC com Mosquitto
#define MQTT_PORT      1883
#define MQTT_USER      ""                   // Deixe vazio se não usar autenticação
#define MQTT_PASSWORD  ""
#define MQTT_CLIENT_ID "nodemcu-sala"

// Tópicos MQTT
#define TOPIC_LED_CMD    "casa/nodemcu/led"
#define TOPIC_LED_STATUS "casa/nodemcu/status/led"
#define TOPIC_IP         "casa/nodemcu/ip"
#define TOPIC_STATUS     "casa/nodemcu/status"
#define TOPIC_UPTIME     "casa/nodemcu/uptime"

#endif
```

> ⚠️ **Importante:** O NodeMCU ESP8266 suporta apenas redes **2.4GHz**. Redes 5GHz são invisíveis para ele.

> ⚠️ Use o IP real do seu PC (descubra com `ipconfig` no Windows ou `ifconfig` no Linux/Mac). Nunca use `"localhost"`.

---

## 🚀 Como Executar

### 1. Inicie o Mosquitto Broker

Abra o **Prompt de Comando como Administrador** e rode:

```bash
cd "C:\Program Files\mosquitto"
mosquitto -c mosquitto.conf -v
```

Deixe essa janela aberta. O arquivo `mosquitto.conf` deve conter:

```
listener 1883
allow_anonymous true
```

### 2. Grave o firmware no NodeMCU

Conecte o NodeMCU via USB e, no VS Code com PlatformIO, clique em **Upload** (ícone ➡️) ou rode no terminal:

```bash
pio run --target upload
```

### 3. Abra o Serial Monitor

```bash
pio device monitor
```

Você deve ver:

```
Conectando ao Wi-Fi......
Wi-Fi conectado!
IP: 192.168.1.105
Conectando ao Broker MQTT... conectado!
Inscrito em: casa/nodemcu/led
```

---

## 📡 Tópicos MQTT

| Tópico | Direção | Payload | Descrição |
|---|---|---|---|
| `casa/nodemcu/led` | ← recebe | `1` ou `0` | Liga ou desliga o LED |
| `casa/nodemcu/status/led` | → publica | `ligado` / `desligado` | Confirmação do estado do LED |
| `casa/nodemcu/ip` | → publica | ex: `192.168.1.105` | IP local do dispositivo |
| `casa/nodemcu/status` | → publica | `online` / `offline` | Status de conexão (LWT) |
| `casa/nodemcu/uptime` | → publica | ex: `3600` | Segundos desde o boot |

---

## 🧪 Como Testar

### Via MQTT Explorer (recomendado)

1. Abra o [MQTT Explorer](https://mqtt-explorer.com/)
2. Conecte em `localhost` porta `1883`
3. No painel direito, localize a área **Publish**
4. Preencha:
   - **Topic:** `casa/nodemcu/led`
   - **Formato:** `raw`
   - **Message:** `1`
5. Clique em **PUBLISH** → LED acende
6. Repita com message `0` → LED apaga

### Via linha de comando

Abra dois terminais:

**Terminal 1 — Monitorar em tempo real:**
```bash
"C:\Program Files\mosquitto\mosquitto_sub.exe" -h localhost -t "casa/nodemcu/#" -v
```

**Terminal 2 — Enviar comandos:**
```bash
# Ligar o LED
"C:\Program Files\mosquitto\mosquitto_pub.exe" -h localhost -t "casa/nodemcu/led" -m "1"

# Desligar o LED
"C:\Program Files\mosquitto\mosquitto_pub.exe" -h localhost -t "casa/nodemcu/led" -m "0"
```

---

## 🔒 Segurança

O arquivo `include/config.h` está listado no `.gitignore` e **nunca deve ser enviado ao GitHub**.

Use sempre o `include/config.example.h` como referência ao compartilhar o projeto. Nenhuma senha, IP privado, token ou credencial real deve estar no repositório.

---

## 🛠️ Solução de Problemas

| Sintoma | Causa provável | Solução |
|---|---|---|
| `Conectando ao Wi-Fi...` infinito | SSID/senha errados ou rede 5GHz | Corrija o `config.h` e use rede 2.4GHz |
| `falhou (rc=-2)` no MQTT | IP do broker errado ou firewall | Verifique o IP com `ipconfig` e libere a porta 1883 |
| LED não reage ao comando | Tópico errado no MQTT Explorer | Use exatamente o mesmo tópico do `config.h` |
| Serial Monitor mostra símbolos | Baud rate errado | Configure para **115200** |

---

## 📋 Checklist de Entrega

- [x] Projeto publicado no GitHub
- [x] `README.md` com instruções completas
- [x] `include/config.example.h` presente no repositório
- [x] `include/config.h` listado no `.gitignore`
- [x] Nenhuma credencial real enviada ao GitHub
- [x] LED responde aos payloads `1` e `0`
- [x] Publica `ip`, `status` e `uptime` no Broker