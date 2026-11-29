"""Walk one fixture: a repeating test sequence on one DMX address, everything else dark.

    python3 walk.py 1                 # white 1s, black 1s, red 1s, green 1s, blue 1s, and round again
    python3 walk.py 51 --step 2       # slower
    python3 walk.py 1 --channels      # one channel at a time instead: ch1, ch2, ... ch8, each full, alone

The colour sequence assumes the 8-channel RGBW layout (dimmer, red, green, blue, white, strobe, program,
speed). A unit that shows something else under it has a different layout or mode - that is the finding;
write it in fixtures.md. Ctrl-C stops it, darkens the address, and hands every channel back to the looks.
"""
import argparse, json, os, time, urllib.request

CONSOLE = os.environ.get("CONSOLE", "http://127.0.0.1:8730")
#          dimmer  R    G    B    W   strobe program speed
STEPS = [("white", [255, 255, 255, 255, 255, 0, 0, 0]),
         ("black", [0, 0, 0, 0, 0, 0, 0, 0]),
         ("red",   [255, 255, 0, 0, 0, 0, 0, 0]),
         ("green", [255, 0, 255, 0, 0, 0, 0, 0]),
         ("blue",  [255, 0, 0, 255, 0, 0, 0, 0])]


def post(path, body):
    req = urllib.request.Request(CONSOLE + path, data=json.dumps(body).encode(), method="POST",
                                 headers={"Content-Type": "application/json"})
    return urllib.request.urlopen(req, timeout=3).read()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("address", type=int); ap.add_argument("--step", type=float, default=1.0)
    ap.add_argument("--channels", action="store_true", help="one channel at a time, full, alone")
    a = ap.parse_args()
    steps = [(f"ch {a.address + i} alone", [255 if j == i else 0 for j in range(8)]) for i in range(8)] if a.channels else STEPS
    post("/api/channels", {"set": {str(c): 0 for c in range(1, 513)}})      # everything else dark, and held dark
    try:
        while True:
            for name, vals in steps:
                post("/api/channels", {"set": {str(a.address + i): v for i, v in enumerate(vals)}})
                print(f"\r  {a.address}: {name:<14}", end="", flush=True)
                time.sleep(a.step)
    except KeyboardInterrupt:
        pass
    finally:
        post("/api/channels", {"set": {str(a.address + i): 0 for i in range(8)}})
        post("/api/release", {"all": True})
        print("\nout: address dark, channels handed back to the looks")


if __name__ == "__main__":
    main()
