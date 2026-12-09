import socket
import pytest
@pytest.fixture(autouse=True)
def isolated_network(monkeypatch):
    original=socket.socket.connect
    def guarded(sock,address):
        if isinstance(address,tuple) and address[0] not in ('127.0.0.1','localhost','::1'):
            raise RuntimeError('Recette : réseau externe interdit')
        return original(sock,address)
    monkeypatch.setattr(socket.socket,'connect',guarded)
