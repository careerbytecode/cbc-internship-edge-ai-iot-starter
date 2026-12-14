"""Practice sensor node of the Edge AI & IoT internship (CareerByteCode). Plain Python 3, nothing to install, offline.
Every set (1-20) is the cold room of another business with one small sensor node on the wall: temperature (as a raw 12-bit
number from the chip, 0 to 4095), humidity (percent) and vibration of the compressor (g). The node reads every 5 minutes.
Some 2-hour windows (24 readings) are fine, some show a problem: a one-reading spike (a glitch), a stuck sensor that repeats
one number, a slow drift up (the compressor is failing) or an open door (humidity and temperature jump, then fall back).
Later you read the same numbers from a real sensor in a free online simulator (Wokwi) or on a board."""
import math, random

SHOPS = ["Anna Bakery", "Kumar Mobiles", "Green Leaf Cafe", "Sri Textiles", "Book Nook", "Fresh Mart", "Spark Electricals",
         "Glow Salon", "Fit Zone", "Paws Pet Store", "Toy Planet", "Sweet Spot", "Print Hub", "Cycle World", "Herbal Care",
         "Pizza Corner", "Shoe Box", "Craft Studio", "Tech Fix", "Flower Bay"]
CITIES = ["Chennai", "Madurai", "Bengaluru", "Coimbatore", "Pune", "Hyderabad", "Kochi", "Mumbai", "Delhi", "Jaipur",
          "Lucknow", "Kolkata", "Ahmedabad", "Mysuru", "Trichy", "Chandigarh", "Indore", "Goa", "Vizag", "Puducherry"]
GOODS = ["cream cakes", "phone batteries", "milk", "dyed silk", "old books", "vegetables", "glue tubes", "hair colour",
         "protein drinks", "pet food", "rubber toys", "chocolates", "printer ink", "tyre tubes", "herbal syrups",
         "pizza dough", "leather shoes", "clay paints", "phone screens", "fresh flowers"]
KINDS = ["ok", "spike", "stuck", "drift", "door"]
KIND_TEXT = {"ok": "all normal", "spike": "one reading jumps far away and comes back (a glitch)",
             "stuck": "the sensor repeats exactly the same number", "drift": "the temperature climbs slowly (the compressor is failing)",
             "door": "humidity and temperature jump together, then fall back (the door was left open)"}
N = 24          # readings in one window: 24 x 5 minutes = 2 hours
ERROR = 4095    # the chip sends 4095 when the wire is loose


def shop(s):
    s = max(1, min(20, int(s))); r = random.Random(7700 + s)
    return {"set": s, "biz": SHOPS[s - 1], "city": CITIES[s - 1], "goods": GOODS[s - 1], "kind": "cold room sensor node",
            "base": r.choice([3.0, 4.0, 5.0, 6.0, 8.0]), "hum": r.choice([55, 60, 65, 70]), "noise": r.choice([0.10, 0.15, 0.20])}


def to_raw(c):
    """Celsius -> the raw 12-bit number the chip sends (-50 C = 0, 100 C = 4095)."""
    return max(0, min(4094, int(round((c + 50) * 4095 / 150))))


def to_c(raw):
    """The raw 12-bit number -> Celsius, one decimal."""
    return round(raw * 150 / 4095 - 50, 1)


def window(s, kind, k, noise=None):
    """Window number k of one kind for set s: 24 readings, each {"minute", "raw", "hum", "vib"}. noise = temperature noise in C."""
    A = shop(s); r = random.Random(s * 100019 + KINDS.index(kind) * 1013 + k); nz = A["noise"] if noise is None else noise
    t0 = A["base"] + r.uniform(-0.5, 0.5); h0 = A["hum"] + r.uniform(-3, 3); vib0 = r.uniform(0.05, 0.12)
    temps = [t0 + r.gauss(0, nz) for _ in range(N)]; hums = [h0 + r.gauss(0, 0.8) for _ in range(N)]
    if kind == "spike":
        i = r.randrange(3, N - 3); temps[i] += r.choice([-1, 1]) * r.uniform(12, 20)
    if kind == "drift":
        rate = r.uniform(0.22, 0.32)
        temps = [t + rate * i for i, t in enumerate(temps)]
    if kind == "door":
        i = r.randrange(4, N - 10); L = r.randrange(3, 6)
        for j in range(i, i + L):
            temps[j] += r.uniform(2.5, 3.5); hums[j] += r.uniform(18, 25)
    raws = [to_raw(t) for t in temps]
    if kind == "stuck":
        raws = [raws[0]] * N
    return [{"minute": 5 * i, "raw": raws[i], "hum": round(hums[i], 1), "vib": round(vib0 + abs(r.gauss(0, 0.02)), 3)} for i in range(N)]


def dataset(s, part="train", noise=None):
    """(window, kind, k) triples. train = windows 0-9 of every kind, test = 10-15, new = 16-23."""
    ks = {"train": range(0, 10), "test": range(10, 16), "new": range(16, 24)}[part]
    return [(window(s, kind, k, noise), kind, k) for kind in KINDS for k in ks]


def day(s):
    """One whole day (12 windows = 288 readings) as a list of (window, kind). Two windows of the day hide a problem."""
    r = random.Random(5500 + s); bad = r.sample(range(12), 2); kinds = r.sample(KINDS[1:], 2)
    return [(window(s, kinds[bad.index(w)] if w in bad else "ok", 40 + w), kinds[bad.index(w)] if w in bad else "ok") for w in range(12)]


def stream(s):
    """The day as one stream of 288 readings, with a few loose-wire errors (raw 4095) the node must drop."""
    out = []; r = random.Random(3300 + s)
    for w, (win, _) in enumerate(day(s)):
        for x in win:
            y = dict(x, minute=w * 120 + x["minute"])
            if r.random() < 0.02:
                y["raw"] = ERROR
            out.append(y)
    return out
