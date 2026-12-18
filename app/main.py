from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field
from pathlib import Path
import sqlite3, json, os

BASE = Path(__file__).resolve().parent
DB = Path(os.getenv('DATABASE_PATH', BASE.parent / 'nursepilot.db'))
app = FastAPI(title='NursePilot AI', version='1.0.0', description='Nursing home operations intelligence demo using synthetic data.')

RESIDENTS = [
 (1,'Evelyn Carter','Willow','Room 104','Stable','Regular meals; enjoys morning walks.'),
 (2,'Arthur Bennett','Willow','Room 108','Review','Lower appetite noted over recent shifts.'),
 (3,'Miriam Foster','Willow','Room 112','Stable','Prefers quiet activities after lunch.'),
 (4,'Samuel Brooks','Cedar','Room 203','Review','Mobility support required; recent change in sleep notes.'),
 (5,'Ruth Palmer','Cedar','Room 207','Stable','Enjoys family calls on Wednesday.'),
 (6,'George Ellis','Cedar','Room 211','Stable','Needs reminders for scheduled activities.'),
 (7,'Helen Morris','Maple','Room 305','Priority','Repeated reports of reduced fluid intake.'),
 (8,'Walter Reed','Maple','Room 309','Stable','Usually joins the afternoon group.'),
 (9,'Nora Hayes','Maple','Room 314','Review','Several missed activity sessions this week.'),
 (10,'Peter Collins','Maple','Room 318','Stable','Prefers assistance preparing for bedtime.')]
OBS = [
 (1,'Appetite','Normal','2026-12-18 07:30','Ate most of breakfast'),(2,'Appetite','Reduced','2026-12-18 07:15','Ate approximately half of breakfast'),
 (2,'Appetite','Reduced','2026-12-17 19:10','Ate less than usual at dinner'),(2,'Appetite','Normal','2026-12-16 12:20','Good lunch intake'),
 (4,'Sleep','Disturbed','2026-12-18 06:50','Awake several times overnight'),(4,'Mobility','Needs support','2026-12-17 15:20','Requested additional assistance walking'),
 (7,'Hydration','Low','2026-12-18 08:00','Fluid intake below personal daily target'),(7,'Hydration','Low','2026-12-17 20:00','Reminder and encouragement documented'),
 (7,'Hydration','Low','2026-12-16 20:00','Lower than usual intake recorded'),(9,'Activity','Missed','2026-12-18 10:00','Did not attend group activity'),
 (9,'Activity','Missed','2026-12-17 10:00','Did not attend group activity'),(1,'Mood','Positive','2026-12-18 09:00','Engaged in morning activity')]
TASKS = [
 (1,'Confirm breakfast intake follow-up','Arthur Bennett','Nursing','High','Open','2026-12-18 10:30'),
 (2,'Review hydration observation trend','Helen Morris','Nursing','Urgent','In progress','2026-12-18 09:30'),
 (3,'Check mobility support plan at handover','Samuel Brooks','Care team','Medium','Open','2026-12-18 14:00'),
 (4,'Offer alternative afternoon activity','Nora Hayes','Activities','Low','Open','2026-12-18 15:00'),
 (5,'Complete morning environment checklist','Unit team','Care team','Medium','Done','2026-12-18 08:30')]

def conn():
 c=sqlite3.connect(DB); c.row_factory=sqlite3.Row; return c

def init():
 c=conn(); c.executescript('''CREATE TABLE IF NOT EXISTS residents(id INTEGER PRIMARY KEY,name TEXT,unit TEXT,room TEXT,status TEXT,profile TEXT);
 CREATE TABLE IF NOT EXISTS observations(id INTEGER PRIMARY KEY AUTOINCREMENT,resident_id INTEGER,kind TEXT,value TEXT,recorded_at TEXT,note TEXT);
 CREATE TABLE IF NOT EXISTS tasks(id INTEGER PRIMARY KEY AUTOINCREMENT,title TEXT,resident TEXT,team TEXT,priority TEXT,status TEXT,due TEXT);
 CREATE TABLE IF NOT EXISTS audit(id INTEGER PRIMARY KEY AUTOINCREMENT,actor TEXT,action TEXT,detail TEXT,created_at TEXT DEFAULT CURRENT_TIMESTAMP);''')
 if c.execute('SELECT COUNT(*) FROM residents').fetchone()[0]==0:
  c.executemany('INSERT INTO residents VALUES(?,?,?,?,?,?)',RESIDENTS); c.executemany('INSERT INTO observations(resident_id,kind,value,recorded_at,note) VALUES(?,?,?,?,?)',OBS); c.executemany('INSERT INTO tasks VALUES(?,?,?,?,?,?,?)',TASKS)
 c.commit(); c.close()
init()
app.mount('/static', StaticFiles(directory=BASE/'static'), name='static')
@app.get('/')
def home(): return FileResponse(BASE/'static'/'index.html')
@app.get('/api/health')
def health(): return {'status':'ok','database':'sqlite','demo_data':'synthetic'}
@app.get('/api/residents')
def residents():
 c=conn(); rows=[dict(r) for r in c.execute('SELECT * FROM residents ORDER BY CASE status WHEN "Priority" THEN 0 WHEN "Review" THEN 1 ELSE 2 END,name')]; c.close(); return rows
@app.get('/api/observations')
def observations():
 c=conn(); rows=[dict(r) for r in c.execute('SELECT o.*,r.name FROM observations o JOIN residents r ON r.id=o.resident_id ORDER BY recorded_at DESC')]; c.close(); return rows
@app.get('/api/tasks')
def tasks():
 c=conn(); rows=[dict(r) for r in c.execute('SELECT * FROM tasks ORDER BY CASE priority WHEN "Urgent" THEN 0 WHEN "High" THEN 1 WHEN "Medium" THEN 2 ELSE 3 END,due')]; c.close(); return rows
@app.get('/api/insights')
def insights():
 c=conn(); rows=[dict(r) for r in c.execute('SELECT o.resident_id,r.name,o.kind,o.value,o.recorded_at,o.note FROM observations o JOIN residents r ON r.id=o.resident_id ORDER BY o.recorded_at DESC')]; c.close()
 grouped={}
 for x in rows: grouped.setdefault((x['resident_id'],x['kind']),[]).append(x)
 out=[]
 for (rid,kind),items in grouped.items():
  vals=[i['value'].lower() for i in items]
  if len(items)>=2 and len(set(vals))==1 and vals[0] in ('low','reduced','missed','disturbed','needs support'):
   level='Priority' if vals[0]=='low' and kind=='Hydration' else 'Review'
   out.append({'resident_id':rid,'resident':items[0]['name'],'category':kind,'signal':items[0]['value'],'count':len(items),'level':level,'summary':f'{len(items)} similar {kind.lower()} observations recorded. Review the trend and confirm whether follow-up is needed.','evidence':[i['recorded_at']+' — '+i['note'] for i in items[:3]]})
 return sorted(out,key=lambda x:(x['level']!='Priority',x['resident']))
class TaskIn(BaseModel):
 title:str=Field(min_length=3,max_length=140); resident:str; team:str='Nursing'; priority:str='Medium'; due:str='Today'
class StatusIn(BaseModel): status:str
class HandoverIn(BaseModel): shift:str='Morning'; notes:str=Field(min_length=3,max_length=3000)
@app.post('/api/tasks')
def create_task(data:TaskIn):
 c=conn(); cur=c.execute('INSERT INTO tasks(title,resident,team,priority,status,due) VALUES(?,?,?,?,?,?)',(data.title,data.resident,data.team,data.priority,'Open',data.due)); c.execute('INSERT INTO audit(actor,action,detail) VALUES(?,?,?)',('Demo Nurse','Task created',data.title)); c.commit(); row=dict(c.execute('SELECT * FROM tasks WHERE id=?',(cur.lastrowid,)).fetchone()); c.close(); return row
@app.patch('/api/tasks/{task_id}')
def update_task(task_id:int,data:StatusIn):
 if data.status not in ('Open','In progress','Done'): raise HTTPException(400,'Invalid status')
 c=conn(); row=c.execute('SELECT title FROM tasks WHERE id=?',(task_id,)).fetchone()
 if not row: c.close(); raise HTTPException(404,'Task not found')
 c.execute('UPDATE tasks SET status=? WHERE id=?',(data.status,task_id)); c.execute('INSERT INTO audit(actor,action,detail) VALUES(?,?,?)',('Demo Nurse','Task status changed',row['title']+' → '+data.status)); c.commit(); c.close(); return {'ok':True}
@app.post('/api/handover')
def handover(data:HandoverIn):
 # Deterministic demo summarizer; never presents itself as a clinical decision.
 c=conn(); open_tasks=[dict(r) for r in c.execute("SELECT title,resident,priority,status,due FROM tasks WHERE status!='Done' ORDER BY CASE priority WHEN 'Urgent' THEN 0 WHEN 'High' THEN 1 ELSE 2 END")]; c.close()
 lines=[f"{data.shift} shift handover summary",'', 'Staff notes:',data.notes.strip(),'','Outstanding operational follow-ups:']
 lines += [f"• {t['priority']} — {t['title']} ({t['resident']}); {t['status']}, due {t['due']}" for t in open_tasks[:8]] or ['No open tasks in the demo queue.']
 lines += ['', 'Review reminder: verify all information against the resident record and follow facility policy. This generated summary is an administrative aid, not clinical advice.']
 c=conn(); c.execute('INSERT INTO audit(actor,action,detail) VALUES(?,?,?)',('Demo Nurse','Handover generated',data.shift+' shift')); c.commit(); c.close()
 return {'summary':'\n'.join(lines),'open_task_count':len(open_tasks),'mode':'deterministic_demo'}
@app.get('/api/audit')
def audit():
 c=conn(); rows=[dict(r) for r in c.execute('SELECT * FROM audit ORDER BY id DESC LIMIT 30')]; c.close(); return rows
