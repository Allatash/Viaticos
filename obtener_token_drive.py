"""Ejecutar UNA sola vez en tu PC para autorizar tu Google Drive:
    python obtener_token_drive.py <GOOGLE_CLIENT_ID> <GOOGLE_CLIENT_SECRET>
Abre el navegador, aceptas el permiso y se imprime el GOOGLE_REFRESH_TOKEN que debes guardar en .env / Render."""
import sys, webbrowser
from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.parse import parse_qs, urlencode, urlparse
import httpx

if len(sys.argv) != 3:
    sys.exit(__doc__)
cid, secreto = sys.argv[1], sys.argv[2]
PUERTO = 8085
REDIR = f"http://localhost:{PUERTO}"
recibido = {}


class Manejador(BaseHTTPRequestHandler):
    def do_GET(self):
        recibido["code"] = parse_qs(urlparse(self.path).query).get("code", [None])[0]
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.end_headers()
        self.wfile.write("Listo. Ya puedes cerrar esta pestaña y volver a la terminal.".encode())

    def log_message(self, *a):
        pass


url = "https://accounts.google.com/o/oauth2/v2/auth?" + urlencode({
    "client_id": cid, "redirect_uri": REDIR, "response_type": "code", "access_type": "offline",
    "prompt": "consent", "scope": "https://www.googleapis.com/auth/drive.file"})
print("Abriendo el navegador… si no se abre, copia este enlace:\n", url)
webbrowser.open(url)
HTTPServer(("localhost", PUERTO), Manejador).handle_request()
if not recibido.get("code"):
    sys.exit("No se recibió el código de autorización.")
r = httpx.post("https://oauth2.googleapis.com/token", data={
    "client_id": cid, "client_secret": secreto, "code": recibido["code"],
    "redirect_uri": REDIR, "grant_type": "authorization_code"})
print("\nGOOGLE_REFRESH_TOKEN=" + r.json().get("refresh_token", "") if r.is_success and r.json().get("refresh_token") else r.text)
