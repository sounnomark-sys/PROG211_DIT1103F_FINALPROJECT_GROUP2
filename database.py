import os
from pathlib import Path
from contextlib import closing
import psycopg2
from psycopg2 import sql
from psycopg2.extras import RealDictCursor

class Database:
    def __init__(self, config=None, create=False):
        self.dsn = os.environ.get('CODECAMPUS_DSN', '') if config is None else ''
        self.config = config or {'dbname':'codecampus','user':'postgres','host':'127.0.0.1','port':5432}
        if create:
            try:
                with closing(self.connect()):
                    pass
            except psycopg2.OperationalError as exc:
                if 'does not exist' not in str(exc):
                    raise
                params = dict(self.config, dbname='postgres')
                with closing(psycopg2.connect(**params, connect_timeout=5)) as conn:
                    conn.autocommit = True
                    with conn.cursor() as cur:
                        cur.execute(sql.SQL('CREATE DATABASE {}').format(sql.Identifier(self.config['dbname'])))
        self.query("CREATE SCHEMA IF NOT EXISTS codecampus_app")
        self.query(Path(__file__).with_name('schema.sql').read_text(encoding='utf-8'))

    def connect(self):
        if self.dsn:
            return psycopg2.connect(self.dsn, connect_timeout=5, options="-c search_path=codecampus_app")
        return psycopg2.connect(**self.config, connect_timeout=5, options="-c search_path=codecampus_app")

    def query(self, statement, args=()):
        with closing(self.connect()) as conn:
            with conn:
                with conn.cursor(cursor_factory=RealDictCursor) as cur:
                    cur.execute(statement, args)
                    return cur.fetchall() if cur.description else []
