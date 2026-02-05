"""
修复版 noVNC HTTP 服务器
正确设置 ES 模块的 MIME 类型
"""

import http.server
import socketserver
import os
from pathlib import Path

class NoVNCHTTPRequestHandler(http.server.SimpleHTTPRequestHandler):
    """自定义 HTTP 处理器，正确设置 MIME 类型"""

    def end_headers(self):
        # 设置 CORS 头
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Access-Control-Allow-Methods', 'GET, OPTIONS')
        self.send_header('Access-Control-Allow-Headers', 'Content-Type')
        super().end_headers()

    def guess_type(self, path):
        """重写 guess_type 以正确处理 ES 模块"""
        mimetype, encoding = http.server.SimpleHTTPRequestHandler.guess_type(self, path)

        # 强制 .js 文件使用正确的 MIME 类型
        if path.endswith('.js'):
            # 检查是否是 ES 模块（简单检查：如果文件中有 export/import）
            full_path = self.translate_path(path)
            if os.path.exists(full_path):
                try:
                    with open(full_path, 'r', encoding='utf-8') as f:
                        content = f.read()
                        # 如果包含 export 或 import，很可能是 ES 模块
                        if 'export ' in content or 'import ' in content:
                            return 'application/javascript', encoding
                except:
                    pass
            return 'application/javascript', encoding

        return mimetype, encoding

    def log_message(self, format, *args):
        """自定义日志格式"""
        print(f"[{self.log_date_time_string()}] {format % args}")

def start_server(port=6082, directory=None):
    """启动 HTTP 服务器"""

    if directory:
        os.chdir(directory)
        print(f"[*] 工作目录: {os.getcwd()}")

    print(f"[*] 启动 noVNC HTTP 服务器...")
    print(f"[*] 端口: {port}")
    print(f"[*] 访问: http://localhost:{port}/vnc.html")
    print()
    print("[*] 按 Ctrl+C 停止服务器")
    print("="*60)

    with socketserver.TCPServer(("", port), NoVNCHTTPRequestHandler) as httpd:
        # 允许端口重用
        httpd.allow_reuse_address = True

        try:
            httpd.serve_forever()
        except KeyboardInterrupt:
            print("\n[*] 服务器已停止")

if __name__ == '__main__':
    import argparse

    parser = argparse.ArgumentParser(description='noVNC HTTP 服务器 (修复版)')
    parser.add_argument('--port', type=int, default=6082, help='端口号 (默认: 6082)')
    parser.add_argument('--dir', type=str, default=r'C:\Users\fxyyserver\tools\novnc', help='noVNC 目录')

    args = parser.parse_args()

    start_server(port=args.port, directory=args.dir)
