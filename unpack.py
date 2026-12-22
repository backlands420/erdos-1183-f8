"""Join the pieces certificates.zip.NN, extract them into certificates/ and check the SHA-256 sums in CASES.txt."""
import glob, hashlib, io, os, zipfile
here = os.path.dirname(os.path.abspath(__file__)); out = os.path.join(here, "certificates"); os.makedirs(out, exist_ok=True)
want = {}
for l in open(os.path.join(here, "CASES.txt")):
    if l[0] != "#": a = l.split(); want[a[0] + ".cnf.xz"], want[a[0] + ".lrat.xz"] = a[5], a[6]
data = b"".join(open(p, "rb").read() for p in sorted(glob.glob(os.path.join(here, "certificates.zip.[0-9][0-9]"))))
with zipfile.ZipFile(io.BytesIO(data)) as f:
    if sorted(f.namelist()) != sorted(want) or len(want) != 660: raise SystemExit("wrong list of files")
    for n in want:
        b = f.read(n)
        if hashlib.sha256(b).hexdigest() != want[n]: raise SystemExit("wrong SHA-256: " + n)
        with open(os.path.join(out, n), "wb") as g: g.write(b)
print("extracted and matched 660 files")
