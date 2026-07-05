import asyncio

connected_clients = dict()


async def broadcast_users():
    users = ','.join(connected_clients.keys())
    message = f"/users_packet:{users}\n".encode('utf-8')
    for client_writer in list(connected_clients.values()):
        try:
            client_writer.write(message)
            await client_writer.drain()
        except (ConnectionResetError, BrokenPipeError):
            pass


async def broadcast(message: bytes, sender_writer: asyncio.StreamWriter = None):
    for client_name, client_writer in list(connected_clients.items()):
        if sender_writer is client_writer:
            continue
        try:
            client_writer.write(message)
            await client_writer.drain()
        except (ConnectionResetError, BrokenPipeError):
            connected_clients.pop(client_name, None)


async def send_to(recipient: str, message: bytes):
    if recipient not in connected_clients:
        return
    client = connected_clients[recipient]
    try:
        client.write(message)
        await client.drain()
    except (ConnectionResetError, BrokenPipeError):
        connected_clients.pop(recipient, None)


async def handle_client(reader: asyncio.StreamReader, writer: asyncio.StreamWriter):
    addr = writer.get_extra_info('peername')
    writer.write(f"Enter your name: {addr}\n".encode())
    await writer.drain()

    name_bytes = await reader.readline()
    if not name_bytes:
        writer.close()
        return

    name = name_bytes.decode().strip()
    print(f"[+] Подключился клиент: {name}:{addr[1]}")
    connected_clients[name] = writer

    await broadcast(f"[Система] Пользователь {name} присоединился к чату.\n".encode('utf-8'))
    await broadcast_users()

    try:
        while True:
            data = await reader.read(1024)
            if not data:
                break

            message = data.decode('utf-8').strip()
            if not message:
                continue

            print(f"Получено от {name}: {message}", flush=True)

            # Маршрутизация сообщений
            if message.startswith('/') and len(message) > 1:
                # Приватное сообщение: /Имя текст
                parts = message[1:].split(maxsplit=1)
                recipient = parts[0]
                text = parts[1] if len(parts) > 1 else ""

                forward_msg = f"[PRIVATE] [{name}]: {text}\n".encode('utf-8')
                await send_to(recipient, forward_msg)
            else:
                # Общее сообщение - рассылаем всем кроме отправителя
                forward_msg = f"[GENERAL] [{name}]: {message}\n".encode('utf-8')
                await broadcast(forward_msg, sender_writer=writer)

    except (ConnectionResetError, BrokenPipeError):
        pass
    finally:
        connected_clients.pop(name, None)
        try:
            writer.close()
            await writer.wait_closed()
        except Exception:
            pass
        print(f"[-] Клиент отключился: {addr[0]}:{addr[1]}")
        try:
            await broadcast(f"[Система] Пользователь {name} покинул чат.\n".encode('utf-8'))
        except RuntimeError:
            pass


async def main():
    HOST = '192.168.1.29'
    PORT = 8888
    server = await asyncio.start_server(handle_client, HOST, PORT)
    print(f"Чат-сервер запущен и ожидает подключений на {HOST}:{PORT}")
    async with server:
        await server.serve_forever()


if __name__ == '__main__':
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\nСервер остановлен.")