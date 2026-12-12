import json
import logging
import os
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

import psycopg
from psycopg.rows import dict_row

logging.basicConfig(level=logging.INFO, format='%(asctime)s %(levelname)s %(message)s')


logger = logging.getLogger(__name__)


def connect():
    return psycopg.connect(host='db', dbname='university', user='university_user',
                           password=os.environ['DB_PASSWORD'], connect_timeout=3, row_factory=dict_row)


def validate(data):
    if not isinstance(data, dict):
        raise TypeError('Expected JSON object')
    name = data.get('name', '')
    subject = data.get('subject', '')
    grade = data.get('grade')
    if not isinstance(name, str) or not isinstance(subject, str):
        raise TypeError('Invalid name or subject')
    if not name.strip() or not subject.strip() or len(name) > 150 or len(subject) > 100:
        raise ValueError('Name and subject are required')
    if type(grade) is not int or not 0 <= grade <= 100:
        raise ValueError('Grade must be an integer from 0 to 100')
    return name.strip(), subject.strip(), grade


class Handler(BaseHTTPRequestHandler):
    def reply(self, status, data, content_type='application/json; charset=utf-8'):
        body = json.dumps(data, ensure_ascii=False).encode() if not isinstance(data, bytes) else data
        self.send_response(status)
        self.send_header('Content-Type', content_type)
        self.send_header('Content-Length', str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        try:
            if self.path == '/':
                self.reply(200, Path(__file__).with_name('index.html').read_bytes(), 'text/html; charset=utf-8')
            elif self.path == '/health':
                with connect() as conn:
                    conn.execute('SELECT 1')
                self.reply(200, {'status': 'ok', 'database': 'connected'})
            elif self.path == '/api/grades':
                with connect() as conn:
                    rows = conn.execute('SELECT id, name, subject, grade FROM grades ORDER BY id').fetchall()
                self.reply(200, rows)
            else:
                self.reply(404, {'error': 'Not found'})
        except psycopg.Error:
            logger.exception('Database unavailable')
            self.reply(503, {'error': 'Database unavailable'})

    def do_POST(self):
        if self.path != '/api/grades':
            self.reply(404, {'error': 'Not found'})
            return
        try:
            length = int(self.headers.get('Content-Length', '0'))
            if not 0 < length <= 8192:
                raise ValueError('Invalid request size')
            values = validate(json.loads(self.rfile.read(length)))
        except (ValueError, TypeError, UnicodeError) as exc:
            self.reply(400, {'error': str(exc)})
            return
        try:
            with connect() as conn:
                row = conn.execute('INSERT INTO grades (name, subject, grade) VALUES (%s, %s, %s) RETURNING id', values).fetchone()
            self.reply(201, row)
        except psycopg.Error:
            logger.exception('Database write failed')
            self.reply(503, {'error': 'Database unavailable'})


if __name__ == '__main__':
    ThreadingHTTPServer(('0.0.0.0', 8000), Handler).serve_forever()
