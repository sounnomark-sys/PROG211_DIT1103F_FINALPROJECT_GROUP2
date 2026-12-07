from abc import ABC, abstractmethod
from dataclasses import dataclass
import hashlib, secrets, hmac
class User(ABC):
    def __init__(self, id, name, email, university):
        self.id, self.name, self.university = id, name, university
        self.email = email
    @property
    def email(self): return self.__email
    @email.setter
    def email(self, value):
        if '@' not in value: raise ValueError('Invalid email')
        self.__email = value.strip().lower()
    @abstractmethod
    def workspace(self): pass
    @classmethod
    def from_row(cls, row): return cls(row['id'],row['name'],row['email'],row['university'])
    @staticmethod
    def hash_password(password, salt=None):
        salt = salt or secrets.token_hex(16)
        return salt + ':' + hashlib.pbkdf2_hmac('sha256',password.encode(),bytes.fromhex(salt),600000).hex()
    @staticmethod
    def verify(password, stored): return hmac.compare_digest(User.hash_password(password,stored.split(':')[0]),stored)
class Student(User):
    def workspace(self): return 'My learning'
class Lecturer(User):
    def workspace(self): return 'Review queue'
class Record(ABC):
    @abstractmethod
    def display(self): pass
@dataclass
class Assignment(Record):
    id: int
    title: str
    instructions: str
    points: int
    def display(self): return f'{self.title} ({self.points} points)'
@dataclass
class Submission(Record):
    id: int
    code: str
    grade: int | None = None
    def display(self): return 'Waiting for review' if self.grade is None else str(self.grade)
class Catalog:
    def __init__(self): self.records = {}
    def add(self, record): self.records[record.id] = record
    def update(self, record): self.add(record)
    def delete(self, id): self.records.pop(id, None)
    def display(self): return [r.display() for r in self.records.values()]
