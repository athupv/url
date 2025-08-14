import http.server
import socketserver
import urllib.parse
import random
import string
import os  # For Render's dynamic PORT

PORT = int(os.environ.get("PORT", 8000))  # Read port from environment
url_map = {}

# Load HTML templates
def load_template(name):
    with open(os.path.join("templates", name), "r", encoding="utf-8") as f:
        return f.read()

PAGE_TEMPLATE = load_template("index.html")
DATA_TEMPLATE = load_template("data.html")

class ShortenerHandler(http.server.SimpleHTTPRequestHandler):
    def do_GET(self):
        if self.path == "/":
            self.respond(PAGE_TEMPLATE.format(message=""))
        elif self.path == "/data":
            rows = "".join(
                f"<tr><td>{code}</td><td><a href='{url}'>{url}</a></td></tr>"
                for code, url in url_map.items()
            )
            self.respond(DATA_TEMPLATE.format(rows=rows))
        elif self.path.startswith("/static/"):
            return http.server.SimpleHTTPRequestHandler.do_GET(self)
        elif self.path.strip("/") in url_map:
            long_url = url_map[self.path.strip("/")]
            self.send_response(302)
            self.send_header('Location', long_url)
            self.end_headers()
        else:
            self.send_error(404, "Not Found")

    def do_POST(self):
        length = int(self.headers['Content-Length'])
        body = self.rfile.read(length).decode("utf-8")
        params = urllib.parse.parse_qs(body)
        long_url = params.get("long_url", [""])[0]

        if long_url:
            short_code = self.generate_code()
            url_map[short_code] = long_url
            short_url = f"http://localhost:{PORT}/{short_code}"
            message = f"<p>Short URL: <a href='{short_url}'>{short_url}</a></p>"
        else:
            message = "<p style='color:red;'>Invalid URL!</p>"

        self.respond(PAGE_TEMPLATE.format(message=message))

    def respond(self, html):
        self.send_response(200)
        self.send_header("Content-type", "text/html; charset=utf-8")
        self.end_headers()
        self.wfile.write(html.encode("utf-8"))

    def generate_code(self, length=6):
        return ''.join(random.choices(string.ascii_letters + string.digits, k=length))


if __name__ == "__main__":
    with socketserver.TCPServer(("", PORT), ShortenerHandler) as httpd:
        print(f"Server running at http://localhost:{PORT}")
        httpd.serve_forever()
