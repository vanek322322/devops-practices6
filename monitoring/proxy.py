import http.server
import socketserver
import json
import urllib.request
import urllib.error

# Внутренний адрес Mattermost
MATTERMOST_URL = "http://mattermost:8065/hooks/ssiq5zrapjbftezaix65ppz16a"

class ProxyHandler(http.server.BaseHTTPRequestHandler):
    def do_POST(self):
        try:
            content_length = int(self.headers.get('Content-Length', 0))
            post_data = self.rfile.read(content_length)
            data = json.loads(post_data.decode('utf-8'))
            
            title = "Grafana Alert"
            message = "Details in Grafana"
            if 'alerts' in data and len(data['alerts']) > 0:
                alert = data['alerts'][0]
                title = alert.get('labels', {}).get('alertname', 'Alert')
                message = alert.get('annotations', {}).get('summary', 'Check Grafana')

            # ФОРМИРУЕМ JSON С ЯВНЫМ УКАЗАНИЕМ КАНАЛА (URL-имя!)
            mm_payload = {
                "channel": "town-square", # <-- ВАЖНО: используем URL-имя канала
                "text": f"🚨 **{title}**\n{message}"
            }
            encoded_payload = json.dumps(mm_payload).encode('utf-8')

            req = urllib.request.Request(
                MATTERMOST_URL,
                data=encoded_payload,
                headers={'Content-Type': 'application/json'}, # <-- Возвращаем стандартный заголовок
                method='POST'
            )

            with urllib.request.urlopen(req) as response:
                pass

            print("✅ Успешно отправлено в Mattermost", flush=True)
            self.send_response(200)
            self.end_headers()
            self.wfile.write(b"OK")

        except urllib.error.HTTPError as e:
            error_body = e.read().decode('utf-8')
            print(f"❌ ОШИБКА MATTERMOST: {e.code} - {error_body}", flush=True)
            self.send_response(500)
            self.end_headers()
            self.wfile.write(b"Error")
        except Exception as e:
            print(f"❌ СИСТЕМНАЯ ОШИБКА: {e}", flush=True)
            self.send_response(500)
            self.end_headers()
            self.wfile.write(b"Error")

with socketserver.TCPServer(("", 5001), ProxyHandler) as httpd:
    print("🚀 Прокси запущен на порту 5001", flush=True)
    httpd.serve_forever()