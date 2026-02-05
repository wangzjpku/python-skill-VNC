"""
修复版 noVNC HTTP 服务器
正确设置 ES 模块的 MIME 类型
"""

import http.server
import socketserver
import os
import sys

# 设置工作目录
NOVNC_DIR = r"C:\Users\fxyyserver\tools\novnc"
os.chdir(NOVNC_DIR)

class FixedHTTPRequestHandler(http.server.SimpleHTTPRequestHandler):
    """自定义 HTTP 处理器，修复 MIME 类型"""

    def end_headers(self):
        # 添加 CORS 头
        self.send_header('Access-Control-Allow-Origin', '*')
        super().end_headers()

    def guess_type(self, path):
        """重写 guess_type 以正确处理 JS 文件"""
        mimetype, encoding = http.server.SimpleHTTPRequestHandler.guess_type(self, path)

        # 强制所有 .js 文件使用 application/javascript
        if path.endswith('.js'):
            return 'application/javascript', encoding

        return mimetype, encoding

    def log_message(self, format, *args):
        """简化日志"""
        print(f"[{self.address_string()}] {format % args}")

def main():
    PORT = 6084

    print("="*60)
    print("noVNC HTTP 服务器 (修复版)")
    print("="*60)
    print(f"[*] 工作目录: {os.getcwd()}")
    print(f"[*] 端口: {PORT}")
    print(f"[*] 访问: http://localhost:{PORT}/vnc.html")
    print()
    print("[*] 已修复 .js 文件的 MIME 类型")
    print("[*] 按 Ctrl+C 停止服务器")
    print("="*60)
    print()

    # 确保端口可重用
    socketserver.TCPServer.allow_reuse_address = True

    with socketserver.TCPServer(("", PORT), FixedHTTPRequestHandler) as httpd:
        try:
            httpd.serve_forever()
        except KeyboardInterrupt:
            print("\n[*] 服务器已停止")

if __name__ == '__main__':
    main()
