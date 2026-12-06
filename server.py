import os, json, sqlite3, secrets, time
from datetime import datetime
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from pathlib import Path
from http.cookies import SimpleCookie
from urllib.parse import urlparse
ROOT=Path(__file__).parent
DB=ROOT/'talent.sqlite3'
START=os.getenv('EVENT_START','')
DURATION=int(os.getenv('VOTE_MINUTES','120'))*60
CHANNEL=os.getenv('TWITCH_CHANNEL','KiruaNoKage')
def start(): return datetime.fromisoformat(START).timestamp() if START else None
def db():
 c=sqlite3.connect(DB,timeout=10); c.row_factory=sqlite3.Row; return c
with db() as c:
 c.executescript('CREATE TABLE IF NOT EXISTS people(id INTEGER PRIMARY KEY, name TEXT NOT NULL, discord TEXT UNIQUE COLLATE NOCASE, role TEXT NOT NULL, talent TEXT, token TEXT UNIQUE); CREATE TABLE IF NOT EXISTS votes(jury INTEGER PRIMARY KEY, candidate INTEGER NOT NULL);')
def phase():
 s=start(); now=time.time()
 return 'unset' if s is None else 'waiting' if now<s else 'open' if now<s+DURATION else 'closed'
class Handler(SimpleHTTPRequestHandler):
 def __init__(self,*a,**kw): super().__init__(*a,directory=str(ROOT/'public'),**kw)
 def send_json(self,data,status=200,token=None):
  b=json.dumps(data,ensure_ascii=False).encode(); self.send_response(status); self.send_header('Content-Type','application/json; charset=utf-8'); self.send_header('Cache-Control','no-store'); self.send_header('Content-Length',str(len(b)))
  if token: self.send_header('Set-Cookie',f'talent={token}; Path=/; HttpOnly; SameSite=Strict; Max-Age=2592000'+('; Secure' if os.getenv('COOKIE_SECURE')=='1' else ''))
  self.end_headers(); self.wfile.write(b)
 def me(self,c):
  cookie=SimpleCookie(); cookie.load(self.headers.get('Cookie','')); t=cookie.get('talent'); return c.execute('SELECT * FROM people WHERE token=?',(t.value,)).fetchone() if t else None
 def do_GET(self):
  if urlparse(self.path).path!='/api/state': return super().do_GET()
  with db() as c:
   people=[dict(r) for r in c.execute('SELECT id,name,role,talent FROM people ORDER BY id')]; me=self.me(c); p=phase(); vote=c.execute('SELECT candidate FROM votes WHERE jury=?',(me['id'],)).fetchone() if me else None
   counts={str(r[0]):r[1] for r in c.execute('SELECT candidate,COUNT(*) FROM votes GROUP BY candidate')} if p=='closed' else {}
   self.send_json(dict(people=people,me=dict(id=me['id'],role=me['role'],name=me['name']) if me else None,voted=vote[0] if vote else None,phase=p,start=start(),end=start()+DURATION if start() else None,counts=counts,channel=CHANNEL))
 def do_POST(self):
  try:
   n=int(self.headers.get('Content-Length','0')); assert 0<n<=8192
   data=json.loads(self.rfile.read(n)); assert isinstance(data,dict)
   with db() as c:
    c.execute('BEGIN IMMEDIATE'); me=self.me(c)
    if self.path=='/api/register':
     if me: return self.send_json({'error':'Tu es déjà inscrit.'},409)
     if phase() in ('open','closed'): return self.send_json({'error':'Les inscriptions sont terminées.'},409)
     role=data.get('role'); name=str(data.get('name','')).strip(); discord=str(data.get('discord','')).strip(); talent=str(data.get('talent','')).strip()
     if role not in ('jury','participant') or not 2<=len(name)<=60 or not 2<=len(discord)<=60 or (role=='participant' and not 2<=len(talent)<=150): return self.send_json({'error':'Vérifie les champs.'},400)
     if c.execute('SELECT COUNT(*) FROM people WHERE role=?',(role,)).fetchone()[0]>=(3 if role=='jury' else 8): return self.send_json({'error':'Toutes les places sont prises.'},409)
     if c.execute('SELECT 1 FROM people WHERE discord=?',(discord,)).fetchone(): return self.send_json({'error':'Ce pseudo Discord est déjà inscrit.'},409)
     token=secrets.token_urlsafe(32); c.execute('INSERT INTO people(name,discord,role,talent,token) VALUES(?,?,?,?,?)',(name,discord,role,talent if role=='participant' else '',token)); c.commit(); return self.send_json({'ok':True},token=token)
    if self.path=='/api/vote':
     if not me or me['role']!='jury': return self.send_json({'error':'Vote réservé au jury.'},403)
     if phase()!='open': return self.send_json({'error':'Le vote est fermé.'},409)
     candidate=data.get('candidate');
     if not isinstance(candidate,int) or not c.execute("SELECT 1 FROM people WHERE id=? AND role='participant'",(candidate,)).fetchone(): return self.send_json({'error':'Candidat invalide.'},400)
     if c.execute('SELECT 1 FROM votes WHERE jury=?',(me['id'],)).fetchone(): return self.send_json({'error':'Tu as déjà voté.'},409)
     c.execute('INSERT INTO votes VALUES(?,?)',(me['id'],candidate)); c.commit(); return self.send_json({'ok':True})
    return self.send_json({'error':'Introuvable.'},404)
  except (ValueError,TypeError,AssertionError): self.send_json({'error':'Requête invalide.'},400)
if __name__=='__main__':
 print('Garo Talent : http://localhost:'+os.getenv('PORT','8000')); ThreadingHTTPServer(('0.0.0.0',int(os.getenv('PORT','8000'))),Handler).serve_forever()
