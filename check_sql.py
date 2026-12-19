import sqlite3
from pathlib import Path
db=sqlite3.connect(':memory:')
db.executescript("""
CREATE TABLE entrants(test_id TEXT,arm TEXT,user_id INT,entry_ts INT, UNIQUE(test_id,user_id));
CREATE TABLE responses(test_id TEXT,user_id INT,event_ts INT);
INSERT INTO entrants VALUES ('demo','C',1,0),('demo','C',2,1),('demo','C',3,3),('demo','C',4,14),
('demo','T',5,0),('demo','T',6,8),('demo','T',7,9),('other','C',1,0);
INSERT INTO responses VALUES ('demo',1,3),('demo',1,3),('demo',2,2),('demo',2,10),
('demo',3,3),('demo',4,14),('demo',6,7),('demo',6,14),('other',1,1),('demo',7,10);
""")
result=db.execute(Path('panel.sql').read_text(),dict(experiment='demo',cut=3,horizon=14)).fetchall()
assert [r[4:] for r in result]==[(2,1,3,3,1,1),(1,0,3,1,0,1)]
assert all(r[7]-r[5]==r[8]+r[9] for r in result)
print('SQL cross-tabulation and edge tests passed')
