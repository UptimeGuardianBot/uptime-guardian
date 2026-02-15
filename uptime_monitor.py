#!/usr/bin/env python3
"""
Uptime Guardian - Monitor de sitios web con alertas Telegram
Detecta cuando un sitio cae o se recupera y envía notificaciones instantáneas.
"""

import os
import json
import time
import requests
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Optional

class UptimeMonitor:
    def __init__(self, config_path: str = "config.json", state_path: str = "state.json"):
        self.config_path = config_path
        self.state_path = state_path
        self.config = self._load_config()
        self.state = self._load_state()
        
        # Cargar credenciales desde .env
        self.bot_token = os.environ.get("TELEGRAM_BOT_TOKEN")
        self.chat_id = os.environ.get("TELEGRAM_CHAT_ID")
        
        if not self.bot_token or not self.chat_id:
            raise ValueError("⚠️ TELEGRAM_BOT_TOKEN y TELEGRAM_CHAT_ID deben estar configurados en .env")
    
    def _load_config(self) -> Dict:
        """Carga la configuración de sitios a monitorear"""
        if not Path(self.config_path).exists():
            default_config = {
                "check_interval_seconds": 60,
                "request_timeout_seconds": 10,
                "websites": [
                    {
                        "name": "Example Site",
                        "url": "https://example.com",
                        "expected_status": 200
                    }
                ]
            }
            with open(self.config_path, 'w') as f:
                json.dump(default_config, f, indent=2)
            print(f"✅ Creado {self.config_path} con configuración por defecto")
            return default_config
        
        with open(self.config_path, 'r') as f:
            return json.load(f)
    
    def _load_state(self) -> Dict:
        """Carga el estado previo (para detectar cambios)"""
        if not Path(self.state_path).exists():
            return {}
        
        with open(self.state_path, 'r') as f:
            return json.load(f)
    
    def _save_state(self):
        """Guarda el estado actual"""
        with open(self.state_path, 'w') as f:
            json.dump(self.state, f, indent=2)
    
    def _send_telegram(self, message: str):
        """Envía mensaje por Telegram"""
        url = f"https://api.telegram.org/bot{self.bot_token}/sendMessage"
        payload = {
            "chat_id": self.chat_id,
            "text": message,
            "parse_mode": "Markdown"
        }
        
        try:
            resp = requests.post(url, json=payload, timeout=10)
            if resp.status_code != 200:
                print(f"⚠️ Error enviando Telegram: {resp.status_code}")
        except Exception as e:
            print(f"⚠️ Error conectando a Telegram: {e}")
    
    def _check_website(self, site: Dict) -> Dict:
        """Verifica el estado de un sitio web"""
        url = site["url"]
        expected_status = site.get("expected_status", 200)
        timeout = self.config.get("request_timeout_seconds", 10)
        
        result = {
            "url": url,
            "name": site["name"],
            "timestamp": datetime.now().isoformat(),
            "is_up": False,
            "status_code": None,
            "response_time_ms": None,
            "error": None
        }
        
        try:
            start = time.time()
            resp = requests.get(url, timeout=timeout, allow_redirects=True, verify=True)
            elapsed_ms = int((time.time() - start) * 1000)
            
            result["status_code"] = resp.status_code
            result["response_time_ms"] = elapsed_ms
            result["is_up"] = (resp.status_code == expected_status)
            
        except requests.exceptions.Timeout:
            result["error"] = "Timeout"
        except requests.exceptions.ConnectionError:
            result["error"] = "Connection Error"
        except Exception as e:
            result["error"] = str(e)
        
        return result
    
    def _handle_status_change(self, site_name: str, result: Dict):
        """Detecta cambios de estado y envía alertas"""
        url = result["url"]
        is_up = result["is_up"]
        
        # Estado previo
        prev_state = self.state.get(url, {})
        prev_up = prev_state.get("is_up", None)
        
        # Actualizar estado
        self.state[url] = {
            "name": site_name,
            "is_up": is_up,
            "last_check": result["timestamp"],
            "status_code": result["status_code"],
            "error": result["error"]
        }
        
        # Detectar cambio
        if prev_up is None:
            # Primera vez que se chequea
            status_emoji = "✅" if is_up else "🔴"
            msg = (
                f"{status_emoji} *Uptime Guardian*\n\n"
                f"Sitio: `{site_name}`\n"
                f"URL: {url}\n"
                f"Estado inicial: {'UP' if is_up else 'DOWN'}\n"
                f"Timestamp: {result['timestamp']}"
            )
            self._send_telegram(msg)
        
        elif prev_up != is_up:
            # Cambio de estado
            if is_up:
                # Sitio se recuperó
                msg = (
                    f"✅ *SITIO RECUPERADO*\n\n"
                    f"Sitio: `{site_name}`\n"
                    f"URL: {url}\n"
                    f"Status: {result['status_code']}\n"
                    f"Tiempo de respuesta: {result['response_time_ms']}ms\n"
                    f"Timestamp: {result['timestamp']}"
                )
            else:
                # Sitio cayó
                error_info = result.get("error", "Unknown")
                msg = (
                    f"🔴 *SITIO CAÍDO*\n\n"
                    f"Sitio: `{site_name}`\n"
                    f"URL: {url}\n"
                    f"Error: {error_info}\n"
                    f"Timestamp: {result['timestamp']}"
                )
            
            self._send_telegram(msg)
        
        self._save_state()
    
    def check_all(self):
        """Verifica todos los sitios configurados"""
        websites = self.config.get("websites", [])
        
        if not websites:
            print("⚠️ No hay sitios configurados en config.json")
            return
        
        print(f"\n🔍 Verificando {len(websites)} sitio(s)...")
        
        for site in websites:
            name = site["name"]
            result = self._check_website(site)
            
            status = "✅ UP" if result["is_up"] else "🔴 DOWN"
            print(f"  {status} | {name} | {result.get('response_time_ms', 'N/A')}ms")
            
            self._handle_status_change(name, result)
    
    def run_continuous(self):
        """Ejecuta el monitor en modo continuo"""
        interval = self.config.get("check_interval_seconds", 60)
        
        print(f"🚀 Uptime Guardian iniciado")
        print(f"📊 Intervalo: {interval}s")
        print(f"📍 Monitoreando {len(self.config.get('websites', []))} sitio(s)")
        print(f"📱 Alertas: Telegram\n")
        
        try:
            while True:
                self.check_all()
                print(f"⏳ Próximo check en {interval}s...\n")
                time.sleep(interval)
        except KeyboardInterrupt:
            print("\n👋 Monitor detenido por usuario")


def main():
    # Intentar cargar .env si existe python-dotenv
    try:
        from dotenv import load_dotenv
        load_dotenv()
    except ImportError:
        # Si no está instalado, asume que las variables ya están en el entorno
        pass
    
    monitor = UptimeMonitor()
    
    # Check único o modo continuo
    import sys
    if len(sys.argv) > 1 and sys.argv[1] == "--once":
        monitor.check_all()
    else:
        monitor.run_continuous()


if __name__ == "__main__":
    main()
