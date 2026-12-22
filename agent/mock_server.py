# agent/mock_server.py
from http.server import HTTPServer, BaseHTTPRequestHandler
import json


class AgentMockHandler(BaseHTTPRequestHandler):
    def do_POST(self):
        if self.path == '/api/v1/agent/report':
            length = int(self.headers['Content-Length'])
            data = json.loads(self.rfile.read(length).decode('utf-8'))

            print(f"\n✅ [MOCK] Получен отчет от: {data['machine_id']}")
            for res in data.get('results', []):
                print(f"   ├─ {res['check_id']}: {res['status']} | {res['message']}")

            # Эмулируем ответ сервера: принимаем отчет и меняем интервал на 5 сек для теста
            response = {
                "status": "accepted",
                "config_update": {
                    "check_interval_sec": 5
                }
            }

            self.send_response(200)
            self.send_header('Content-type', 'application/json')
            self.end_headers()
            self.wfile.write(json.dumps(response).encode('utf-8'))
        else:
            self.send_response(404)
            self.end_headers()

    def log_message(self, format, *args):
        pass  # Подавляем стандартный спам логами


if __name__ == '__main__':
    print("🚀 [MOCK SERVER] Запуск на порту 8000...")
    HTTPServer(('localhost', 8000), AgentMockHandler).serve_forever()