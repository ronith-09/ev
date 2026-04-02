from pathlib import Path
lines = Path('app/api/routes/admin.py').read_text(encoding='utf-8').splitlines()
start = 360
end = 420
for i in range(start-1, end):
    print(f"{i+1:04d}: {lines[i]}")
