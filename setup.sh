#!/bin/bash
# Instalador rápido de Uptime Guardian

echo "🛡️  Uptime Guardian - Instalador"
echo "================================"
echo ""

# Verificar Python
if ! command -v python3 &> /dev/null; then
    echo "❌ Python 3 no encontrado. Instálalo primero."
    exit 1
fi

echo "✅ Python 3 detectado"

# Crear venv (opcional)
read -p "¿Crear virtualenv? (recomendado) [Y/n]: " use_venv
if [[ "$use_venv" != "n" && "$use_venv" != "N" ]]; then
    python3 -m venv venv
    source venv/bin/activate
    echo "✅ Virtualenv creado y activado"
fi

# Instalar dependencias
echo "📦 Instalando dependencias..."
pip install -r requirements.txt

# Crear .env si no existe
if [ ! -f .env ]; then
    cp .env.example .env
    echo "✅ Archivo .env creado"
    echo ""
    echo "⚠️  IMPORTANTE: Edita .env con tus credenciales de Telegram:"
    echo "   nano .env"
    echo ""
else
    echo "⚠️  .env ya existe, no se sobrescribe"
fi

# Verificar config.json
if [ ! -f config.json ]; then
    echo "⚠️  config.json no encontrado. Se creará uno por defecto al ejecutar."
fi

echo ""
echo "✅ Instalación completa"
echo ""
echo "Próximos pasos:"
echo "1. Edita .env con tus credenciales de Telegram"
echo "2. (Opcional) Edita config.json con tus URLs"
echo "3. Ejecuta: python uptime_monitor.py"
echo ""
