
import http.server
import socketserver
import json
from urllib.parse import urlparse, parse_qs, urlencode
import urllib.request

PORT = 8000
KEMENAG_API_URL = 'https://admin-kong-gateway.kemenag.go.id/api/simkah4/api/daftarnikah/findData'
TOKEN = '9f4239d8948d3521e929f07f28717d6f'

class MyHttpRequestHandler(http.server.SimpleHTTPRequestHandler):
    def do_GET(self):
        parsed_path = urlparse(self.path)
        
        if parsed_path.path == '/cek':
            query_components = parse_qs(parsed_path.query)
            nomor_akta = query_components.get("entry", [None])[0]

            if not nomor_akta:
                self.send_response(400)
                self.send_header("Content-type", "application/json")
                self.end_headers()
                self.wfile.write(json.dumps({'error': 'Nomor entry tidak boleh kosong.'}).encode('utf-8'))
                return

            try:
                # Siapkan POST request ke API Kemenag
                form_data = urlencode({'no_akta': nomor_akta, 'token': TOKEN}).encode()
                
                req = urllib.request.Request(KEMENAG_API_URL, data=form_data, method='POST')
                req.add_header('x-requested-with', 'XMLHttpRequest')
                req.add_header('Origin', 'https://pusaka-v3.kemenag.go.id')
                req.add_header('Referer', 'https://pusaka-v3.kemenag.go.id/')
                req.add_header('User-Agent', 'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/138.0.0.0 Safari/537.36')

                # Lakukan request dan alirkan responsnya
                with urllib.request.urlopen(req) as response:
                    self.send_response(response.status)
                    for key, value in response.getheaders():
                        # Hindari mengirim header 'Transfer-Encoding' karena bisa menyebabkan masalah
                        if key.lower() not in ['transfer-encoding', 'connection', 'content-encoding']:
                            self.send_header(key, value)
                    self.end_headers()
                    self.wfile.write(response.read())

            except Exception as e:
                self.send_response(500)
                self.send_header("Content-type", "application/json")
                self.end_headers()
                self.wfile.write(json.dumps({'error': f'Error saat menghubungi API: {e}'}).encode('utf-8'))
            
            return

        # Untuk request lain, sajikan file seperti biasa (termasuk index.html di root)
        return http.server.SimpleHTTPRequestHandler.do_GET(self)

with socketserver.TCPServer(("", PORT), MyHttpRequestHandler) as httpd:
    print(f"Server Python berjalan di http://localhost:{PORT}")
    httpd.serve_forever()
