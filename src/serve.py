"""HTTP-сервер витрины: корректные заголовки для PDF и принудительное скачивание."""
import http.server
import os
import socketserver

os.chdir(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "public"))

ATTACHMENT = {
    ".pdf": "application/pdf",
    ".zip": "application/zip",
    ".md": "text/markdown; charset=utf-8",
}


class Handler(http.server.SimpleHTTPRequestHandler):
    def end_headers(self):
        self.send_header("Cache-Control", "no-store")
        self.send_header("Access-Control-Allow-Origin", "*")
        super().end_headers()

    def send_head(self):
        # ?download=1 → отдать файл как вложение, чтобы браузер гарантированно сохранил его
        path = self.translate_path(self.path)
        query = self.path.split("?", 1)[1] if "?" in self.path else ""
        force_download = "download=1" in query
        if force_download and os.path.isfile(path):
            ext = os.path.splitext(path)[1].lower()
            ctype = ATTACHMENT.get(ext, "application/octet-stream")
            try:
                f = open(path, "rb")
            except OSError:
                self.send_error(404, "File not found")
                return None
            size = os.path.getsize(path)
            name = os.path.basename(path)
            pretty = {
                "prompt-studio.pdf": "Промпт-студия.pdf",
                "license.pdf": "Лицензия.pdf",
                "cover-store.pdf": "Обложка.pdf",
                "description.md": "Описание-товара.md",
                "prompt-studio-pack.zip": "Промпт-студия-комплект.zip",
            }.get(name, name)
            from urllib.parse import quote
            utf8 = quote(pretty)
            self.send_response(200)
            self.send_header("Content-Type", ctype)
            self.send_header("Content-Length", str(size))
            ascii_name = name if name.isascii() else "prompt-studio" + os.path.splitext(name)[1]
            self.send_header(
                "Content-Disposition",
                f'attachment; filename="{ascii_name}"; filename*=UTF-8\'\'{utf8}',
            )
            self.send_header("Accept-Ranges", "none")
            self.end_headers()
            return f
        return super().send_head()

    def log_message(self, *args):
        pass


class Server(socketserver.ThreadingTCPServer):
    allow_reuse_address = True
    daemon_threads = True


if __name__ == "__main__":
    with Server(("0.0.0.0", 8080), Handler) as httpd:
        print("serving on 0.0.0.0:8080", flush=True)
        httpd.serve_forever()
