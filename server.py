import asyncio
import websockets
import json
import os

PORT = int(os.environ.get("PORT", 10000))

# Odalar ve hafıza: { "room_hash": { "clients": set(), "history": [son 50 mesaj] } }
rooms = {} 
client_data = {} # websocket: {"rooms": set(), "username": str}

async def handler(websocket):
    client_data[websocket] = {"rooms": set(), "username": None}
    try:
        async for message in websocket:
            data = json.loads(message)
            msg_type = data.get("type")
            
            if msg_type == "auth":
                username = data.get("sender")
                req_rooms = data.get("rooms", [])
                client_data[websocket]["username"] = username
                
                for r in req_rooms:
                    client_data[websocket]["rooms"].add(r)
                    if r not in rooms: rooms[r] = {"clients": set(), "history": []}
                    rooms[r]["clients"].add(websocket)
                    
                    # Çevrimdışı mesajları (History) gönder
                    for old_msg in rooms[r]["history"]:
                        await websocket.send(old_msg)
                        
                    # Bağlandı bildirimi
                    join_msg = json.dumps({"type": "system", "action": "join", "room": r, "sender": username})
                    for c in rooms[r]["clients"]:
                        if c != websocket: await c.send(join_msg)

            elif msg_type == "chat":
                r = data.get("room")
                if r and r in rooms:
                    rooms[r]["history"].append(message)
                    if len(rooms[r]["history"]) > 50: # Sunucuyu yormamak için son 50 mesajı tutar
                        rooms[r]["history"].pop(0)
                    for c in rooms[r]["clients"]:
                        if c != websocket: await c.send(message)

            elif msg_type == "ping":
                pass # Uyanık tutma sinyali
    except: pass
    finally:
        username = client_data[websocket]["username"]
        for r in client_data[websocket]["rooms"]:
            if r in rooms and websocket in rooms[r]["clients"]:
                rooms[r]["clients"].remove(websocket)
                if username:
                    # Sarı renkte bağlantı koptu bildirimi
                    leave_msg = json.dumps({"type": "system", "action": "leave", "room": r, "sender": username})
                    for c in rooms[r]["clients"]:
                        try: await c.send(leave_msg)
                        except: pass
        del client_data[websocket]

async def main():
    print(f"[*] Yakishi Smart WebSocket Server {PORT} portunda dinliyor...")
    async with websockets.serve(handler, "0.0.0.0", PORT):
        await asyncio.Future()

if __name__ == "__main__":
    asyncio.run(main())
