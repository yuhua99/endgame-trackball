import base64, fcntl, json, os, signal, struct, subprocess, sys, termios


def launch(args):
    tabs = [a.partition("=")[::2] for a in args]
    bad = [a for a, (name, path) in zip(args, tabs) if not name or not path]
    if not args or bad:
        sys.exit(f"usage: show.py 'TAB NAME=PNG' ...; missing a tab name or path in: {' '.join(bad)}")
    for _, path in tabs:
        with open(path, "rb") as f:
            if f.read(8) != b"\x89PNG\r\n\x1a\n":
                sys.exit(f"{path}: not a PNG; convert it to PNG first")
    clients = json.loads(subprocess.run(["rex", "client", "ls", "--json"], stdout=subprocess.PIPE, text=True, check=True).stdout)["clients"]
    if not any(c["info"]["kind"] == "app" and c["connection_state"] == "connected" for c in clients):
        sys.exit("no Rex app connected; give the user these paths instead: " + " ".join(p for _, p in tabs))
    for name, path in tabs:
        subprocess.run(["rex", "window", "new", name, "--", sys.executable, os.path.abspath(__file__), "--view", os.path.abspath(path)],
                       check=True, stdout=subprocess.DEVNULL)


def draw():
    signal.pthread_sigmask(signal.SIG_BLOCK, {signal.SIGWINCH})
    rows, cols, xpx, ypx = struct.unpack("HHHH", fcntl.ioctl(sys.stdout, termios.TIOCGWINSZ, b"\0" * 8))
    cw, ch = (xpx / cols, ypx / rows) if xpx and ypx else (1, 2)
    w, h = struct.unpack(">II", png[16:24])
    fit = f"c={cols}" if rows < 2 or w / (cols * cw) > h / ((rows - 1) * ch) else f"r={rows - 1}"
    d = base64.b64encode(png)
    out = sys.stdout.buffer
    out.write(b"\x1b_Ga=d,d=A,q=2\x1b\\\x1b[2J\x1b[H")
    for i in range(0, len(d), 4096):
        head = f"a=T,f=100,q=2,{fit}," if i == 0 else ""
        out.write(f"\x1b_G{head}m={int(i + 4096 < len(d))};".encode() + d[i:i + 4096] + b"\x1b\\")
    out.write(b"\r\nEnter: close")
    out.flush()
    signal.pthread_sigmask(signal.SIG_UNBLOCK, {signal.SIGWINCH})


if sys.argv[1:2] == ["--view"]:
    png = open(sys.argv[2], "rb").read()
    signal.signal(signal.SIGWINCH, lambda *_: draw())
    draw()
    input()
else:
    launch(sys.argv[1:])
