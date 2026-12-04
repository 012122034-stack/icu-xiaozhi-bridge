"""Wrapper untuk menjalankan bridge Xiaozhi -> MCP Server ICU.

Kenapa ada file ini?
- mcp_pipe.py (resmi dari Xiaozhi, 78/mcp-calculator) membaca daftar server
  dari mcp_config.json, dan file itu TIDAK bisa membaca token dari
  environment variable. Kalau token ditulis langsung di mcp_config.json,
  token itu akan ikut ter-upload ke GitHub. Itu tidak aman.
- Jadi file ini yang menulis mcp_config.json saat server mulai jalan,
  dengan token yang diambil dari Railway Variables (MCP_TOKEN).
  Token tidak pernah tersimpan di repo GitHub.

Environment variable yang harus diisi di Railway (tab Variables):
- MCP_ENDPOINT : alamat wss Xiaozhi, disalin dari Console Xiaozhi
  (Configure -> Extensions -> MCP Endpoint), contoh:
  wss://api.xiaozhi.me/mcp/?token=...
  JANGAN kirim alamat ini ke siapa pun, karena berisi token Xiaozhi.
- MCP_TOKEN : token yang SAMA dengan yang diisi di service
  icu-xiaozhi-mcp (MCP server ICU). Bridge memakai token ini untuk
  memanggil https://icu-xiaozhi-mcp-production.up.railway.app/mcp

Setelah itu file ini menjalankan: python mcp_pipe.py
(mcp_pipe.py akan otomatis reconnect kalau koneksi ke Xiaozhi putus.)
"""

import json
import os
import sys

MCP_SERVER_URL = "https://icu-xiaozhi-mcp-production.up.railway.app/mcp"


def main():
    endpoint = os.environ.get("MCP_ENDPOINT", "").strip()
    token = os.environ.get("MCP_TOKEN", "").strip()

    if not endpoint.startswith("wss://"):
        print("ERROR: MCP_ENDPOINT belum diisi atau salah. "
              "Isi di Railway Variables dengan alamat wss:// dari Console Xiaozhi.",
              file=sys.stderr)
        sys.exit(1)
    if not token:
        print("ERROR: MCP_TOKEN belum diisi. Isi di Railway Variables "
              "dengan token yang sama seperti di service icu-xiaozhi-mcp.",
              file=sys.stderr)
        sys.exit(1)

    config = {
        "mcpServers": {
            "icu-waiting-room": {
                "type": "http",
                "url": MCP_SERVER_URL,
                "headers": {
                    "Authorization": "Bearer " + token
                }
            }
        }
    }

    config_path = os.path.join(os.getcwd(), "mcp_config.json")
    with open(config_path, "w", encoding="utf-8") as f:
        json.dump(config, f, indent=2)

    print("Bridge ICU siap: mcp_config.json dibuat, "
          "menghubungkan Xiaozhi ke " + MCP_SERVER_URL, flush=True)

    # Ganti proses ini dengan mcp_pipe.py (jadi log dan sinyal tetap jalan)
    os.execv(sys.executable, [sys.executable, "mcp_pipe.py"])


if __name__ == "__main__":
    main()
