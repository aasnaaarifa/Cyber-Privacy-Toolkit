import math, secrets, string, sqlite3, os, base64, hashlib
from pathlib import Path
from cryptography.fernet import Fernet

GROUPS = (string.ascii_uppercase, string.ascii_lowercase, string.digits, string.punctuation)

def strength(password):
    score = int(len(password)>=8) + sum(any(c in group for c in password) for group in GROUPS)
    return 'Strong' if score==5 and len(password)>=12 else 'Medium' if score>=3 else 'Weak'

def generate(length, groups):
    if not groups or not len(groups)<=length<=128:
        raise ValueError('Choose character groups and a suitable length (up to 128).')
    chars=[secrets.choice(g) for g in groups]
    chars += [secrets.choice(''.join(groups)) for _ in range(length-len(chars))]
    secrets.SystemRandom().shuffle(chars)
    return ''.join(chars)

def estimate(password):
    pool=sum(len(g) for g in GROUPS if any(c in g for c in password))
    if not pool: return 'Not applicable'
    log_seconds=len(password)*math.log10(pool)-9-math.log10(2)
    return 'Under a second' if log_seconds<0 else f'10^{log_seconds:.1f} seconds (random-password model)'

class Vault:
    def __init__(self,path,master):
        if len(master)<12: raise ValueError('Master password must have at least 12 characters.')
        self.db=sqlite3.connect(path)
        self.db.execute('CREATE TABLE IF NOT EXISTS meta (salt BLOB, verifier BLOB)')
        self.db.execute('CREATE TABLE IF NOT EXISTS credentials (id INTEGER PRIMARY KEY, website TEXT, username TEXT, password BLOB, strength TEXT, date TEXT DEFAULT CURRENT_DATE)')
        row=self.db.execute('SELECT salt, verifier FROM meta').fetchone()
        salt=row[0] if row else os.urandom(16)
        self.cipher=Fernet(base64.urlsafe_b64encode(hashlib.pbkdf2_hmac('sha256',master.encode(),salt,600000)))
        if row:
            try: self.cipher.decrypt(row[1])
            except Exception:
                self.db.close(); raise ValueError('Incorrect master password.')
        else:
            self.db.execute('INSERT INTO meta VALUES (?,?)',(salt,self.cipher.encrypt(b'vault-check'))); self.db.commit()
    def add(self,website,username,password):
        if not all((website.strip(),username.strip(),password)): raise ValueError('Fill all fields.')
        self.db.execute('INSERT INTO credentials(website,username,password,strength) VALUES (?,?,?,?)',(website,username,self.cipher.encrypt(password.encode()),strength(password))); self.db.commit()
    def rows(self): return self.db.execute('SELECT id,website,username,strength,date FROM credentials ORDER BY id DESC').fetchall()
    def reveal(self,id): return self.cipher.decrypt(self.db.execute('SELECT password FROM credentials WHERE id=?',(id,)).fetchone()[0]).decode()
    def delete(self,id=None):
        if id is None: self.db.execute('DELETE FROM credentials')
        else: self.db.execute('DELETE FROM credentials WHERE id=?',(id,))
        self.db.commit()
