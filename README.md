# 🛡️ Uptime Guardian

**Monitor de sitios web con alertas instantáneas por Telegram**

Detecta automáticamente cuando tus sitios web caen o se recuperan, enviándote notificaciones al instante.

---

## 💰 Purchase

**Price:** $2 USD in Bitcoin  
**Delivery:** 15-35 minutes after payment confirmation  
**[→ Payment Instructions (PURCHASE.md)](PURCHASE.md)**

---

## 🎯 ¿Qué hace?

- ✅ Monitorea múltiples sitios web simultáneamente
- 📱 Alertas instantáneas por Telegram (caída/recuperación)
- ⚡ Configuración en <5 minutos
- 🔄 Ejecutable como cron job o servicio continuo
- 💾 Evita spam: solo alerta cuando hay cambios de estado
- 📊 Registra tiempo de respuesta y códigos HTTP

---

## 🚀 Instalación Rápida

### 1. Clonar/Descargar
```bash
# Si lo descargaste como .zip
unzip uptime-guardian.zip
cd uptime-guardian
```

### 2. Instalar dependencias
```bash
pip install -r requirements.txt
```

### 3. Configurar Telegram Bot

#### a) Crear el bot:
1. Abre Telegram y busca `@BotFather`
2. Envía `/newbot` y sigue las instrucciones
3. Copia el token que te da (formato: `123456789:ABCdef...`)

#### b) Obtener tu Chat ID:
1. Busca tu bot en Telegram y envíale `/start`
2. Abre en tu navegador:
   ```
   https://api.telegram.org/bot<TU_TOKEN>/getUpdates
   ```
3. Busca el campo `"chat":{"id":123456789}` y copia ese número

#### c) Configurar credenciales:
```bash
cp .env.example .env
nano .env  # O usa tu editor favorito
```

Edita `.env` y reemplaza:
```bash
TELEGRAM_BOT_TOKEN=<tu-token-aquí>
TELEGRAM_CHAT_ID=<tu-chat-id-aquí>
```

### 4. Configurar sitios a monitorear
Edita `config.json` con tus URLs:
```json
{
  "check_interval_seconds": 60,
  "request_timeout_seconds": 10,
  "websites": [
    {
      "name": "Mi Sitio Web",
      "url": "https://ejemplo.com",
      "expected_status": 200
    },
    {
      "name": "Mi API",
      "url": "https://api.ejemplo.com/health",
      "expected_status": 200
    }
  ]
}
```

### 5. ¡Listo! Ejecutar
```bash
python uptime_monitor.py
```

---

## 📋 Modos de Uso

### Modo Continuo (recomendado)
El script se ejecuta indefinidamente, checkeando cada X segundos:
```bash
python uptime_monitor.py
```

### Check Único
Para probar o usar con cron:
```bash
python uptime_monitor.py --once
```

### Ejecutar con cron (Linux/Mac)
```bash
# Editar crontab
crontab -e

# Agregar línea (ejemplo: cada 5 minutos)
*/5 * * * * cd /ruta/a/uptime-guardian && python uptime_monitor.py --once
```

### Ejecutar como servicio (systemd)
Crear `/etc/systemd/system/uptime-guardian.service`:
```ini
[Unit]
Description=Uptime Guardian Monitor
After=network.target

[Service]
Type=simple
User=tu-usuario
WorkingDirectory=/ruta/a/uptime-guardian
ExecStart=/usr/bin/python3 /ruta/a/uptime-guardian/uptime_monitor.py
Restart=always

[Install]
WantedBy=multi-user.target
```

Activar:
```bash
sudo systemctl enable uptime-guardian
sudo systemctl start uptime-guardian
```

---

## 🔧 Configuración Avanzada

### config.json

| Campo | Descripción | Por defecto |
|-------|-------------|-------------|
| `check_interval_seconds` | Segundos entre cada verificación | `60` |
| `request_timeout_seconds` | Timeout HTTP antes de marcar como caído | `10` |
| `websites[].name` | Nombre descriptivo del sitio | - |
| `websites[].url` | URL completa a verificar | - |
| `websites[].expected_status` | Código HTTP esperado (200, 301, etc.) | `200` |

### Alertas Telegram

El bot envía mensajes cuando:
1. **Primera vez**: Estado inicial del sitio
2. **Sitio cae**: 🔴 Error + detalles
3. **Sitio se recupera**: ✅ Tiempo de respuesta

**Formato del mensaje de caída:**
```
🔴 SITIO CAÍDO

Sitio: Mi Sitio Web
URL: https://ejemplo.com
Error: Connection Error
Timestamp: 2026-02-15T11:30:00
```

**Formato del mensaje de recuperación:**
```
✅ SITIO RECUPERADO

Sitio: Mi Sitio Web
URL: https://ejemplo.com
Status: 200
Tiempo de respuesta: 342ms
Timestamp: 2026-02-15T11:35:00
```

---

## 🐛 Troubleshooting

### Error: "TELEGRAM_BOT_TOKEN no configurado"
- Verifica que existe `.env` (no `.env.example`)
- Asegúrate de que las variables no tengan espacios extras
- Si usas cron, carga explícitamente: `source .env && python...`

### No recibo alertas
1. Verifica que el bot esté iniciado (búscalo en Telegram y envíale `/start`)
2. Confirma el Chat ID con `/getUpdates`
3. Revisa que el token sea correcto

### Falsos positivos
- Aumenta `request_timeout_seconds` en `config.json`
- Verifica que la URL sea accesible desde tu servidor
- Algunos sitios bloquean requests automatizados (revisa User-Agent)

---

## 📦 Archivos Generados

- **state.json**: Guarda el último estado conocido de cada sitio (no commitear)
- **config.json**: Tu configuración de sitios (puedes commitearlo sin secretos)

---

## 🔒 Seguridad

✅ Tokens en `.env` (nunca hardcodeados)  
✅ `.gitignore` protege secretos  
✅ Validación SSL en requests (verify=True)  
✅ Timeouts para evitar bloqueos  

---

## 📄 Licencia

MIT License - Usa libremente en proyectos personales o comerciales.

---

## 🤝 Soporte

¿Problemas? Contacta al vendedor para asistencia.

**Hecho con ☕ para devs que necesitan dormir tranquilos sabiendo que sus sitios están monitoreados.**
