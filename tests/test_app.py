import json
import threading
import urllib.error
import urllib.request
from http.server import ThreadingHTTPServer

import pytest

from app.main import Handler, validate


def test_valid_grade():
    assert validate({'name': ' Anna ', 'subject': 'DevOps', 'grade': 92}) == ('Anna', 'DevOps', 92)


@pytest.mark.parametrize('grade', [-1, 101, '90', True, 2.5])
def test_invalid_grade(grade):
    with pytest.raises(ValueError):
        validate({'name': 'Anna', 'subject': 'DevOps', 'grade': grade})


def test_missing_name():
    with pytest.raises(ValueError):
        validate({'name': '', 'subject': 'DevOps', 'grade': 90})


def test_http():
    server = ThreadingHTTPServer(('127.0.0.1', 0), Handler)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    url = f'http://127.0.0.1:{server.server_port}'
    try:
        with urllib.request.urlopen(url + '/', timeout=3) as response:
            assert response.status == 200
        with pytest.raises(urllib.error.HTTPError) as error:
            urllib.request.urlopen(url + '/missing', timeout=3)
        assert error.value.code == 404
        request = urllib.request.Request(url + '/api/grades', data=json.dumps({'grade': -1}).encode(), method='POST')
        with pytest.raises(urllib.error.HTTPError) as error:
            urllib.request.urlopen(request, timeout=3)
        assert error.value.code == 400
    finally:
        server.shutdown()
        server.server_close()
        thread.join()
