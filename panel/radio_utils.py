import socket
import requests
import urllib3

from panel.models import AlertConfig


def check_radioenlace_status(radio, timeout=4):
   
    ip = (radio.publicIP or '').strip()
    port = int(radio.port or 0)
    if not ip or port <= 0:
        return 'Offline'

    urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)
    url = f"{radio.protocol}://{ip}:{port}/"
    try:
        resp = requests.get(url, timeout=timeout, verify=False, allow_redirects=True)
        if resp.status_code < 500:
            return 'Online'
    except Exception:
        pass

    # Fallback a verificación TCP directa si HTTP falla (ej. puerto no web o TLS estricto)
    try:
        with socket.create_connection((ip, port), timeout=timeout):
            return 'Online'
    except Exception:
        return 'Offline'


def send_radio_telegram_alert(radio, new_state):

    try:
        cfg = AlertConfig.objects.filter(device=None).first()
        if not cfg or not cfg.notify_on_offline:
            return False
        token = (cfg.telegram_bot_token or '').strip()
        chat_id = (cfg.telegram_chat_id or '').strip()
        if not token or not chat_id:
            return False

        ip_port = f"{radio.publicIP}:{radio.port}" if radio.port else (radio.publicIP or 'Sin IP')
        if new_state == 'Offline':
            text = (
                f"⚠️ *RADIOENLACE DESCONECTADO*\n"
                f"• *Zona:* {radio.zone}\n"
                f"• *Área:* {radio.area}\n"
                f"• *Destino:* `{radio.protocol}://{ip_port}`"
            )
        else:
            text = (
                f"✅ *RADIOENLACE EN LÍNEA*\n"
                f"• *Zona:* {radio.zone}\n"
                f"• *Área:* {radio.area}\n"
                f"• *Destino:* `{radio.protocol}://{ip_port}`"
            )

        requests.post(
            f"https://api.telegram.org/bot{token}/sendMessage",
            json={
                'chat_id': chat_id,
                'text': text,
                'parse_mode': 'Markdown',
            },
            timeout=5,
        )
        return True
    except Exception as e:
        print(f"[RADIOENLACE] Error enviando alerta Telegram: {e}")
        return False
