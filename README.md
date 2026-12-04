# Bridge Xiaozhi ↔ MCP Server ICU (RSUD Koja)

Program perantara supaya perangkat Xiaozhi di ruang tunggu ICU bisa
memakai 5 tool dari MCP Server ICU yang sudah jalan di Railway.

## Kenapa perlu bridge?

Console Xiaozhi **tidak punya kolom** untuk menempel alamat MCP server
eksternal. Yang ada di Console (Configure → Extensions → MCP Endpoint)
adalah alamat Xiaozhi sendiri, `wss://api.xiaozhi.me/mcp/?token=...`,
yang harus disalin *keluar* dan diberikan ke bridge ini.

Alurnya:

```
Perangkat Xiaozhi  --wss-->  Bridge ini (Railway)  --https-->  MCP Server ICU (Railway)
                              mcp_pipe.py                icu-xiaozhi-mcp-production.up.railway.app/mcp
```

Bridge ini memakai `mcp_pipe.py` resmi dari Xiaozhi
(repo `78/mcp-calculator`, commit `c537f71d`), jadi tidak ada kode
protokol yang dibuat sendiri.

## File di repo ini

| File | Fungsi |
|---|---|
| `mcp_pipe.py` | Bridge resmi Xiaozhi (tidak diubah) |
| `start_bridge.py` | Menulis `mcp_config.json` dari Railway Variables, lalu menjalankan `mcp_pipe.py`. Token tidak pernah tersimpan di GitHub. |
| `requirements.txt` | Dependensi Python resmi (`websockets`, `mcp`, `mcp-proxy`, dll.) |
| `railway.json` | Perintah build & start di Railway |
| `mcp_config.json.example` | Contoh isi config (hanya contoh, jangan isi token asli di sini) |

## Deploy di Railway (dari HP, sama seperti MCP server)

### 1. Buat repo GitHub baru
- Nama repo: `icu-xiaozhi-bridge`, Public
- Upload semua file dari zip ini (jangan upload zip-nya langsung, tapi file hasil extract-nya)

### 2. Tambah service baru di project Railway yang sama
- Buka project `renewed-gratitude` di Railway
- **New Service → Deploy from GitHub repo** → pilih `icu-xiaozhi-bridge`
- Tunggu sampai build selesai

### 3. Isi 2 Variables (PENTING, jangan sampai tertukar)
Di service bridge ini, tab **Variables**, tambah:
- `MCP_ENDPOINT` = alamat `wss://api.xiaozhi.me/mcp/?token=...` yang disalin dari Console Xiaozhi (Configure → Extensions → MCP Endpoint, klik ikon salin). **Alamat ini berisi token Xiaozhi — jangan kirim ke siapa pun, jangan screenshot-kan isinya.**
- `MCP_TOKEN` = token yang **sama persis** dengan yang diisi di service `icu-xiaozhi-mcp`

Lalu klik **Deploy** (kalau muncul "staged change").

### 4. Cek log
Di service bridge, tab **Deployments → View Logs**. Yang benar:
- `Bridge ICU siap: mcp_config.json dibuat...`
- `[icu-waiting-room] Successfully connected to WebSocket server`
- `[icu-waiting-room] Started server process: ... mcp_proxy ...`

Kalau muncul `Please set the MCP_ENDPOINT environment variable`, berarti Variables di langkah 3 belum terisi / belum di-Deploy.

### 5. Cek di Console Xiaozhi
Kembali ke Console Xiaozhi → Configure → Extensions → MCP Endpoint.
**Endpoint Status** harus berubah dari `Not Connected` menjadi `Connected`,
dan 5 tool harus muncul: `get_kondisi_pasien`, `get_tata_tertib_icu`,
`get_cuci_tangan_6_langkah`, `get_momen_cuci_tangan`, `get_berita_rs`.

### 6. Tes dari perangkat Xiaozhi
- "Jam besuk ICU jam berapa?"
- "Bagaimana kondisi pasien Bed 3?"

Jawabannya harus sama dengan data yang diisi di `data.json` MCP server
(RSUD Koja, jam besuk 17.00–19.00 WIB, Bed 3 Tn. Y Stabil).

## Kalau bridge mati / tool hilang

- Bridge ini reconnect otomatis kalau koneksi putus sebentar.
- Kalau Railway menghentikan service saat lama tidak ada trafik, buka Railway → service bridge → **Redeploy**, lalu cek lagi status di Console Xiaozhi.
- Kalau token Xiaozhi diganti (alamat `wss://...` baru), update `MCP_ENDPOINT` di Railway Variables lalu Redeploy.
- Kalau `MCP_TOKEN` diganti, update di **kedua** service: `icu-xiaozhi-mcp` dan bridge ini.

## Menjalankan di laptop (alternatif)

Kalau tidak mau di Railway, bridge bisa jalan di laptop yang menyala terus:

```bash
pip install -r requirements.txt
export MCP_ENDPOINT='wss://api.xiaozhi.me/mcp/?token=...'
export MCP_TOKEN='token-yang-sama-dengan-mcp-server'
python start_bridge.py
```

Selama laptop mati / tidur, tool Xiaozhi ikut mati.
