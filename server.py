import asyncio
import websockets
import os

PORT = int(os.environ.get("PORT", 10000))
clients = set()

async def handler(websocket):
    clients.add(websocket)
    try:
        async for message in websocket:
            # Gelen mesajı gönderen hariç herkese fırlat
            for conn in clients:
                if conn != websocket:
                    try:
                        await conn.send(message)
                    except:
                        pass
    except:
        pass
    finally:
        clients.remove(websocket)

async def main():
    print(f"[*] Yakishi WebSocket Server {PORT} portunda dinliyor...")
    async with websockets.serve(handler, "0.0.0.0", PORT):
        await asyncio.Future()  # Sonsuza kadar çalıştır

if __name__ == "__main__":
    asyncio.run(main())
