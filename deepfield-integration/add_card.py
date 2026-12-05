from pathlib import Path
p=Path("templates/home.html")
s=p.read_bytes()
old=b"DEEPFIELD V0.9.1 &middot; 3D OPEN WORLD"
new=b"DEEPFIELD V1.0 &middot; 3D OPEN WORLD"
assert s.count(old)==1
p.write_bytes(s.replace(old,new,1))
