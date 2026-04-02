from pathlib import Path
lines = Path('app/schemas/admin.py').read_text(encoding='utf-8').splitlines()
output = []
start = max(0, len(lines)-60)
for i in range(start, len(lines)):
    output.append(f"{i+1:04d}: {lines[i]}")
Path('tempAdminSchema.out').write_text('\n'.join(output), encoding='utf-8')
