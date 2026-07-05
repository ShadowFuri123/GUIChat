import asyncio


async def connect(host: str, port: int, username: str):
    """Подключается к серверу и отправляет имя."""
    reader, writer = await asyncio.open_connection(host, port)
    writer.write(f"{username}\n".encode())
    await writer.drain()
    return reader, writer


async def receive_messages(reader: asyncio.StreamReader, on_message):
    """Слушает сервер и передаёт сообщения в callback."""
    buffer = ""
    try:
        while True:
            data = await reader.read(4096)
            if not data:
                break
            buffer += data.decode('utf-8')
            while '\n' in buffer:
                line, buffer = buffer.split('\n', 1)
                if line.endswith('\r'):
                    line = line[:-1]
                if line:
                    on_message(line)
    except asyncio.CancelledError:
        pass


async def send_messages(writer: asyncio.StreamWriter, text: str):
    """Отправляет сообщение на сервер."""
    if not writer or not text:
        return
    writer.write(f"{text}\n".encode('utf-8'))
    await writer.drain()


def disconnect(writer: asyncio.StreamWriter):
    """Закрывает соединение."""
    if writer:
        writer.close()
