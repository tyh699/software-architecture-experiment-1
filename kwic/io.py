import socket
from contextlib import contextmanager

@contextmanager
def open_source(mode, path=None, host='127.0.0.1', port=12345):
    if mode == 'file':
        with open(path, encoding='utf-8-sig') as stream:
            yield stream
    else:
        with socket.socket() as server:
            server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
            server.bind((host, port))
            server.listen(1)
            print(f'LISTENING {server.getsockname()[1]}', flush=True)
            connection, _ = server.accept()
            with connection, connection.makefile('r', encoding='utf-8-sig') as stream:
                yield stream

def tokenize(stream):
    for line in stream:
        words = line.split()
        if words:
            yield tuple(words)

def write_lines(path, lines):
    with open(path, 'w', encoding='utf-8', newline='\n') as output:
        for line in lines:
            output.write(line + '\n')
