import base64, sys
for p in sys.argv[1:]:
    d = base64.b64encode(open(p, "rb").read())
    chunks = [d[i:i + 4096] for i in range(0, len(d), 4096)]
    for i, c in enumerate(chunks):
        head = "a=T,f=100," if i == 0 else ""
        more = 1 if i < len(chunks) - 1 else 0
        sys.stdout.buffer.write(b"\x1b_G" + f"{head}m={more}".encode() + b";" + c + b"\x1b\\")
    print(f"\n{p}", flush=True)
input()
