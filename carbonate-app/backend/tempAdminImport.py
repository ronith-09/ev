from pathlib import Path
lines = Path('app/api/routes/admin.py').read_text(encoding='utf-8').splitlines()
start = 0
for i,line in enumerate(lines,1):
    if 'from app.schemas.admin import (' in line:
        start = i
        break
for j in range(start-1, start+20):
    print(f"{j+1:04d}: {lines[j]}")
