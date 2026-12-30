#!/usr/bin/env python3
"""Fly through the words: words placed in a 3D space, one camera that flies from word to word on the beat, written as a
Fusion composition with Textizo3D. Python's standard library only.

    python textizo3d_flight.py example                        prints a small song.json to start from
    python textizo3d_flight.py plan  song.json                the plan and how long every word can be read
    python textizo3d_flight.py build song.json song.setting   the same, and writes the composition
    python textizo3d_flight.py fonts                          the fonts that work

The guide's section "Fly through the words" explains song.json. Its field "world" gives the film the look of a picture.
Copy the .setting's text and paste it on the Fusion page, then connect the node the tool names to MediaOut1. All camera
keyframes are on one node, CAMERA; the hall's light is on HALL_LIGHTS; every word reads both through expressions. A
.setting that is there already is replaced in my-presets; elsewhere only with --overwrite."""

import bisect, json, math, os, re, sys, unicodedata

HERE = os.path.dirname(os.path.abspath(__file__))
P3, P2 = "ofx.com.clipizo.textizo3dfx", "ofx.com.clipizo.textizofx"
FOV = 42.0
MINE = os.path.join(os.path.dirname(HERE), "my-presets")


def read_json(path, what):
    try:
        with open(path, encoding="utf-8-sig") as handle:
            return json.load(handle)
    except OSError as e:
        raise SystemExit("%s: can't read %s (%s)" % (what, path, e.strerror))
    except ValueError as e:
        raise SystemExit("%s: %s is not valid JSON: %s" % (what, path, e))


# each font's letters: width, box, holes
LETTERS = read_json(os.path.join(os.path.dirname(HERE), "reference", "flight-letters.json"), "the letters' sizes")


def installed(plugin):
    """is this Clipizo plugin on this computer?"""
    places = [
        os.path.join(os.environ.get("CommonProgramFiles", r"C:\Program Files\Common Files"), "OFX", "Plugins"),
        "/Library/OFX/Plugins",
        "/usr/OFX/Plugins",
    ] + os.environ.get("OFX_PLUGIN_PATH", "").split(os.pathsep)
    return any(q and os.path.isdir(os.path.join(q, plugin + ".ofx.bundle")) for q in places)


# ------------------------------------------------------------------------------------------------------------ the looks
STEEL = {
    "FaceColor": (0.82, 0.82, 0.84),
    "SideColor": (0.34, 0.34, 0.36),
    "T3Metal": 1,
    "T3Roughness": 0.50,
    "T3Coat": 0,
    "ExtrusionDepth": 0.6,
    "BevelDepth": 0.024,
    "BevelWidth": 0.022,
    "T3Strips": 0.6,
    "T3StripCount": 4,
    "T3StripWidth": 2.0,
    "EnvironmentTop": (0.16, 0.165, 0.175),
    "EnvironmentBottom": (0.01, 0.01, 0.012),
}
THIN = {
    **STEEL,
    "FaceColor": (0.95, 0.95, 0.96),
    "SideColor": (0.30, 0.30, 0.32),
    "ExtrusionDepth": 0.22,
    "BevelDepth": 0.01,
    "BevelWidth": 0.01,
    "EnvironmentTop": (0.42, 0.425, 0.44),
}
#        the soft light on the letters, the light from behind, how bright, the hall's own colour, the metal
LOOKS = {
    "steel": ((1, 1, 1), (1, 1, 1), 0.36, (1, 0.98, 0.95), (0.82, 0.82, 0.84)),
    "fire": ((1, 0.36, 0.10), (1, 0.28, 0.06), 0.34, (1, 0.52, 0.24), (1, 0.90, 0.86)),
    "gold": ((1, 0.95, 0.86), (1, 0.76, 0.46), 0.27, (1, 0.74, 0.40), (1, 0.76, 0.42)),
    "ice": ((0.80, 0.90, 1), (0.50, 0.73, 1), 0.36, (0.50, 0.74, 1), (0.82, 0.82, 0.84)),
    "dim": ((1, 0.82, 0.64), (1, 0.66, 0.40), 0.27, (1, 0.66, 0.38), (0.82, 0.82, 0.84)),
    "red": ((1, 0.16, 0.12), (1, 0.10, 0.08), 0.36, (1, 0.30, 0.24), (1, 0.84, 0.82)),
    "blue": ((0.24, 0.46, 1), (0.14, 0.34, 1), 0.38, (0.30, 0.50, 1), (0.84, 0.88, 1)),
    "green": ((0.36, 1, 0.42), (0.20, 1, 0.30), 0.30, (0.45, 1, 0.52), (0.86, 1, 0.86)),
    "violet": ((0.62, 0.36, 1), (0.50, 0.22, 1), 0.36, (0.62, 0.44, 1), (0.90, 0.84, 1)),
}


def own_look(c):
    """a look of its own from one colour, "#RRGGBB": strong light in that colour on grey metal"""
    r, g, b = (int(c[i : i + 2], 16) / 255 for i in (1, 3, 5))
    m = max(r, g, b, 0.01)
    q = [(v / m) ** 1.6 for v in (r, g, b)]
    mix = lambda t, w: tuple(round(v + (w - v) * t, 3) for v in q)
    return mix(0.12, 1), mix(0.04, 1), 0.36, mix(0.35, 1), mix(0.80, 1)


# "world" in the song file: the look of a picture instead of metal in a dark hall
MATERIALS = {
    "matte": {"T3Metal": 0, "T3Roughness": 1, "T3Specular": 0, "T3Coat": 0, "T3EnvIntensity": 0},
    "glossy": {"T3Metal": 0, "T3Roughness": 0.35, "T3Specular": 1, "T3Coat": 1, "T3EnvIntensity": 1},
    "metal": {"T3Metal": 1, "T3Roughness": 0.28, "T3Specular": 1, "T3Coat": 0, "T3EnvIntensity": 1.3},
}
LIGHTS = ("warm", "cool", "hard", "soft", "left", "right")
GROUNDS = ("wall", "floor", "mirror", "none")
# a line's look there: the colour of its big word
PAINT = {
    "fire": "#F0561F",
    "gold": "#E8A92F",
    "ice": "#9CCBEE",
    "red": "#DC2F2A",
    "blue": "#2A5CDB",
    "green": "#2F9E4C",
    "violet": "#7F47D6",
}


def rgb(c):
    return tuple(int(c[i : i + 2], 16) / 255 for i in (1, 3, 5))


def between(a, b, t):
    return tuple(max(0, min(1, u + (v - u) * t)) for u, v in zip(a, b))


class World:
    """the room, the letters and the light of a picture"""

    def __init__(self, w):
        back, light = w["background"], str(w.get("light") or "").lower()
        self.back = [rgb(q) for q in ([back] if isinstance(back, str) else back)]
        self.wall, self.ground = self.back[0], w.get("ground", "wall")
        self.face = rgb(w["letters"])
        self.side = rgb(w["sides"]) if w.get("sides") else None
        self.tint = between((1, 1, 1), tuple(q / max(0.01, *self.wall) for q in self.wall), 0.5)  # what the wall throws back
        self.wait = rgb(w["waiting"]) if w.get("waiting") else self.wall
        self.material = MATERIALS[w.get("material", "matte")]
        self.pillars = w.get("pillars") and (rgb(w["pillars"]) if isinstance(w["pillars"], str) else between(self.wall, (0, 0, 0), 0.12))
        kind = "hard" if "hard" in light else "soft" if "soft" in light else ""
        self.key = (1, 0.95, 0.87) if "warm" in light else (0.88, 0.94, 1) if "cool" in light else (1, 1, 1)
        s = 1 if "right" in light else -1
        self.sun = (0.53 * s, 0.53, 0.66) if self.ground == "wall" else (0.52 * s, 0.62, 0.59)  # where it stands
        self.soft = {"hard": 0.0045, "soft": 0.022}.get(kind, 0.009)
        self.around = {"hard": 0.54, "soft": 0.68}.get(kind, 0.6)  # the light from everywhere
        bright = sum(a * b for a, b in zip((0.30, 0.59, 0.11), self.wall))
        self.dark = 0.62 - 0.35 * bright + {"hard": 0.05, "soft": -0.07}.get(kind, 0) - 0.1 * (self.ground == "mirror")  # a shadow

    def paint(self, look):
        """the big word's colour: the letters', or the line's own"""
        if look[0] == "#" or look in PAINT:
            return rgb(PAINT.get(look, look))
        return between(self.face, self.wait, 0.3) if look == "dim" else self.face

    def pale(self, look):
        """does a word in this look hardly differ from the room, or from a word that waits?"""
        return any(sum(k * (u - v) ** 2 for k, u, v in zip((2, 4, 3), self.paint(look), q)) < 0.15 for q in (self.wall, self.wait))


BASE = {"LinkColors": 0, "EdgeSmoothing": 3, "T3HoldStill": 0, "FitToFrame": 0, "T3Smudges": 0}
COLOURS = {"FaceColor", "SideColor", "KeyColor", "FillColor", "UnderColor", "FloorColor", "EnvironmentTop", "EnvironmentBottom"}
ACTS = ("tower", "fall", "shatter", "freeze", "sink")
STOREY = 6.75

EXAMPLE = {
    "fps": 30,
    "start": 0,
    "end": 350,
    "kicks": [104, 124, 144, 204, 224, 244, 284, 304],
    "claps": [114, 134, 214, 234, 294],
    "title": "MY SONG",
    "lines": [
        {"words": [["PAINT", 80], ["IT", 87], ["ALL", 93], ["RED", 104]], "look": "red"},
        {"words": [["MAKE", 180], ["IT", 190], ["SHINE", 204]], "look": "gold"},
        {"words": [["LAND!", 284]], "act": "fall"},
    ],
}


# ---------------------------------------------------------------------------------------------------------- the song file
FIELDS = (
    "fps start end kicks claps title lines font small_font size capitals hall grain blur_samples world".split(),
    "words big each mood look act exit scale".split(),
    "text until size with".split(),
    "background letters sides material light ground waiting pillars".split(),
)


def checked(spec):
    """the song as it was written, with its mistakes said in plain words"""

    def number(v, what):
        if isinstance(v, bool) or not isinstance(v, (int, float)):
            raise SystemExit("%s must be a number, not %s" % (what, json.dumps(v)))

    def known(d, fields, where):
        for k in d:
            if k not in fields:
                raise SystemExit("%sno field %r. Fields: %s" % (where, k, ", ".join(fields)))

    if not isinstance(spec, dict) or not isinstance(spec.get("lines"), list) or not spec["lines"]:
        raise SystemExit('the song needs "lines": [ ... ] with at least one line of words')
    known(spec, FIELDS[0], "")
    for k in ("fps", "start", "end", "blur_samples"):
        if spec.get(k) is not None:
            number(spec[k], k)
    for k in ("kicks", "claps"):
        for f in spec.get(k) or []:
            number(f, "every frame in " + k)
    title = spec.get("title")
    if isinstance(title, dict):
        known(title, FIELDS[2], "title: ")
        if not str(title.get("text") or "").strip():
            raise SystemExit('title: it needs a "text"')
        if title.get("with") not in (None, "TextizoFX", "Textizo3D"):
            raise SystemExit('title: "with" is TextizoFX or Textizo3D, not %r' % title["with"])
        for k in ("until", "size"):
            if title.get(k) is not None:
                number(title[k], "title: " + k)
    w = spec.get("world")
    if w is not None:
        if not isinstance(w, dict):
            raise SystemExit('"world" is a field of its own: {"background": "#D09E74", "letters": "#EEE6DA"}')
        known(w, FIELDS[3], "world: ")
        for k in ("background", "letters", "sides", "waiting", "pillars"):
            two = k == "background" and isinstance(w.get(k), list) and len(w[k]) == 2
            if k in FIELDS[3][:2] and not w.get(k):
                raise SystemExit('world: it needs "%s", a colour like "#D09E74"' % k)
            for q in w[k] if two else [w.get(k)]:
                if not (q is None or k == "pillars" and isinstance(q, bool) or re.fullmatch("#[0-9A-Fa-f]{6}", str(q))):
                    raise SystemExit('world: %s must be a colour like "#D09E74", not %s' % (k, json.dumps(q)))
        if w.get("material", "matte") not in tuple(MATERIALS):
            raise SystemExit("world: material %r. Materials: %s" % (w["material"], ", ".join(MATERIALS)))
        if w.get("ground", "wall") not in GROUNDS:
            raise SystemExit("world: ground %r. Grounds: %s" % (w["ground"], ", ".join(GROUNDS)))
        for q in re.findall(r"[^\s,]+", str(w.get("light") or "").lower()):
            if q not in LIGHTS:
                raise SystemExit("world: light %r. Words for the light: %s" % (q, ", ".join(LIGHTS)))
    for n, l in enumerate(spec["lines"], 1):
        where = "line %d: " % n
        if not isinstance(l, dict) or not isinstance(l.get("words"), list) or not l["words"]:
            raise SystemExit(where + 'it needs "words": [["WORD", 90], ["NEXT", 99]]')
        known(l, FIELDS[1], where)
        if l.get("mood") not in (None, "hall", "dark"):
            raise SystemExit(where + 'mood %r. Moods: "dark", or leave it out' % l["mood"])
        if l.get("exit") not in (None, "hole", "over", "beside"):
            raise SystemExit(where + "exit %r. Exits: hole, over, beside" % l["exit"])
        number(l.get("scale", 1), where + "scale")
        for w in l["words"]:
            pair = [w.get("text"), w.get("at")] if isinstance(w, dict) else w
            if not isinstance(pair, list) or len(pair) < 2 or not str(pair[0]).strip():
                raise SystemExit(where + 'write a word as ["WORD", its frame], not %s' % json.dumps(w))
            number(pair[1], where + "the frame of %r" % pair[0])
    return spec


# ------------------------------------------------------------------------------------------------------- letters and curves
def letter(font, ch):
    """a letter's numbers in this font: [width, left, right, bottom, top, holes...]; accents and curly quotes count as
    the plain sign, None when it was not measured"""
    same = {"\u2018": "'", "\u2019": "'", "\u201c": '"', "\u201d": '"', "\u2013": "-", "\u2014": "-"}
    table = LETTERS[font]
    return table.get(ch) or table.get(same.get(ch, "")) or table.get(unicodedata.normalize("NFD", ch)[0])


def shape(text, font):
    """(left, right, bottom, top, holes [x, y, room]) of a word at Size 1 about its Position; the plugin sets letters
    by their widths, without kerning"""
    x, ink, holes = 0.0, [], []
    for ch in text:
        a = letter(font, ch) or LETTERS[font]["H"]
        if a[2] > a[1]:
            ink.append((x + a[1], x + a[2], a[3], a[4]))
        holes += [(x + h[0], h[1], h[2]) for h in a[5:]]
        x += a[0]
    if not ink:
        raise SystemExit("nothing to draw in %r" % text)
    return (
        min(i[0] for i in ink) - x / 2,
        max(i[1] for i in ink) - x / 2,
        min(i[2] for i in ink),
        max(i[3] for i in ink),
        [(h[0] - x / 2, h[1], h[2]) for h in holes],
    )


def sign_at(text, font, x):
    """the letter of a word (Size 1, about its Position) that stands at x"""
    widths = [(letter(font, ch) or LETTERS[font]["H"])[0] for ch in text]
    left = -sum(widths) / 2
    for ch, w in zip(text, widths):
        left += w
        if x < left:
            return ch
    return text[-1]


class Smooth:
    """one smooth curve through keys (frame, value) that never overshoots; in Fusion a Bezier with handles a third of
    the way"""

    def __init__(self, keys):
        k = sorted(dict(keys).items())
        self.x, self.y = [a for a, _ in k], [b for _, b in k]
        n = len(k)
        self.m = [0.0] * n
        h = [self.x[i + 1] - self.x[i] for i in range(n - 1)]
        d = [(self.y[i + 1] - self.y[i]) / h[i] for i in range(n - 1)]
        for i in range(1, n - 1):
            if d[i - 1] * d[i] > 0:
                a, b = 2 * h[i] + h[i - 1], h[i] + 2 * h[i - 1]
                self.m[i] = (a + b) / (a / d[i - 1] + b / d[i])

    def __call__(self, f):
        i = bisect.bisect_right(self.x, f) - 1
        if i < 0:
            return self.y[0]
        if i >= len(self.x) - 1:
            return self.y[-1]
        h = self.x[i + 1] - self.x[i]
        t = (f - self.x[i]) / h
        return (
            (1 + 2 * t) * (1 - t) ** 2 * self.y[i]
            + t * (1 - t) ** 2 * h * self.m[i]
            + t * t * (3 - 2 * t) * self.y[i + 1]
            + t * t * (t - 1) * h * self.m[i + 1]
        )


def axes(c):
    o, t = math.radians(c["Orbit"]), math.radians(c["Tilt"])
    return (
        (math.sin(o) * math.cos(t), math.sin(t), math.cos(o) * math.cos(t)),
        (math.cos(o), 0, -math.sin(o)),
        (-math.sin(o) * math.sin(t), math.cos(t), -math.cos(o) * math.sin(t)),
    )


def eye(c):
    n = axes(c)[0]
    return tuple(c[k] + c["Distance"] * n[i] for i, k in enumerate("XYZ"))


def depth(c, p):
    n = axes(c)[0]
    return c["Distance"] - sum((p[i] - c[k]) * n[i] for i, k in enumerate("XYZ"))


def up(at, t, k):
    """how high above its place a falling word is: as things fall, faster and faster, for 9 frames at 30 fps"""
    return 7.5 * (1 - (1 - max(0, min(1, (at - t) / (9 * k)))) ** 2)


def line(ks, t):
    if t <= ks[0][0]:
        return ks[0][1]
    for (a, u), (b, v) in zip(ks, ks[1:]):
        if t <= b:
            return u + (v - u) * (t - a) / (b - a)
    return ks[-1][1]


class Word:
    def __init__(self, text, at, font, size, pos, turn=0.0, **kw):
        self.text, self.at, self.font, self.size, self.turn = text, at, font, size, turn
        l, r, b, t, h = shape(text, font)
        self.box = [v * size for v in (l, r, b, t)]
        self.holes = [tuple(v * size for v in q) for q in h]
        self.floor = kw.pop("floor", 0.0)
        self.pos = pos if not kw.pop("stand", False) else (pos[0], self.floor - self.box[2], pos[2])
        d = dict(
            name=text,
            look="steel",
            metal=THIN,
            big=False,
            stage=False,
            reflect=True,
            show=at - 50,
            end=None,
            rest=0.0,
            off=None,
            pool=None,
            dim=0.12,
            fill=None,
            key=0.0,
            back=140,
            rim=0.45,
            soft=0.0,
            shine=None,
            angle=0.0,
            fall=None,
            burst=None,
            gone=None,
            last=None,
            sk=0.42,
        )
        d.update(kw)
        self.__dict__.update(d)

    def corners(self, mirror=False):
        a = math.radians(self.turn)
        y = lambda v: 2 * self.floor - (self.pos[1] + v) if mirror else self.pos[1] + v
        return [
            (self.pos[0] + x * math.cos(a), y(v), self.pos[2] - x * math.sin(a))
            for x in self.box[:2]
            for v in self.box[2:]
        ]

    def lights(self):
        """its light as straight lines: out of the dark, fully on at its own frame (a little too bright), steady, down to
        `rest` when `end` is given, and out for good when `off` is (its light on the floor when `pool` is)"""
        fi = LOOKS[self.look][2] if self.fill is None else self.fill

        def ks(before, value, over, off=self.off):
            k = [(self.show, 0), (self.at - 2, before), (self.at, value * over), (self.at + 12, value)]
            if self.end is not None:
                still = 1 if self.end >= self.at + 12 else over + (1 - over) * (self.end - self.at) / 12
                k = [q for q in k if q[0] < self.end] + [(self.end, value * still), (self.end + 6, value * self.rest)]
            if off is not None:
                k = [q for q in k if q[0] < off] + [(off, line(k, off)), (off + 6, 0)]
            return k

        return {
            "Fill": ks(fi * self.dim, fi, 1.18),
            "Env": ks(0.34, 1, 1),
            "Key": ks(self.key * self.rim, self.key, 1.2),
            "Floor": ks(self.sk * self.rim, self.sk, 1.2, self.off if self.pool is None else self.pool),
        }


# -------------------------------------------------------------------------------------------------------------- the plan
class Flight:
    CAMS = ("X", "Y", "Z", "Orbit", "Tilt", "Distance", "Focus")

    def __init__(self, spec):
        self.spec = checked(spec)
        self.world = World(spec["world"]) if spec.get("world") else None
        self.fps = spec.get("fps", 30)
        self.k = self.fps / 30.0
        self.size = spec.get("size", [1920, 1080])
        self.aspect = self.size[0] / self.size[1]
        self.start = s0 = round(spec.get("start", 0))
        lines, before, after = self.part(spec["lines"])
        inside = lambda f: f >= s0 and (not spec.get("end") or f < spec["end"])
        self.kicks = sorted(round(f) - s0 for f in spec.get("kicks") or [] if inside(f))
        self.claps = sorted(round(f) - s0 for f in spec.get("claps") or [] if inside(f))
        self.hits = sorted(set(self.kicks + self.claps))
        self.big_font = spec.get("font", "Inter Black")
        medium = self.big_font.rsplit(" ", 1)[0] + " Medium"
        self.small_font = spec.get("small_font") or (medium if medium in LETTERS else self.big_font)
        for font in (self.big_font, self.small_font):
            if font not in LETTERS:
                raise SystemExit("font %r is not measured. Use one of: %s" % (font, ", ".join(LETTERS)))
        self.keys = {n: [] for n in self.CAMS}
        self.words, self.hall, self.later, self.notes = [], [], [], []
        self.floors = [(-(10**6), 0.0)]
        self.tracks = None
        self.passed = -(10**6)
        self.gates = []
        self.ways = {}  # (big word, frame): on which kicks the camera comes closer and how it leaves
        self.steps = []  # the kicks on which it comes closer, in the whole film
        self.quiet = []  # (from, to): where it stands still because the line says so
        self.leaves = 0  # where it leaves the last word
        self.stops = self.read(lines)
        last = self.stops[-1]["words"][-1][1]
        self.frames = round(spec["end"]) - s0 if spec.get("end") else round(last + 90 * self.k)
        if self.frames < last + 12 * self.k:
            raise SystemExit(
                "the last word is on frame %d, but the film ends on %d: it needs at least %d frames after it"
                % (last + s0, self.frames + s0, math.ceil(12 * self.k))
            )
        self.fly()
        for p in self.later:
            p()
        self.outside = before, after
        t = None if before else spec.get("title")  # (a later part of the song has no title)
        self.title = ({"text": t} if isinstance(t, str) else dict(t)) if t else None
        self.unknown()
        if self.title:  # alone in the dark: the words come out of it when the title is gone
            first = self.stops[0]["words"][0][1]
            u = self.title["until"] = (
                round(self.title["until"]) - s0 if self.title.get("until") else first - round(18 * self.k)
            )
            if u < 30 * self.k:
                self.notes.append(
                    "the title has only %d frames: start the composition earlier, or leave the title out" % max(0, u)
                )
                self.title["until"] = u = max(12, u)
            for w in self.words:
                w.show = max(w.show, min(u, w.at - 4))
        self.cut()
        for look in sorted({w.look for w in self.words if w.big} | {"steel"}) if self.world else ():
            if self.world.pale(look):
                self.notes.append(
                    'world: %s hardly differ in colour from the background or from the words that wait. Make one of them darker or lighter'
                    % ("the letters" if look == "steel" else "big words with the look " + look)
                )

    def unknown(self):
        """letters that were not measured in the font: their width is a guess"""
        used = [(w.text, w.font) for w in self.words] + ([(self.title["text"], self.small_font)] if self.title else [])
        odd = {c for t, f in used for c in t if letter(f, c) is None}
        if odd:
            self.notes.append("not measured in this font, so look at how these letters sit: " + " ".join(sorted(odd)))

    # .................................................................................................. what the lines say
    def part(self, lines):
        """the lines from `start` to `end`, so that one song file can be built in parts: (number, line) of each, and how
        many come before and after"""
        end = self.spec.get("end")
        use, before, after = [], 0, 0
        for n, l in enumerate(lines):
            at = [round(w["at"] if isinstance(w, dict) else w[1]) for w in l["words"]]
            if max(at) < self.start:
                before += 1
            elif end and min(at) >= end:
                after += 1
            else:
                use.append((n, l))
        if not use:
            raise SystemExit("no line has its words between start %s and end %s" % (self.start, end))
        return use, before, after

    def read(self, lines):
        """lines -> stops: `front` = small words in front of the camera, `big` = one big word"""
        stops = []
        caps = self.spec.get("capitals", True)
        before = -1
        for n, l in lines:
            ws = [
                (
                    (w["text"], round(w["at"]) - self.start, bool(w.get("heavy")))
                    if isinstance(w, dict)
                    else (w[0], round(w[1]) - self.start, len(w) > 2 and w[2] == "heavy")
                )
                for w in l["words"]
            ]
            ws = [(str(t).upper() if caps else str(t), f, h) for t, f, h in ws]
            for t, f, _ in ws:
                if f < 0:
                    raise SystemExit(
                        "line %d: %r is on frame %d, before the start (%d). A part of a song begins with a whole line"
                        % (n + 1, t, f + self.start, self.start)
                    )
                if f < before:
                    raise SystemExit(
                        "line %d: %r is on frame %d, earlier than the word before it (%d)"
                        % (n + 1, t, f + self.start, before + self.start)
                    )
                before = f
            big = l.get("big", True)
            look, act = l.get("look", "steel"), l.get("act")
            mood = l.get("mood", "hall")
            if re.fullmatch(r"#[0-9A-Fa-f]{6}", str(look)):
                LOOKS.setdefault(look, own_look(look))
            if look not in LOOKS:
                raise SystemExit(
                    'line %d: look %r. Looks: %s, or a colour like "#FF3355"' % (n + 1, look, ", ".join(LOOKS))
                )
            if act and act not in ACTS:
                raise SystemExit("line %d: act %r. Acts: %s" % (n + 1, act, ", ".join(ACTS)))
            o = dict(line=n, look=look, act=act, mood=mood, exit=l.get("exit"), scale=l.get("scale", 1.0))
            if l.get("each"):
                stops += [
                    {**o, "kind": "big", "words": [w], "each": True, "index": i, "count": len(ws)}
                    for i, w in enumerate(ws)
                ]
                continue
            if big is False:
                i = None
            elif big is True:
                i = len(ws) - 1
            elif isinstance(big, int):
                i = big
            else:
                i = max((k for k, w in enumerate(ws) if w[0] in (big, str(big).upper())), default=None)
            if big is not False and (i is None or not 0 <= i < len(ws)):
                raise SystemExit("line %d: the big word %r is not in the line" % (n + 1, big))
            small, after = (ws, []) if i is None else (ws[:i], ws[i + 1 :])
            for g in self.groups(small, mood == "dark", act == "sink"):
                stops.append({**o, "kind": "front", "words": g})
            if i is not None:
                stops.append({**o, "kind": "big", "words": [ws[i]]})
            for g in self.groups(after, mood == "dark"):
                stops.append({**o, "kind": "front", "words": g, "act": None})
        return stops

    def groups(self, ws, dark, whole=False):
        """small words in groups that are read together: split where the singer waits longest, but only when each
        part keeps the camera for 14 frames"""
        letters = lambda q: sum(len(w[0]) for w in q)
        if not ws:
            return []
        if whole or (len(ws) <= 3 and letters(ws[:-1]) <= 12 if dark else len(ws) <= 4 and letters(ws) <= 13):
            return [ws]
        can = [
            i for i in range(1, len(ws)) if ws[i][1] - ws[0][1] >= 14 * self.k and ws[-1][1] - ws[i][1] >= 8 * self.k
        ]
        if not can:
            return [ws]
        alone = lambda q: 12 * self.k if len(q) == 1 and len(q[0][0]) <= 4 else 0
        best = max(
            can,
            key=lambda i: (ws[i][1] - ws[i - 1][1]) - 5 * abs(i - len(ws) / 2) * self.k - alone(ws[:i]) - alone(ws[i:]),
        )
        return self.groups(ws[:best], dark) + self.groups(ws[best:], dark)

    # ........................................................................................................ the camera
    def look(self, f, **kw):
        for n, v in kw.items():
            self.keys[n] = [q for q in self.keys[n] if q[0] != round(f)] + [(round(f), v)]
        self.tracks = None  # (the curves and the places on them are worked out anew)

    def pose(self, f, x, y, z, orbit=0.0, tilt=0.0, d=3.6, focus=None):
        self.look(f, X=x, Y=y, Z=z, Orbit=orbit, Tilt=tilt, Distance=d, Focus=focus or d)

    def cam(self, f):
        if self.tracks is None:
            self.tracks = {n: Smooth(k) for n, k in self.keys.items()}
            self.places = {}
        if f not in self.places:
            self.places[f] = {n: t(f) for n, t in self.tracks.items()}
        return self.places[f]

    def project(self, c, p):
        n, r, u = axes(c)
        q = [p[i] - c[k] for i, k in enumerate("XYZ")]
        z = c["Distance"] - sum(a * b for a, b in zip(q, n))
        if z <= 0.01:
            return None, None, z
        h = 2 * z * math.tan(math.radians(FOV / 2))
        return 0.5 + sum(a * b for a, b in zip(q, r)) / (h * self.aspect), 0.5 - sum(a * b for a, b in zip(q, u)) / h, z

    def ray(self, c, sx, sy, d):
        n, r, u = axes(c)
        h = 2 * d * math.tan(math.radians(FOV / 2))
        e = eye(c)
        return tuple(e[i] - n[i] * d + r[i] * (sx - 0.5) * h * self.aspect + u[i] * (0.5 - sy) * h for i in range(3))

    def wide(self, d):
        return 2 * d * math.tan(math.radians(FOV / 2)) * self.aspect

    def seen(self, w, f, margin=0.35, mirror=False):
        ps = [self.project(self.cam(f), p) for p in w.corners(mirror)]
        near = [p for p in ps if p[2] > 0.15]
        if not near:
            return False
        if len(near) < 4:
            return True
        return (
            max(p[0] for p in near) > -margin
            and min(p[0] for p in near) < 1 + margin
            and max(p[1] for p in near) > -margin
            and min(p[1] for p in near) < 1 + margin
        )

    def fly(self):
        """stop after stop: where the words stand and how the camera gets there on time"""
        s, K = self.stops, self.k
        first = s[0]["words"][0][1]
        ez, x, floor, side = 0.0, 0.0, 0.0, -1
        light = "steel"
        prev = None
        lead = min(9.0, 0.045 * first / K + 0.8)  # how far behind the first stop the camera starts
        for i, st in enumerate(s):
            ws, a, b = st["words"], st["words"][0][1], st["words"][-1][1]
            nxt = s[i + 1] if i + 1 < len(s) else None
            N = nxt["words"][0][1] if nxt else None
            dark = st["mood"] == "dark"
            if st["kind"] == "front":
                if prev is None:
                    ez = 0.0
                    self.pose(0, 0, floor + 0.95, lead - 3.6, 7 * side, 0, 3.6, 5.0)
                else:
                    ez = ez - (4.1 if prev["kind"] == "big" else 4.8)
                sink = st["act"] == "sink"
                y = floor + (0.95 if dark else 0.68)
                still = st["act"] == "freeze"
                # the camera leaves here
                if N is None:
                    go = max(b + 4 * K, min(b + 26 * K, self.frames - 11 * K))
                else:
                    go = max(a + 1, min(max(b + 4 * K, N - 10 * K), N - 5 * K))
                creep = 0 if still else min(1.3, 0.07 * (go - a) / K)
                o = 6 * side
                if sink:
                    down = floor - STOREY
                    self.pose(a, x * 0.4, floor + 0.1, ez - 3.7, o, 3, 3.7, 4.0)
                    mid = a + (go - a) * 0.5
                    self.pose(mid, 0, floor - 2.3, ez - 5.0, o, 6, 3.7, 4.1)
                    self.pose(go, 0, down + 2.2, ez - 6.3, o * 0.8, 6, 3.8, 4.2)
                    self.floors.append((round(max(self.passed, a - 12 * K)), down))
                    floor = down
                    ez -= 2.5
                else:
                    self.pose(a, x * 0.3, y, ez - 3.6, o, 0 if dark else -1, 3.6, 4.1)
                    self.pose(
                        go,
                        0,
                        y,
                        ez - creep - 3.6,
                        o * (0.3 if dark else 0.66) if not still else o,
                        0 if dark else -1,
                        3.6,
                        4.6 if not still else 4.1,
                    )
                    if still:
                        self.quiet.append((a, go))
                    else:
                        self.step(a, go)
                    ez -= creep
                self.leaves = go
                self.front(st, go, floor, dark, sink)
                x = 0.0
                if dark:
                    self.hall.append((a, 0.035 if prev else 0.0, "steel", 0.13))
                elif sink:
                    for q, v in ((0, 0.15), (0.4, 0.10), (0.8, 0.06)):
                        self.hall.append((round(a + (go - a) * q), v, st["look"], 0))
                elif still:
                    self.hall += [(a, 0.07, "steel", 0)] + ([(ws[1][1], 0.11, st["look"], 0)] if len(ws) > 1 else [])
                else:
                    self.hall.append((a, 0.12, light, 0.05))
            else:
                x, ez, floor, side = self.big(i, st, prev, nxt, N, x, ez, floor, side, dark)
                light = st["look"]
            prev = st
        end = self.frames - 1
        if self.stops[-1]["kind"] == "front":
            go, z = self.keys["Z"][-1]
            z -= 1.2 * min(1, (end - go) / (10 * K))
            self.look(end, X=0, Y=self.keys["Y"][-1][1], Z=z, Orbit=0, Tilt=0, Distance=3.6, Focus=4.6)
            self.hall += [(end - round(14 * K), 0.05, light, 0), (end - max(3, round(3 * K)), 0, light, 0)]

    def step(self, a, go):
        """small words: the camera's way from their first word to where it leaves, in steps that start on the kicks"""
        K = self.k
        a, go = round(a), round(go)
        ks = [f for f in self.kicks if a + 3 * K < f <= go - 5 * K]
        ways = {n: (dict(k)[a], dict(k)[go]) for n, k in self.keys.items()}
        way = abs(ways["Z"][1] - ways["Z"][0])
        if not ks or way < 0.05:
            return
        share = min(0.85, 0.45 * len(ks) / way)  # no step longer than 0.45; the rest is a slow drift between them
        for j, f in enumerate(ks):
            for t, done in ((f, j), (min(f + round(6 * K), go - 1), j + 1)):
                q = (1 - share) * (t - a) / (go - a) + share * done / len(ks)
                self.look(t, **{n: u + (v - u) * q for n, (u, v) in ways.items()})
        self.steps += ks

    def big(self, i, st, prev, nxt, N, x, ez, floor, side, dark):
        """one big word: the camera lands in front of it on its frame, comes closer on every kick and leaves through
        a letter"""
        K = self.k
        since = self.floors[-1][0]
        text, B, _ = st["words"][0]
        each = st.get("each")
        act = st["act"]
        font = self.big_font if not dark else self.small_font
        l, r, b, t, holes = shape(text, font)
        w1, cap1 = r - l, t - b
        if act == "sink" and (prev is None or prev["line"] != st["line"]):
            act = None
        land = 5.0 if each else 5.8
        tall = 0.70 if each and len(text) <= 2 else 0.52  # of the picture's height; a countdown's numbers are huge
        S = (
            min(
                0.80 * self.wide(land) / w1,
                tall * 2 * land * math.tan(math.radians(FOV / 2)) / cap1,
                3.8 if not each else 5.0,
            )
            * st["scale"]
        )
        if each:
            S = min(S, 0.46 * self.wide(land) / w1)
        if act == "tower":
            S = min(S, 1.95)
        if dark:
            S *= 0.92
        final = N is None
        room = (N if N else self.frames - 1) - B
        # how long the camera stays, and the way it leaves
        E = max(9 * K, min(19 * K, 0.36 * room))
        stay = max(B + 4 * K, (N or 0) - E)
        how = st["exit"]
        if not how:
            ok = [h for h in holes if h[2] * S > 0.13 and h[1] * S - b * S > 0.3]
            if act == "tower":
                how = "over"
            elif act == "shatter":
                how = "through"
            elif ok and (E >= 11 * K or final) and not (each and room < 30 * K):
                how = "hole"
            else:
                how = "beside" if each else "over"
        cap = cap1 * S
        pitch = cap * 1.18
        n = 5 if act == "tower" else 0
        up = pitch * n
        y = floor + up + (0.40 + 0.27 * cap if act != "tower" else 0.30)
        sg = side
        if prev is None:
            z = 0.0
            self.pose(0, 0, y, 9.0 if B > 20 * K else 4.0, sg * 12, -2, land, land)
        elif prev["kind"] == "front":
            z = ez - (11.0 if not dark else 15.4)
        else:
            z = self.at_z - (6.8 if each and prev.get("each") else 10.0 if B - self.left < 24 * K else 14.0)
        if each and prev and prev.get("each"):
            x = self.at_x + (self.half + 0.55) * (1 if st["index"] % 2 else -1)
        elif prev and prev["kind"] == "big" and prev["exit_"] == "beside":
            x = 0.0
        X0 = x if each else 0.0
        o = (17 * sg, -2 * sg) if not each else (9 * sg, 11 * sg)
        tl = (-4.5, -3) if act != "tower" else (-5, 6)
        D = (land, land - 0.95) if not each else (5.0, 4.7)
        if dark:
            o, tl, D = (4 * sg, 0), (0, 0), (8.6, 6.0)
        if act == "shatter":
            o, D = (16 * sg, 6 * sg), (6.0, 5.2)
        ks = [f for f in self.kicks if B + 6 * K < f < stay - 3 * K] if not final and act != "shatter" else []
        if act == "freeze":  # still while it is sung; on the next kick the camera moves again
            o, D, tl = (3 * sg, -3 * sg), (land, land - 0.95), (-2, -3)
            if not ks:
                o, D, tl = (3 * sg, 3 * sg), (land, land), (-2, -2)
        # does the whole word stay in the picture? if not, a smaller word
        for _ in range(40):
            bad = False
            for q in (0, 0.33, 0.66, 1):
                c = dict(
                    X=X0,
                    Y=y,
                    Z=z + 0.3 * (1 - q),
                    Orbit=o[0] + (o[1] - o[0]) * q,
                    Tilt=tl[0] + (tl[1] - tl[0]) * q,
                    Distance=D[0] + (D[1] - D[0]) * q,
                )
                w = Word(text, B, font, S, (X0, 0, z), stand=True, floor=floor + up)
                ps = [self.project(c, p) for p in w.corners()]
                bad = (
                    bad
                    or min(p[0] for p in ps) < 0.035
                    or max(p[0] for p in ps) > 0.965
                    or min(p[1] for p in ps) < 0.05
                )
            if not bad:
                break
            S *= 0.97
            cap = cap1 * S
            if act == "tower":
                pitch = cap * 1.18
                up = pitch * n
                y = floor + up + 0.30
            else:
                y = floor + 0.40 + 0.27 * cap
        W0 = Word(text, B, font, S, (X0, 0, z), stand=True, floor=floor + up)

        def middle(orbit, tilt, d):
            """how far to the side the camera must look so that the word's two ends are equally far from the edges"""
            lo, hi = -2.5, 2.5
            for _ in range(18):
                m = (lo + hi) / 2
                ps = [
                    self.project(dict(X=X0 + m, Y=y, Z=z, Orbit=orbit, Tilt=tilt, Distance=d), q) for q in W0.corners()
                ]
                mid = (min(q[0] for q in ps) + max(q[0] for q in ps)) / 2
                lo, hi = (m, hi) if mid > 0.5 else (lo, m)
            return (lo + hi) / 2

        off = (middle(o[0], tl[0], D[0]), middle(o[1], tl[1], D[1])) if not each else (0, 0)
        self.pose(B, X0 + off[0], y, z + 0.3, o[0], tl[0], D[0])
        stop = None
        if final:  # the camera leaves here: with the last drum hit, but not before the word can be read
            hits = [h for h in self.hits if h > B + 20 * K]
            stop = max(hits[-1] if hits else self.frames - 18 * K, B + 16 * K)
            stop = max(B + 4 * K, min(stop, self.frames - 9 * K))
        burst = None
        if act == "shatter":
            h = [f for f in self.hits if f >= B + 8 * K]
            latest = N - 12 * K if N else max(B + 4 * K, stop - 8 * K)
            burst = round(min(h[0] if h else B + 18 * K, B + 26 * K, latest))
            stay = max(burst, B + 8 * K)
        hole = (
            min((h for h in holes if h[2] * S > 0.13), key=lambda h: (-round(h[2] * S / 0.1), abs(h[0])), default=None)
            if how == "hole" and not (final and stop < B + 11 * K)
            else None
        )
        mix = lambda p, q: p[0] + (p[1] - p[0]) * q
        T = (N or 0) - stay
        if final:
            near = B + min(8 * K, (stop - B) * 0.5)
            hx, hy = (X0 + hole[0] * S, floor + up + (hole[1] - b) * S) if hole else (X0, y)
            self.pose(near, X0 + off[0], y, z, o[0] * 0.97, tl[0], D[0] - 0.1)
            m = near + (stop - near) * 0.55
            self.pose(m, X0 + (hx - X0) * 0.6, y + (hy - y) * 0.6, z, o[0] * 0.42, tl[0] * 0.5, D[0] - 1.2)
            if hole:
                self.pose(stop, hx, hy, z, 0, 0, 3.7)
                self.pose(stop + 9 * K, hx, hy, z - 5, 0, 0, 3.4)
                last = max(self.frames - 1, stop + 10 * K)
                self.pose(last, hx, hy, z - 5 - 6 * min(1, (last - stop - 9 * K) / (9 * K - 1)), 0, 0, 3.4)
            else:
                self.pose(stop, X0, y, z, 0, tl[1], D[1])
                self.pose(max(self.frames - 1, stop + 2), X0, y, z - 0.3, -o[1], tl[1], D[1] - 0.3)
            leave = self.leaves = max(stop, B + 9 * K)
        else:
            seq = [B] + ks
            if act == "freeze":
                self.quiet.append((B, ks[0] if ks else stay))
                seq = ks
                self.pose(ks[0] if ks else stay, X0 + off[0], y, z + 0.3, o[0], tl[0], D[0])
            m = len(seq)
            for j, f in enumerate(seq):
                p, q = j / m, (j + 1) / m
                e = seq[j + 1] if j + 1 < m else stay
                u, v = p + (q - p) * 0.12, p + (q - p) * 0.72
                swing = min(7 * K, (e - f) * 0.6)
                if j:
                    self.pose(f, X0 + mix(off, u), y, z, mix(o, u), mix(tl, u), mix(D, u))
                if e - f > 4:
                    v = v if f in ks else 0.3 / m
                    self.pose(f + swing, X0 + mix(off, v), y, z, mix(o, v), mix(tl, v), mix(D, v))
            if seq:
                self.pose(stay, X0 + off[1], y, z, o[1], tl[1], D[1])
            if hole:
                hx, hy = X0 + hole[0] * S, floor + up + (hole[1] - b) * S
                self.pose(stay + T * 0.37, X0 + (hx - X0) * 0.95, hy - 0.03, z - 0.7, 0, -0.5, 4.5)
                self.pose(stay + T * 0.68, hx, hy, z - 4.4, 0, 0, 4.0)
                x = hx
                ez = z - 0.4
            elif how == "over":
                self.pose(stay + T * 0.37, X0, floor + up + cap + 0.85, z - 0.4, 0, 4, 4.4)
                self.pose(stay + T * 0.68, X0, floor + up + cap + 0.55, z - 4.4, 0, 2, 4.0)
                ez = z - 0.4
            elif how == "through":
                self.pose(stay + T * 0.5, X0, y, z - 1.4, o[1] * 0.3, -2, 4.4)
                ez = z + 0.6
                x = X0
            else:
                ez = z - 0.4  # beside: the next stop stands to the side and pulls the camera past
            if N - stay < 7 * K:
                self.notes.append(
                    "the camera has only %d frames to fly from %s to %s: "
                    'give the line "big": false, or put the two lines together' % (N - stay, text, nxt["words"][0][0])
                )
            leave = stay
            how_ = (
                "through the " + sign_at(text, font, hole[0])
                if hole
                else {"through": "through the pieces"}.get(how, how)
            )
            self.steps += ks
            self.ways[text, B] = (
                "".join(", closer on %d" % (f + self.start) for f in ks[:1])
                + "".join(" %d" % (f + self.start) for f in ks[1:])
                + ", leaves "
                + {"over": "over it", "beside": "past it"}.get(how_, how_)
            )
            self.passed = stay + T * (0.55 if how != "through" else 0.8)
            if hole:
                self.gates.append((text, hx, hy, z, hole[2] * S, STEEL["ExtrusionDepth"], stay, N))
        if act == "tower" and not final:
            self.floors.append((round(stay + T * 0.5), floor + up))
        dim = 0.16 if not dark else 0.14
        look = st["look"]
        metal = {**THIN, "ExtrusionDepth": 0.4} if dark else {**STEEL, "FaceColor": LOOKS[look][4]}
        if look == "gold" and not dark:
            metal["SideColor"] = (0.62, 0.40, 0.17)
        out = round(max(B + 4, min(stop + 2, self.frames - 7))) if final and not hole else None  # dark at the end
        # the camera is through the last word, but the word's light on the floor would stay in the picture
        pool = round(min(stop + 9 * K, self.frames - 7)) if final and hole else None
        half = (leave - B) * 0.5
        sw = [(B - 4, -1.2), (B + min(7, half * 0.9), -0.72), (B + half, -0.3), (leave, 0.45), (leave + 10, 1.0)]
        sw = [(f, v * -sg) for f, v in sw if f <= leave + 10]
        show = max(B - round((60 if not dark else 10) * K), since)
        fall = None
        if act == "fall":
            fall = "%.5g+7.5*(1-(1-max(0,min(1,(%d-time)/%.5g)))^2)" % (floor - b * S, B, 9 * K)  # (see up)
            show = B - round(16 * K)
        if act == "tower":
            for j in range(n):
                self.words.append(
                    Word(
                        text,
                        B - round((n - j) * 2 * K),
                        font,
                        S,
                        (X0, 0, z),
                        stand=True,
                        floor=floor + pitch * j,
                        name="%s %d" % (text, j + 1),
                        look=look,
                        metal=metal,
                        big=True,
                        reflect=j == 0,
                        fill=0.09,
                        key=0.7,
                        show=show,
                        angle=14,
                        end=out,
                    )
                )
        self.words.append(
            Word(
                text,
                B,
                font,
                S,
                (X0, 0, z),
                stand=True,
                floor=floor + up,
                look=look,
                metal=metal,
                big=True,
                stage=not dark and act != "tower",
                reflect=act != "tower",
                dim=dim,
                key=0 if dark else 1.05,
                back=140 * (1 if sg < 0 else -1),
                show=show,
                shine=sw,
                fall=fall,
                sk=0.36 if look == "dim" else 0.42,
                burst=(burst, burst + round(27 * K)) if burst else None,
                gone=(burst + round(2 * K), burst + round(9 * K)) if burst else None,
                last=(burst + round(27 * K)) if burst else None,
                fill=0.42 if dark else None,
                end=out,
                pool=pool,
            )
        )
        if act == "sink" or look == "dim":
            self.hall.append((B, 0.045, look, 0.05))
        elif dark:
            self.hall.append((B, 0.035, "steel", 0.13))
        elif each:
            self.hall.append((B, 0.07 + 0.03 * min(st["index"], 3), look, 0.15))
        else:
            self.hall.append((B, 0.20, look, 0.24 if not final else 0.32))
        if not final:
            self.hall.append(
                (round(stay + T * 0.68), 0.13 if look != "dim" else 0.11, look if look != "dim" else "steel", 0.06)
            )
        else:
            self.hall += [
                (round(min(stop, self.frames - 9 * K)), 0.10, look, 0.30),
                (round(min(stop + 9 * K, self.frames - 4)), 0, look, 0),  # (black on the last frame)
            ]
        self.at_z, self.at_x, self.half, self.left = z, X0, w1 * S / 2, stay
        st["exit_"] = how
        st["size_"] = S
        return x if how != "beside" else 0.0, ez, floor + up, -side

    def front(self, st, go, floor, dark, sink):
        """small words in front of the camera: in one row, or in two when they are too long; placed after the whole
        camera path is known"""
        ws = st["words"]
        font = self.small_font
        gap = 0.42
        look = st["look"] if st["look"] in ("gold", "ice", "dim") else "steel"
        width = lambda q: sum((shape(t, f)[1] - shape(t, f)[0]) * g for t, _, f, g in q) + gap * (len(q) - 1)
        fonts = [(t, at, self.big_font if heavy else font, 1.3 if heavy else 1) for t, at, heavy in ws]
        one = self.aspect * 0.5625
        rows = [fonts] if width(fonts) <= 7.6 * one and not (dark and len(ws) > 1) and not sink else None
        if rows is None and not sink:
            if dark and len(fonts) <= 3 or len(fonts) == 1:
                j = len(fonts) - 1
            else:
                j = min(range(1, len(fonts)), key=lambda i: abs(width(fonts[:i]) - width(fonts[i:])))
            rows = [fonts[:j], fonts[j:]] if j else [fonts]
        if sink:
            rows = [[w] for w in fonts]
        n = len(ws)
        show = max(ws[0][1] - round((34 if dark else 46) * self.k), self.floors[-1][0])
        K = self.k
        done = None if not dark else go + round(1 * K)
        off = round(max(go + K, self.frames - 11 * K)) if st is self.stops[-1] else None

        def place():
            idx = 0
            for r, row in enumerate(rows):
                full = width(row)
                hmax = (0.20 if len(row) == 1 and not dark else 0.155) * max(g for *_, g in row)
                m = 0.76 if len(rows) == 1 else 0.70
                cap = max((shape(t, f)[3] - shape(t, f)[2]) * g for t, _, f, g in row)
                # the part of the picture's width that one unit of the letters takes
                k = min(m / full, hmax / (cap * self.aspect))
                span = full * k
                # a short row stands further apart: the camera comes closer, and the first word would grow over the next
                more = max(0, min((0.70 - span) / (len(row) - 1), 0.16)) if len(rows) == 1 and len(row) > 1 else 0
                span += more * (len(row) - 1)
                if len(rows) == 1:
                    left = 0.5 - span / 2
                elif sink:
                    left = 0.5 - span / 2 + (-0.10 if r % 2 == 0 else 0.10)
                else:
                    left = 0.13 if r % 2 == 0 else 0.87 - span
                need = span
                for t, at, f, g in row:
                    l, rr, b, tt, _ = shape(t, f)
                    wd = (rr - l) * g * k
                    c = self.cam(at)
                    if need < span:  # the camera has come closer, and the word before this one has grown
                        edge = max((p[0] for p in (self.project(c, p) for p in w.corners()) if p[0]), default=0)
                        left = max(left, min(edge + 0.85 * gap * k, 0.95 - need))
                    sx = left + wd / 2
                    left += wd + gap * k + more
                    need -= wd + gap * k + more
                    q = idx / max(1, n - 1)
                    d = 4.1 + 0.7 * q if not dark else 4.4 + 0.35 * idx + 0.3 * r
                    turn = (12 - 24 * sx) if n > 1 else 6 * (1 if sx < 0.5 else -1)
                    if n == 1:  # a long word on its own: whole for half a second, while the camera comes closer and drifts
                        p, late = self.ray(c, sx, 0.5, d), self.cam(min(go, at + round(15 * K)))
                        drift = self.project(late, p)[0] - 0.5
                        free = (0.46 - abs(drift)) * depth(late, p) / depth(c, p)
                        wd = min(wd, 0.45 + free)
                        sx += math.copysign(1, drift) * min(0, free - wd / 2)
                    size = wd * self.wide(d) / (rr - l)
                    kw = dict(
                        look=look, show=show, dim=0.14, fill=0.36, angle=12 - 16 * sx, metal=THIN if g == 1 else STEEL
                    )
                    kw["off"] = off
                    if g > 1:
                        kw.update(
                            look="steel", fill=0.44, key=0.9, back=140 if sx < 0.5 else -140, stage=not dark, dim=0
                        )
                        if idx + 1 < n and not dark:
                            kw.update(end=ws[idx + 1][1] - 2, rest=0.3)
                    out = dict(end=done, rest=0.12) if "end" not in kw else {}
                    if dark or sink or (len(rows) == 2 and r == 0):
                        sy = (0.41 if r == 0 else 0.60) if not sink else (0.50 if idx % 2 == 0 else 0.55)
                        if not dark and not sink:
                            sy = 0.33
                        if sink and r:  # under the word before it, which hasn't gone up far enough when they come fast
                            low = max((q[1] for q in (self.project(c, q) for q in w.corners()) if q[2] > 0.2), default=0)
                            tall = (tt - b) * g * k * self.aspect
                            sy = max(sy, min(low + 0.03 + tall / 2, 0.86 - tall / 2))
                        p = self.ray(c, sx, sy, d)
                        w = Word(
                            t,
                            at,
                            f,
                            size,
                            (p[0], p[1] - (b + tt) / 2 * size, p[2]),
                            turn,
                            floor=floor,
                            reflect=not sink,
                            **out,
                            **kw
                        )
                    else:
                        p = self.ray(c, sx, 0.5, d + (0.5 if len(rows) == 2 else 0))
                        w = Word(
                            t,
                            at,
                            f,
                            size * (1 if len(rows) == 1 else (d + 0.5) / d),
                            (p[0], 0, p[2]),
                            turn,
                            stand=True,
                            floor=floor,
                            **kw
                        )
                    w.stop = id(st)
                    self.words.append(w)
                    idx += 1

        self.later.append(place)

    # ........................................................................................ what is on screen, and when
    def cut(self):
        """from which frame to which every word, its reflection and its light on the floor are drawn"""
        end = self.frames - 1
        self.span(self.words, end)
        # a small word that still stands in front of a later one, a big one or one of the next line: dark, and gone when
        # that one lights up. One the camera flies past just then fills the picture for a frame or two, a white flash: gone
        # the frame before
        for b in self.words:
            for v in self.words:
                if v.big or v.at >= b.at or not v.r or v.r[1] < b.at - 2 or (not b.big and v.stop == b.stop):
                    continue
                late = b.at + round(8 * self.k)
                gone = next((f for f in (b.at - 2, b.at - 1) if self.over(v, b, f) > 0.5), b.at)
                if gone == b.at and all(self.over(v, b, f) <= (0.12 if f in (b.at + 2, late) else 0.3) for f in range(b.at, late + 1)):
                    continue
                v.last = min(v.last if v.last is not None else 10**6, gone - 1)
                v.end = min(v.end if v.end is not None else 10**6, max(v.at + 2, gone - round(6 * self.k)))
                v.rest = 0.0
                self.span([v], end)

    def span(self, words, end):
        for w in words:
            a, b = max(0, w.show), min(end, w.last if w.last is not None else end)
            near = [f for f in range(a, b + 1) if -20 < depth(self.cam(f), w.pos) < 34]
            on = [f for f in near if any(self.seen(w, f + q) for q in (-0.25, 0.25))]
            low = [f for f in near if any(self.seen(w, f + q, mirror=True) for q in (-0.25, 0.25))] if w.reflect else []
            low = [f for f in low if not w.gone or f < w.gone[1]]
            w.r = (on[0], on[-1]) if on else None
            w.r2 = (low[0], low[-1]) if low else None
            past = [f for f in near if f >= w.at and depth(self.cam(f), w.pos) < -1.5]
            w.r3 = (a if w.rim * w.key > 0.02 else w.at - 2, past[0] if past else b) if w.stage else None

    def read_frames(self, w):
        """(frames it can be read from its own frame on, its place in the picture on that frame)"""
        n = 0
        place = None
        if not w.r or w.r[0] > w.at:
            return 0, None
        for f in range(w.at, min(self.frames, w.at + 120)):
            if w.burst and f > w.burst[0] + 3:
                break
            ps = [self.project(self.cam(f), p) for p in w.corners()]
            if min(p[2] for p in ps) < 0.2:
                break
            q = (min(p[0] for p in ps), max(p[0] for p in ps), min(p[1] for p in ps), max(p[1] for p in ps))
            place = place or q
            if (
                q[0] > -0.01
                and q[1] < 1.01
                and q[2] > -0.01
                and q[3] < 1.01
                and q[3] - q[2] > 0.04
                and (w.end is None or f <= w.end + 2)
            ):
                n += 1
        return n, place

    def frame_of(self, w, f):
        """a word's place in the picture on frame f: left, right, top, bottom, nearest, farthest; None when it is
        behind the camera"""
        c, corners = self.cam(f), w.corners()
        ps = [self.project(c, p) for p in corners]
        if max(p[2] for p in ps) < 0.2:
            return None
        # one end has passed the camera: the word reaches as far as the lens, so its edges are cut there
        for i, j in ((0, 2), (1, 3)):
            a, b = ps[i][2], ps[j][2]
            if (a > 0.05) != (b > 0.05):
                k = (0.051 - a) / (b - a)
                ps.append(self.project(c, [q + (r - q) * k for q, r in zip(corners[i], corners[j])]))
        ps = [p for p in ps if p[2] > 0.05]
        return (
            min(p[0] for p in ps),
            max(p[0] for p in ps),
            min(p[1] for p in ps),
            max(p[1] for p in ps),
            min(p[2] for p in ps),
            max(p[2] for p in ps),
        )

    def over(self, v, w, f):
        """the part of w that v hides on frame f"""
        if not v.r or not v.r[0] <= f <= v.r[1]:
            return 0
        a, b = self.frame_of(w, f), self.frame_of(v, f)
        if not a or not b or b[4] > a[4] - 0.05:
            return 0
        return (
            max(0, min(a[1], b[1]) - max(a[0], b[0]))
            * max(0, min(a[3], b[3]) - max(a[2], b[2]))
            / max(1e-6, (a[1] - a[0]) * (a[3] - a[2]))
        )

    def covered(self, w):
        """what stands in front of a word from its own frame to the third: (name, part of the word)"""
        worst = max(((self.over(v, w, f), v.name) for v in self.words if v is not w for f in range(w.at, w.at + 3)), default=(0, None))
        return worst[1], worst[0]

    def scrapes(self):
        """fly-throughs whose camera does not fit through the letter"""
        out = []
        for name, hx, hy, z, room, d, a, b in self.gates:
            f = a
            far = 0
            while f < b + 10:
                e = eye(self.cam(f))
                if z - d - 0.1 < e[2] < z + 0.15:
                    far = max(far, math.hypot(e[0] - hx, e[1] - hy))
                f += 0.1
            if far > room * 0.8:
                out.append("%s: %.2f from the middle of a hole of %.2f" % (name, far, room))
        return out

    def halllight(self, t):
        h = self.hall
        i = max(0, sum(1 for q in h if q[0] <= t) - 1)
        f, base, look, hit = h[i]
        col = LOOKS[look][3]
        if i and t < f + 3:
            k = (t - f) / 3
            p = h[i - 1]
            base = p[1] + (base - p[1]) * k
            col = tuple(a + (b - a) * k for a, b in zip(LOOKS[p[2]][3], col))
        last = max([q for q in self.hits if q <= t + 0.01], default=-999)
        add = hit * max(0, 1 - (t - last) / (14 * self.k)) ** 2 if last >= f - 2 else 0
        return tuple(v * (base + add) for v in col)

    def floor_at(self, t):
        return [h for f, h in self.floors if f <= t][-1]

    def on_kicks(self):
        """what happens on the kicks from the first word to where the camera leaves the last one: it comes closer, a word
        lights up, the camera is flying, or nothing"""
        kicks = [f for f in self.kicks if self.stops[0]["words"][0][1] <= f < self.leaves]
        lit = {w.at + d for w in self.words for d in (-1, 0, 1)}
        far = lambda f: math.dist(eye(self.cam(f)), eye(self.cam(f + round(6 * self.k))))
        closer, lights, still, flying, none = [], [], [], [], []
        for f in kicks:
            if f in self.steps:
                closer.append(f)
            elif f in lit:
                lights.append(f)
            elif any(a <= f < b for a, b in self.quiet):
                still.append(f)
            else:
                (flying if far(f) >= 0.12 else none).append(f)
        out = "%d kicks from the first word on: the camera comes closer on %d, a word lights up on %d, " % (
            len(kicks),
            len(closer),
            len(lights),
        )
        out += "the camera is flying on %d" % len(flying)
        if still:
            out += ", it stands still on %d (freeze)" % len(still)
        if none:
            out += ", and it hardly moves on " + " ".join(str(f + self.start) for f in none)
        return out if kicks else ""

    def report(self):
        copy = lambda w: re.search(r" \d$", w.name) and w.name != w.text
        print(
            "%d frames at %g fps, %d words, camera from Z %.0f to %.0f, floors %s"
            % (
                self.frames,
                self.fps,
                sum(not copy(w) for w in self.words),
                self.cam(0)["Z"],
                self.cam(self.frames - 1)["Z"],
                ", ".join("%.4g from frame %d" % (h, max(0, f) + self.start) for f, h in self.floors),
            )
        )
        if any(self.outside):
            print("  a part of the song: %d lines before the start and %d after the end are left out" % self.outside)
        if self.start:
            print("  the frames below are the song's: the composition's frame 0 is frame %d" % self.start)
        bad = 0
        ats = sorted({w.at for w in self.words})
        soon = {a: b - a for a, b in zip(ats, ats[1:])}
        for w in sorted(self.words, key=lambda w: w.at):
            if copy(w):
                continue
            n, p = self.read_frames(w)
            flag = ""
            if p is None:
                flag = "NOT THERE on its own frame"
            elif p[0] < -0.01 or p[1] > 1.01 or p[2] < -0.01 or p[3] > 1.01:
                flag = "CUT by the edge on its own frame"
            elif n < min(4, soon.get(w.at, 99) - 1):
                flag = "short"
            cov = self.covered(w)
            if cov[1] > 0.3:
                flag += " %d%% behind %s" % (100 * cov[1], cov[0])
            bad += bool(flag)
            print(
                "  %-12s frame %4d  %s  readable %3d frames%s  %s"
                % (
                    w.name,
                    w.at + self.start,
                    "x %.2f-%.2f y %.2f-%.2f" % p if p else "-",
                    n,
                    self.ways.get((w.text, w.at), "") if w.big else "",
                    flag,
                )
            )
        kicks = self.on_kicks()
        if kicks:
            print("  " + kicks)
        for t in ["the camera touches a letter while it flies through " + t for t in self.scrapes()] + self.notes:
            print("  " + t)
            bad += 1
        print("%d things to look at" % bad if bad else "every word is whole in the picture on its own frame")
        return bad


# ------------------------------------------------------------------------------------------------ the Fusion composition
num = lambda v: "%.6g" % v
g5 = lambda v: "%.5g" % v if not isinstance(v, str) else v


def lit(v):
    return '"%s"' % v.replace("\\", "\\\\").replace('"', '\\"').replace("\n", "\\n") if isinstance(v, str) else num(v)


# The plugins' pages as tabs in the Inspector, under the logo. A node added by hand gets them from Fusion, a pasted one has to
# bring them, or it shows a Page menu instead. (Without a label above them, Fusion puts the tabs last.)
PAGES = {
    P3: ("Text", "In", "Out", "Effects", "Material", "Camera", "Light", "Textures"),
    P2: ("Text", "Shading", "In", "Out", "Motion Blur", "Effects"),
}
LOGO = (
    "iVBORw0KGgoAAAANSUhEUgAAAlgAAADICAMAAAADQW+EAAADAFBMVEUeHh7///+//wAv/ir8c/wSIBL9Mf0eEx5WVlbb+9shjiGQjJAQEBD4BPhE/EFC"
    "Gjys9qwwMC+4JQIX+BcfVx8cxhwlHyTICcgeMR5rFmv25Pb5rPmWEZZm/GYeHh4YHRkAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
    "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
    "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
    "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
    "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
    "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
    "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
    "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
    "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAADhKd/dAAALoUlEQVR42u2dC3PiuBJGzYDjQB4wG3B4Tfn//8srmcTYUkuWiOzxXJ9TtVu1CxgHfW61Wt2t"
    "LAMAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAGJKieH19zfNqsMvfrs8PPTNZHTebl5eX"
    "62k7iLSK5vrlYNKFNJTl7Z9EslruForz5em6zQeQ7eH9dv3V27VEWZOetW4kmbuK/cef9eLG+entlFpZ+vqL5vqfW+bDKWqqyI/7/fPzS83z6bRV/6d/"
    "pI6liTzuilVqZRWb9vWVclHW5FRVKVflz269bo3TZfV5PfVp67Bcd7i8Xav7PPXx3rrgYqFGvhrIXtV3/PbJbDgtWR037386EriLy+8VHz+W3c91hLX5"
    "2DlfTMHB+HLlZ2GypiOrbH/4s1u4OCu75ZaWT1jaYBkXS2qyTIOlTdYbJmtKslovfNQLrvwBYW3MgU/rZVkGcQAvDh5+6g/vfll9Wa1TVT0gLHPg086F"
    "5kzIXDih4OVytwjh4ljLe4V1EIT1OaiwLghrIubqz3oRxlmeZSZmsRDWJHRl+0A+VpIoIoWVdKrCx5oo9rj0TIdv16yKEZa1alskDWHK12dV+Lc5LON0"
    "VXtIprL8cazDx9oIB3wm/ROEL8dg/Xu6uikrRlimSUm8WyhcH4P1L+pKcL69wjK9uOTBAMPLwsOagt/+iK5sbfiF1f2eVeINHdNPRFf/rq6s0esRViui"
    "obJaBhj3+/UvZM1MIH4VFWfo+t9dP6ZPWHrLSGVN7C6fejN7kBhvc/0M/+ovY2azxDrwMcLSuRMq8yYotevR3Ixhrw/BI3HwTITny+WyU6zDJsMAYQET"
    "oUrtO23LIquqeoKRxdVJp0NYkLnCio0pUuUOVf6VxaDmFleaVntlOJSwyta/p5G3rcoAqopnJn5FWFfRmH73h7hJ3fLf+4RVGXRuxfFCcS/p6C3ocF+/"
    "isGftZ2rYoBnzVaZ84oqsxjPvU5eqKTiqrXXZPmFdTz+7rJt2aD2i/cKjLqkY3Mr6HjRBR0+p9y6fnMd6xUf7lo3oxbgXKdqq3tCW4EGy1U6VYgR+paX"
    "5RWW0vC5Q8vv156e/YIOTry3fDtvzn33Et3rq9s+B/PkqMGQawF0rvaWNWiQh6V+2t95GZr01F4Y9gnLaeq6S4hbDKPINgfHOFZBq5C2sCICKvIWY6Gz"
    "a3eLMLcBgyUtCbW9qkpXANKqiGjHshIJqx7bciPnHbpy7ocVVlNj7ZYWcuqJYeksqTIqHbAZilTCUh/zDKTOuc/HFZb+s9c9GbUsEv32Rw93GZUBfB/B"
    "VMJaPD29+wZSSjIcUFjKXPVmf1xoFuE3P33Zd9Ls2cgnmbDOi3VfNYc5jMMJy7EaDlzxMBOGZt/dxKOWT5fLV2OH59M2rY+1eGAYBxOWunDQZirNItpb"
    "e4v4iizdKuR5q+M937HLJko4nrBuS4wxhBWqq9Q5/P9na8KA9DgVJnx1BKhHFJbV82MgYRURyR9nkqFd0VE9Wj8zgaMJy04iHMZixXyWBjeeEtL8XxGW"
    "YV2HEZY3qSigCiCbaQnFOm2J57jCMiQwhLCi74tMe3k/54dOwsjC6qw0BhFWfHYtbpYw0j91scYWVsc+pBJW+zd4oMyEKlkp7v7T9i9DCEvHy3adrpVy"
    "NDeVsFomR9yZqDNrrzofS06qxWQJg/lT3zO9sNT27kklSNW50X6T5ReWmDazXvcYQclg6cKyQsdbXnMx3wGTJQsrn5Kw6urAOvpaJ0PtfF6WT1iORD9h"
    "p8aoDZG2Uk9Vc9f+LXmENVVhdfNYxffcR9EnLDE1WZogfS0BpB2vB2PMCOuvCsscIf8o+oUVtlFqtDmRwzFlzz2lbqKDsBILy24aIpiQ+1wYKSzJf+oG"
    "zsXFjfX7CNeZ+1w4ceddevAFK9O03I4Tlpgx1N3Xtt+i9gLtHRvrb579XFiIcaxsKsKShkdnGricnihhufy13GuLRIMuvq0iQJq05X5CYckat03W6hFh"
    "CQIV3m65WI5sePNas3ey5C2diewVym3Z7Pc1ViRCWGIqjPVuK1vNJRhBgDPPcTik7jOcUFgOiVsXabz3GIslBxryHkvkWNrYc+HsvfdN6pb+CYXlmpRN"
    "TTRmJFxYcqDhGpFD37MOmL33LgYAQx+2clBhOf0UUxTNnnGMEHYBGXrh19sjrP7qr6COs02bDjNBeXhhFT8WliPQUPaXkz0hrMcz/QKSa4+Hw1dxTt1w"
    "paw7sFRjCWvzQ2FJgQaxvgZhpW0J0muy2k/8uS4Cu7xcr7cJdPoWyxHAiqysRlgPtG7o9bKEJdX3E59UWGWW3nkPCzQgrASFhevIykJxKvlWQdpwQxV2"
    "rkmMsI5ig4BrqF6Cww1zF5aYyeafDGUtXvP0AdJTaIA0Io4l9GBwbsC4Q2Z90QuSSN1pUNH9aVILS45G2k/CKiLyLj1HF/f+y4c168qxNft9n2WWzb57"
    "wzpGWaKJuzvaKTeh5cfenUrQL6zAAFbAvmSfEZ37XqEzJVifcyP1XpOrVpJ39HOaLCEG1eivV1iuQEMV7CeIc6GtP7Le3QUs4lE0jjZRET1IoxL97AZw"
    "ha9grU9YIZkyfQ+dlUAanPCDyWq1qOu0kVVRUEc77tCuybHCqgVbBh/73CMsR5M5rwSseVeYOMuD/SbDFVNNeYqKHll3aanGmkW9baP+nUsdgy1XNW3O"
    "u+6ulvf0bA7NeS9cgYZSwrdJ320lKPx83ZlQlRft9/vf29lpy1GU+VWZuXo5PT//dhZnmsOXuEqn7q5WNQMkVGu1VN1jsWRdvUrkeeVpXtgWu6j1p66h"
    "3Cx/af77bzuzJK3I0+u98dTkBauXm9W8Wcyddxr2Cku0y+qxEfneoBLVWCfG35RX3I9HdG1GqR/3pqubtJgMH2yCMUCJ/WVVb3erQwj76uE9worrweCJ"
    "YHyfXaXOOlEnV4mnCxml1O+/frWUVc1+Y+extj1jNwVpuzMeYUUa5dbfJK+Z6413Rz+JTk+R/d1ezVFZPzhi1dgPGVtY/lZWD7Yx8i4Iop60Y1dXWlkl"
    "MYdAB+tvtjHqxhMGEFa8m9B2ObsT4SwnwwcdeCusM66wujlbgwgrtvNaN5J/MAyWVhbp7w90xB5ZWEZ740GEFXlj3dDZhyCskgh8vK7GFVbvVmAKYcUt"
    "KDsZR6brPk9h1eOyjvQmrIjfmMLq70WTRFgxyuouZRBWzIkx3nOSxhSWlY44lLDClaV/EuPXQFj1/sRmGfpsnuXt2/GEZX//YMIKVZadinr4mL3z/j02"
    "gUbLdfDjaMKS6iQGE1bY0kb3kLRWRHMPN7SM1qHf01JZB45TH1OmJp+d296ObLHhhJWJm4IBh8odlhis+258z2+ot8qyfIRuMy/LnXMazqpsTGFlRel3"
    "E+TjhO0tnTnnwquj48XN1a9dMtUeO8tHaWN0Es1EnSaWD3nYuCu13X2WsPO08a6yZjsR3qWlzZY9E50vq+tpW+URByC2d4l9bYFEVbyWlsS1uXScGD+w"
    "sHSSjMrcWYvP2tZ1HrSSYytthpPBdDeG/WbT7ODXp6kqUTVNGlyozxi5TS2P1n6xL+dFS1ydHFDfhLoFrevMeQdH8/r3vCrrm73cP2f+KvU5BmvzWSs9"
    "P4r2WpezzMbytZTJ81vjfX2cqv7PKrwPzT0b0/dif2qCShe/3cV2q+4h996Cef37u61v9uL5FnU3SlxKfLvd7bHZFnnea//V+QVlkXHeXIem3X4oZdbX"
    "RUt4sSevOPIWpC8vEz5wWnpVfW5xXoV9BB1NZquSGipAWICwAGEhLEBYgLAAYQEgLEBYgLAAEBYgLEBYAAgLEBYgLACEBdNBtRZ+7rDdUnoAaeo3TPhR"
    "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAABG5n9rM7XAoHnfuwAAAABJRU5ErkJggg=="
)


def page_tabs(kind):
    shown = 'ICS_ControlPage = "Controls", ICD_Width = 1, INP_External = false,'
    return (
        """UserControls = ordered() {
	ClipizoLogo = {
		LINKS_Name = "<center><img width='300' src='data:image/png;base64,%s'></center>",
		LINKID_DataType = "Number", INPID_InputControl = "LabelControl", LBLC_MultiLine = true, LBLC_DropDownButton = false,
		%s INP_Passive = true, IC_NoLabel = true, IC_NoReset = true, LINKID_AddBeforeID = "inspector_page",
	},
	inspector_page = {
%s
		LINKS_Name = "Page", LINKID_DataType = "Number", INPID_InputControl = "MultiButtonControl",
		%s INP_DoNotifyChanged = true, IC_NoLabel = true, IC_NoReset = true, IC_Visible = true,
		MBTNC_Type = "MX", MBTNC_Style = "TabButton", MBTNC_ForceButtons = false, MBTNC_ShowBasicButton = true,
		MBTNC_ShowName = true, MBTNC_StretchToFit = true, MBTNC_ButtonHeight = 28, LINKID_AddAfterID = "ClipizoLogo",
	},
	PagesEnd = {
		INPID_InputControl = "SeparatorControl", LINKID_DataType = "Number",
		%s INP_Passive = true, LINKID_AddAfterID = "inspector_page",
	},
},"""
        % (LOGO, shown, "\n".join('\t\t{ MBTNC_AddButton = "%s", MBTNCD_ButtonWidth = 0.25 },' % page for page in PAGES[kind]), shown, shown)
    )


class Comp:
    def __init__(self):
        self.t = []
        self.n = 0

    def spline(self, name, keys, straight=False):
        s = Smooth(keys)
        n = len(s.x)
        out = []
        for i, (f, v) in enumerate(zip(s.x, s.y)):
            p = [num(v)]
            if straight or n == 1:
                p.append("Flags = { Linear = true, }")
            else:
                if i < n - 1:
                    h = (s.x[i + 1] - f) / 3
                    p.append("RH = { %s, %s }" % (num(f + h), num(v + s.m[i] * h)))
                if i:
                    h = (f - s.x[i - 1]) / 3
                    p.append("LH = { %s, %s }" % (num(f - h), num(v - s.m[i] * h)))
            out.append("\t\t\t\t[%s] = { %s, }," % (num(f), ", ".join(p)))
        self.t.append("\t\t%s = BezierSpline {\n\t\t\tKeyFrames = {\n%s\n\t\t\t},\n\t\t}," % (name, "\n".join(out)))

    def node(self, name, kind, inputs, pos, region=None, controls=None):
        L = ["\t\t%s = %s {" % (name, kind), "\t\t\tNameSet = true,"]
        self.n += 1
        if region:
            L.append("\t\t\tEnabledRegion = TimeRegion { { Start = %d, End = %d } }," % region)
        L.append("\t\t\tInputs = {")
        for k, v in inputs.items():
            tag = v[0] if isinstance(v, tuple) and v and isinstance(v[0], str) else ""
            if tag == "from":
                L.append('\t\t\t\t%s = Input { SourceOp = "%s", Source = "%s", },' % (k, v[1], v[2]))
            elif tag == "expr":
                L.append('\t\t\t\t%s = Input { Value = %s, Expression = "%s", },' % (k, num(v[2]), v[1]))
            elif tag == "id":
                L.append('\t\t\t\t%s = Input { Value = FuID { "%s" }, },' % (k, v[1]))
            elif tag == "raw":
                L.append("\t\t\t\t%s = Input { %s, }," % (k, v[1]))
            elif k in COLOURS:
                L += [
                    "\t\t\t\t%s%s = Input { Value = %s, }," % (k, c, num(q))
                    for c, q in zip(("Red", "Green", "Blue"), v)
                ]
            elif isinstance(v, tuple):
                L.append("\t\t\t\t%s = Input { Value = { %s }, }," % (k, ", ".join(num(q) for q in v)))
            else:
                L.append("\t\t\t\t%s = Input { Value = %s, }," % (k, lit(v)))
        L += ["\t\t\t},", "\t\t\tViewInfo = OperatorInfo { Pos = { %d, %d } }," % pos]
        if controls:
            L.append("\t\t\tUserControls = ordered() {")
            L += [
                '\t\t\t\t%s = { LINKS_Name = "%s", LINKID_DataType = "Number", INPID_InputControl = "SliderControl", INP_Default = %s, INP_MinScale = %s, INP_MaxScale = %s, INP_Integer = false, ICS_ControlPage = "Controls", },'
                % (c, c, num(d), num(lo), num(hi))
                for c, (lo, hi, d) in controls.items()
            ]
            L.append("\t\t\t},")
        elif kind in PAGES:
            L += ["\t\t\t" + line for line in page_tabs(kind).split("\n")]
        L.append("\t\t},")
        self.t.append("\n".join(L))

    def text(self, active):
        return "{\n\tTools = ordered() {\n" + "\n".join(self.t) + '\n\t},\n\tActiveTool = "%s"\n}\n' % active


def fit(fn, a, b, breaks=(), tol=0.03):
    """the fewest keys whose straight lines stay close to fn"""
    ts = list(range(int(a), int(b) + 1))
    v = [fn(t) for t in ts]
    size = max(v) - min(v)
    keep = {0, len(ts) - 1} | {ts.index(int(x)) for x in breaks if a < x < b}
    if size < 1e-6:
        return [(ts[0], v[0])]
    work = list(zip(sorted(keep), sorted(keep)[1:]))
    while work:
        i, j = work.pop()
        if j - i < 2:
            continue
        e, k = max((abs(v[i] + (v[j] - v[i]) * (q - i) / (j - i) - v[q]), q) for q in range(i + 1, j))
        if e > tol * size:
            keep.add(k)
            work += [(i, k), (k, j)]
    return [(ts[i], v[i]) for i in sorted(keep)]


# ............................................................................................ the look of a picture ("world")
def backdrop(F):
    """one colour with a soft pool of light on it, or a wall and a floor that meet where the camera's tilt puts the horizon"""
    w, dark = F.world, (0, 0, 0)
    if len(w.back) == 1:
        x = 0.5 + 0.2 * w.sun[0]
        colours = (0, between(w.wall, (1, 1, 1), 0.08)), (0.45, w.wall), (1, between(w.wall, dark, 0.12))
        way = {"GradientType": ("id", "Radial"), "Start": (x, 0.6), "End": (x + 0.85, 0.6)}
    else:
        colours = (0, w.back[1]), (1, w.wall)
        way = {"GradientType": ("id", "Linear")}
        for n, d in (("Start", -0.15), ("End", 0.08)):
            q = "Point(0.5,%g+%.5g*tan(CAMERA.Tilt*pi/180))" % (0.5 + d, 0.5 / math.tan(math.radians(FOV / 2)))
            way[n] = ("raw", 'Value = { 0.5, %g }, Expression = "%s"' % (0.5 + d, q))
    stops = ", ".join("[%g] = { %s, 1 }" % (t, ", ".join(num(q) for q in v)) for t, v in colours)
    return {
        "Width": F.size[0],
        "Height": F.size[1],
        "UseFrameFormatSettings": 1,
        "Type": ("id", "Gradient"),
        **way,
        "Gradient": ("raw", "Value = Gradient { Colors = { %s } }" % stops),
    }


def painted(w):
    """a row of pillars there"""
    return {
        **MATERIALS["matte"],
        "FaceColor": w.pillars,
        "SideColor": w.pillars,
        **{"FillColor" + n: q for n, q in zip(("Red", "Green", "Blue"), w.key)},
        "T3AmbientIntensity": 0.72,
        "T3FillAngle": math.copysign(60, w.sun[0]),
        "T3FillIntensity": ("expr", "0.2+HALL_LIGHTS.Level", 0.3),
    }


def below(w):
    """where a word's reflection stands"""
    d, a = w.metal["ExtrusionDepth"], math.radians(w.turn)
    y = 2 * w.floor - w.pos[1]
    return (
        w.pos[0] - d * math.sin(a),
        y if not w.fall else "%s-(%s)" % (g5(2 * w.floor), w.fall),
        w.pos[2] - d * math.cos(a),
    )


def headline(F, view):
    """the title as one of the picture's words, alone in the room, in as many lines as make it biggest. A camera of its own
    goes slowly round it"""
    font, u, (x, y, z) = F.big_font, F.title["until"], F.world.sun
    parts, cap = str(F.title["text"]).split(), 2 * LETTERS[font]["H"][4]
    n = range(1, len(parts))
    cuts = [()] + [(i,) for i in n] + [(i, j) for i in n for j in n if i < j]
    # (two spaces: thick letters with deep sides would close up a single one)
    rows = [["  ".join(parts[a:b]) for a, b in zip((0,) + q, q + (None,))] for q in cuts]
    wide = lambda q: max(shape(t, font)[1] - shape(t, font)[0] for t in q)
    high = lambda q: cap * (1.24 * len(q) - 0.24)
    size = lambda q: min(0.68 * F.wide(5) / wide(q), 0.5 * F.wide(5) / F.aspect / high(q)) * F.title.get("size", 1)
    best = max(rows, key=size)
    metal = {k: v * size(best) for k, v in (("ExtrusionDepth", 0.36), ("BevelDepth", 0.012), ("BevelWidth", 0.011))}
    w = Word(best[0], min(20, u // 3), font, size(best), (0, 0, 0), metal=metal, show=1, end=u - 8, last=u)
    w.id, w.text, w.r, w.r2 = "Title", "\n".join(best), (0, u), (0, u)
    w.floor = -high(best) / 2 * w.size
    w.away = lambda f: 5
    w.put = lambda p, up=1: {
        **{"Position" + k: v for k, v in zip("XYZ", p)},
        "LineSpacing": 1.24 * cap / 0.826,
        "T3KeyAngle": math.degrees(math.atan2(x, z)),
        "T3KeyHeight": math.degrees(math.asin(y)) * up,
    }
    w.view = {
        **view,
        "T3CamOrbit": ("expr", "%d*(1-0.7*time/%d)" % (math.copysign(15, x), u), 0),
        "T3CamTilt": 3,
        "T3CamDistance": ("expr", "5.2-0.3*time/%d" % u, 5),
    }
    return w


def picture(F, c, angle, layer, at, far, see, chain, px):
    """the words, their shadows and the title there. A word waits in the room's own colour, like a relief in the wall, and
    takes the letters' colour on its frame. What is dark in the hall is not there at all: it comes out of a haze and goes
    back into it"""
    world, end, K = F.world, F.frames - 1, F.k
    wall, shiny = world.ground == "wall", world.material["T3EnvIntensity"] > 0
    clip = lambda v: max(0, min(1, v))
    rgbs = ("Red", "Green", "Blue")

    def put(p, up=1):
        """a word's place, and the key light's angles for it. The plug-in hangs that light 12 units from the point the camera
        looks at, so it would fly along: like this it keeps its direction in the room, and every shadow its place"""
        x, y, z = ("(%s-CAMERA.%s%+.4g)" % (g5(v), k, 12 * s) for v, k, s in zip(p, "XYZ", (world.sun[0], world.sun[1] * up, world.sun[2])))
        return {
            **at(p),
            "T3KeyAngle": ("expr", "atan2(%s,%s)*180/pi" % (x, z), 0),
            "T3KeyHeight": ("expr", "atan2(%s,sqrt(%s^2+%s^2))*180/pi" % (y, x, z), 0),
        }

    for w in F.words:
        w.put, w.view = put, see
        w.away = lambda f, w=w: depth(F.cam(f), w.pos)
    words = sorted((w for w in F.words if w.r), key=lambda w: w.pos[2]) + ([headline(F, see)] if F.title else [])
    for w in words:
        w.place = (w.pos[0], w.fall or w.pos[1], w.pos[2])
        full = LOOKS[w.look][2] if w.fill is None else w.fill
        w.lit = [(f, max(0, (v / full - w.dim) / (1 - w.dim))) for f, v in w.lights()["Fill"]]
        first = max(0, w.show)
        w.here = [(first, 0), (first + max(1, min(round(14 * K), w.at - 3 - first)), 1)]
        gone = [f for f in (None if w.rest else w.end, w.off) if f is not None]
        if gone:
            z = min(min(gone) + 6, w.last if w.last is not None else end)
            f = min(*gone, z - 2)
            w.here = [q for q in w.here if q[0] < f] + [(f, 1), (z, 0)]
        w.near = w.away(w.at)  # how far away it is on its own frame
        w.haze = lambda f, w=w: clip((w.near + 7 - w.away(f)) / 5.5) * line(w.here, f)
        fam, style = w.font.rsplit(" ", 1)
        w.base = {
            **BASE,
            "ExtrusionDepth": w.metal["ExtrusionDepth"],
            **{"Bevel" + k: w.metal["Bevel" + k] * (1.6 if shiny else 1) for k in ("Depth", "Width")},
            "Text": w.text,
            "Font": fam,
            "Style": style,
            "Size": w.size,
            "DepthSize": "%g" % w.size,
            "RotationY": w.turn,
            "T3KeySpread": 70,
            "T3KeyFalloff": 20,
            "T3Shadows": 1,
            "T3ShadowSoftness": world.soft,
            "T3Strips": 0,
            **(burst(w) if w.burst else {}),
        }

    # the light on the letters: from everywhere, from the lamp's side, and a little that the floor throws back. The key light
    # alone wouldn't do: it is a cone, and a word far away or high up stands outside it
    lamp = 1 - world.around - 0.08 * shiny
    light = {
        **world.material,
        "KeyColor": world.key,
        "T3KeyIntensity": 0.6 * lamp / world.sun[2],
        "FillColor": world.key,
        "T3FillIntensity": 0.53 * lamp,
        "T3FillAngle": math.degrees(math.atan2(world.sun[0], world.sun[2])),
        "UnderColor": between((1, 1, 1), world.wall, 0.6),
        "T3UnderIntensity": 0.12,
        "T3AmbientIntensity": world.around,
        "T3ShadowDarkness": 0.8,
        "EnvironmentTop": between(world.wall, (1, 1, 1), 0.7),
        "EnvironmentBottom": between(world.wall, (0, 0, 0), 0.5 + 0.35 * world.material["T3Metal"]),
        "T3Strips": 1 if shiny else 0,
        "T3StripCount": 6,
        "T3StripWidth": 1.6,
    }
    # (a warm light tints the letters, and the colours were measured with that light on them)
    dye = lambda q: [u / (world.around + (1 - world.around) * v) for u, v in zip(q, world.key)]
    for w in words:
        face, w.li = world.paint(w.look) if w.big else world.face, {}
        for n, q in (("Face", face), ("Side", world.side or tuple(u * v for u, v in zip(face, world.tint)))):
            for k, a, b in zip(rgbs, dye(world.wait), dye(q)):
                # (a little too bright on its frame, as the hall's light)
                c.spline(w.id + "_" + n + k, [(f, clip(a + (b * max(1, 0.6 + 0.4 * v) - a) * min(1, v))) for f, v in w.lit], True)
                w.li[n + "Color" + k] = ("from", w.id + "_" + n + k, "Value")
        for k in ("T3Metal", "T3Coat", "T3EnvIntensity"):  # a word that waits is matt
            if world.material[k]:
                c.spline(w.id + "_" + k[2:], [(f, world.material[k] * max(0.1, clip(v))) for f, v in w.lit], True)
                w.li[k] = ("from", w.id + "_" + k[2:], "Value")
        if world.material["T3Metal"]:  # metal shows only what it mirrors: a big soft light that runs over the letters
            w.li["T3FillIntensity"], w.li["T3FillAngle"] = 0.4, w.angle
            if w.shine:
                c.spline(w.id + "_Shine", [(f, angle(w, f, x)) for f, x in w.shine])
                w.li["T3FillAngle"] = ("from", w.id + "_Shine", "Value")

    def merge(name, back, front, x, y, region, **more):
        c.node(name, "Merge", {"Background": ("from", back, "Output"), "Foreground": ("from", front, "Output"), "PerformDepthMerge": 0, **more}, (x, y), region)
        return name

    def shadow(w):
        """a word in white with its shadow, on white: (the frames, the node). Nothing when it casts none"""
        gap = 0.38 * (w.box[3] - w.box[2])
        # on a wall it goes as the camera leaves: flying through it, the whole picture would turn dark for a moment
        near = lambda f: clip((w.away(f) / w.near - 0.3) / 0.32) if wall else 1
        r = (w.r[0], min(end, w.r[1] + 2))
        keys = fit(lambda f: world.dark * w.haze(f) * near(f) * (0.4 + 0.6 * min(1, line(w.lit, f))), *r, [f for f, _ in w.lit + w.here])
        if not (wall or w.reflect) or max(v for _, v in keys) < 0.004:
            return None
        c.spline(w.id + "_Dark", keys, True)
        plane = {"T3WallMode": 1, "T3WallDistance": gap}
        if not wall:  # how high it hangs over the floor
            foot = LETTERS[w.font]["H"][3] * w.size - w.floor
            high = w.pos[1] + foot if w.id != "Title" else 0
            plane = {"T3FloorMode": 1, "T3FloorGap": ("expr", "%s%+.5g" % (w.fall, foot), 0) if w.fall else high}
        px[0] += 110
        c.node(
            w.id + "_shadow",
            P3,
            {
                **w.base,
                **MATERIALS["matte"],
                **{"T3%sIntensity" % k: 0 for k in ("Key", "Fill", "Ambient")},
                "FaceColor": (1, 1, 1),
                "SideColor": (1, 1, 1),
                "T3Emission": 1,
                "T3ShadowDarkness": ("from", w.id + "_Dark", "Value"),
                **plane,
                **w.put(w.place),
                **w.view,
                "Source": ("from", "ROOM_WHITE", "Output"),
            },
            (px[0], 165),
            r,
        )
        return r, w.id + "_shadow"

    def letters(w, name=""):
        """the word, or the same upside down under the floor"""
        r, p = (w.r2, below(w)) if name else (w.r, w.place)
        if not r:
            return
        much = lambda f: w.haze(f) * (0.26 if name else 1) * (line([(w.gone[0], 1), (w.gone[1], 0)], f) if name and w.gone else 1)
        keys, blend = fit(much, *r, [f for f, _ in w.here + [(q, 0) for q in w.gone or ()]]), 1
        if min(v for _, v in keys) < 1:
            c.spline(w.id + name + "_Haze", keys, True)
            blend = ("from", w.id + name + "_Haze", "Value")
        layer(
            w.id + name,
            {**w.base, **light, **w.put(p, -1 if name else 1), **w.li, **({"RotationX": 180} if name else {})},
            r,
            focus=far(p) if w.view is see else None,
            soft=2.2 if name else 0,
            blend=blend,
            view=w.view,
        )

    # line after line, the farthest first: its shadows, its reflection, its letters
    lines = []
    for w in words:
        if not lines or w.pos[2] - lines[-1][-1].pos[2] > 2:
            lines.append([])
        lines[-1].append(w)
    if world.ground != "none":
        c.node("ROOM_WHITE", "Background", {"Width": F.size[0], "Height": F.size[1], "UseFrameFormatSettings": 1, **{"TopLeft" + n: 1 for n in rgbs}}, (0, 198))
    for ws in lines:
        # all shadows of a line on one white picture that only gets darker: where two of them meet, nothing adds up. What is
        # behind takes that picture
        cast = [q for q in map(shadow, ws) if q] if world.ground != "none" else []
        last = "ROOM_WHITE"
        for r, name in cast:
            last = merge(name + "_over", last, name, px[0], 198, r, ApplyMode=("id", "Darken"))
        if cast:
            r = min(q[0][0] for q in cast), max(q[0][1] for q in cast)
            chain.append(merge(ws[0].id + "_shadows", chain[-1], last, px[0], 99, r, ApplyMode=("id", "Multiply")))
        for name in ("_mirror", "") if world.ground == "mirror" else ("",):
            for w in ws:
                letters(w, name)
    if not F.outside[1]:  # at the end of the film the light goes out
        c.spline("ROOM_LIGHTGain", [(0, 1), (end - round(10 * K), 1), (end, 0)], True)
        px[0] += 110
        c.node("ROOM_LIGHT", "BrightnessContrast", {"Input": ("from", chain[-1], "Output"), "Gain": ("from", "ROOM_LIGHTGain", "Value")}, (px[0], 99))
        chain.append("ROOM_LIGHT")


def burst(w):
    """the letters fly apart"""
    return {
        "T3OutExplodeOn": 1,
        "T3OutExplodeStart": w.burst[0],
        "T3OutExplodeEnd": w.burst[1],
        "T3OutExplodeStagger": 0,
        "T3OutExplodeTo": 4.2,
        "T3OutExplodeVariance": 0.5,
        "T3OutExplodeSpinX": 150,
        "T3OutExplodeSpinY": 120,
        "T3OutExplodeSpinZ": 90,
        "T3OutExplodeEase": 2,
    }


def write(F, path):
    c = Comp()
    # Fusion takes "Room" and "ROOM" for one name, and Text or Point for functions of its expressions: a word's node has
    # an upper-case name, and what belongs to it that name, an underscore and more
    used = {"CAMERA", "ROOM", "GRAIN", "TITLE", "FILM", "MEDIAOUT1", "MEDIAIN1"}
    end = F.frames - 1
    W, H = F.size
    sp = F.spec

    def safe(text):
        n = re.sub(r"[^A-Za-z0-9]", "", unicodedata.normalize("NFD", text)) or "Word"
        n = ("N" + n if n[0].isdigit() else n).upper()
        k, i = n, 1
        while k in used:
            i += 1
            k = "%s_%d" % (n, i)
        used.add(k)
        return k

    # the camera: seven curves, the blur samples it needs, and its own direction for the focus
    for n in F.CAMS:
        c.spline("CAMERA" + n, F.keys[n])

    def need(f):
        a, b = F.cam(f - 0.25), F.cam(f + 0.25)
        most = 0
        for w in F.words:
            if not (w.show <= f <= (w.r or (0, -1))[1]):
                continue
            if w.burst and w.burst[0] <= f <= w.burst[1]:  # its letters fly past the camera, faster than the word itself
                near = max(1.0, math.dist(eye(a), w.pos) - 2.5)
                most = max(most, (math.dist(eye(a), eye(b)) + 0.1) / near * H / 2 / math.tan(math.radians(FOV / 2)))
            if not F.seen(w, f, 0):
                continue
            high = [up(w.at, t, F.k) if w.fall else 0 for t in (f - 0.25, f + 0.25)]
            for q in w.corners():
                u, v = (F.project(c, (q[0], q[1] + h, q[2])) for c, h in zip((a, b), high))
                if u[2] > 0.8 and v[2] > 0.8 and -0.2 < u[0] < 1.2 and -0.2 < u[1] < 1.2:
                    most = max(most, math.hypot((u[0] - v[0]) * W, (u[1] - v[1]) * H))
        return max(8, min(int(sp.get("blur_samples", 40)), math.ceil(most / 3 * 1920 / max(W, H))))

    raw = [need(f) for f in range(end + 1)]
    near = [max(raw[max(0, i - 1) : i + 2]) for i in range(len(raw))]
    ks = {0: near[0], end: near[-1]}
    for i in range(1, len(near)):
        if near[i] != near[i - 1]:
            ks[i - 1] = near[i - 1]
            ks[i] = near[i]
    c.spline("CAMERASamples", sorted(ks.items()), True)
    c.node(
        "CAMERA",
        "Transform",
        {
            **{n: ("from", "CAMERA" + n, "Value") for n in F.CAMS + ("Samples",)},
            "NX": ("expr", "sin(Orbit*pi/180)*cos(Tilt*pi/180)", 0),
            "NY": ("expr", "sin(Tilt*pi/180)", 0),
            "NZ": ("expr", "cos(Orbit*pi/180)*cos(Tilt*pi/180)", 1),
        },
        (0, -165),
        controls={
            "X": (-20, 20, 0),
            "Y": (-10, 20, 0),
            "Z": (-200, 60, 0),
            "Orbit": (-90, 90, 0),
            "Tilt": (-45, 45, 0),
            "Distance": (0, 20, 5),
            "Focus": (0, 20, 5),
            "Samples": (1, 64, 16),
            "NX": (-1, 1, 0),
            "NY": (-1, 1, 0),
            "NZ": (-1, 1, 1),
        },
    )
    see = {
        "T3CamOrbit": ("expr", "CAMERA.Orbit", 0),
        "T3CamTilt": ("expr", "CAMERA.Tilt", 0),
        "T3CamDistance": ("expr", "CAMERA.Distance", 5),
        "T3CamFov": FOV,
        "ofxMotionBlur": 1,
        "ofxShutterAngle": 180,
        "BlurQuality": ("expr", "CAMERA.Samples", 16),
    }
    at = lambda p: {"Position" + k: ("expr", "%s-CAMERA.%s" % (g5(v), k), 0) for k, v in zip("XYZ", p)}
    far = lambda p: "CAMERA.Distance-((%s-CAMERA.X)*CAMERA.NX+(%s-CAMERA.Y)*CAMERA.NY+(%s-CAMERA.Z)*CAMERA.NZ)" % tuple(
        g5(v) for v in p
    )
    chain, px = [], [0]

    def layer(name, inputs, region, focus=None, soft=0, add=False, blend=1, view=see):
        px[0] += 110
        x = px[0]
        c.node(name, P3, {**inputs, **view}, (x, 0), region)
        src = name
        if focus or soft:
            ex = ("%g+" % soft if soft else "") + (
                "min(60,37.4*abs(1/max(%s,0.12)-1/CAMERA.Focus))" % focus if focus else "0"
            )
            c.node(
                name + "_focus",
                "Defocus",
                {
                    "Input": ("from", name, "Output"),
                    "Filter": ("id", "Lens"),
                    "XDefocusSize": ("expr", ex, 0),
                    "BloomLevel": 0,
                },
                (x, 33),
                region,
            )
            src = name + "_focus"
        i = {"Background": ("from", chain[-1], "Output"), "Foreground": ("from", src, "Output"), "PerformDepthMerge": 0}
        if add:
            i["Gain"] = 0
        if blend != 1:
            i["Blend"] = blend
        c.node(name + "_over", "Merge", i, (x, 99), region)
        chain.append(name + "_over")

    # the dark room
    tint = {
        "fire": (0.012, 0.008, 0.0065),
        "gold": (0.012, 0.0095, 0.006),
        "dim": (0.011, 0.008, 0.006),
        "ice": (0.0045, 0.007, 0.012),
        "steel": (0.0085, 0.009, 0.0105),
    }
    room = [(0, (0.0035, 0.0036, 0.004))]
    for f, lv, look, hit in F.hall:
        q = tint.get(look, tint["steel"]) if lv + hit > 0.1 else (0.0045, 0.0046, 0.0052)
        room += [(max(1, f - 3), room[-1][1]), (max(2, f + 5), q)]
    for i, n in enumerate(("Red", "Green", "Blue") if not F.world else ()):
        c.spline("Room" + n, [(f, q[i]) for f, q in room], True)
    c.node(
        "Room",
        "Background",
        backdrop(F) if F.world else {
            "Width": W,
            "Height": H,
            "UseFrameFormatSettings": 1,
            **{"TopLeft" + n: ("from", "Room" + n, "Value") for n in ("Red", "Green", "Blue")},
        },
        (0, 99),
    )
    chain.append("Room")
    # the hall: two rows of round metal pillars that light up on the drums. Each row is one text of dots, lying flat
    # and pulled up
    if F.world.pillars if F.world else sp.get("hall", True):
        hits = [q for q in F.hits if 0 <= q <= end]
        c.spline("HALL_LIGHTSLevel", fit(lambda t: max(F.halllight(t)), 0, end, hits + [q - 1 for q in hits]), True)
        for i, n in enumerate(("Red", "Green", "Blue")):
            ks = []
            for f, lv, look, hit in F.hall:
                v = LOOKS[look][3][i]
                ks += [(max(0, f), ks[-1][1] if ks else v), (max(0, f) + 3, v)]
            c.spline("HALL_LIGHTS" + n, ks, True)
        c.node(
            "HALL_LIGHTS",
            "Transform",
            {n: ("from", "HALL_LIGHTS" + n, "Value") for n in ("Level", "Red", "Green", "Blue")},
            (110, -165),
            controls={"Level": (0, 1, 0), "Red": (0, 1, 1), "Green": (0, 1, 1), "Blue": (0, 1, 1)},
        )
        # 15 pillars a side: farther ones stand so close together in the picture that they shimmer as a wavy pattern
        n, step, thick, side_x, high = 15, 4.8, 3.4, 5.8, 70.0
        dot = LETTERS["Inter Black"]["."]
        space = LETTERS["Inter Black"][" "][0]
        lift = (dot[3] + dot[4]) / 2 * thick
        row = "%g*floor(CAMERA.Z/%g)+%g" % (step, step, 12 - (n - 1) * step / 2)
        ups = [(f, h) for f, h in F.floors[1:]]

        def ground(extra):
            s = g5(F.floors[-1][1] + extra)
            for (f, h), (f0, h0) in reversed(list(zip(F.floors[1:], F.floors))):
                s = "iif(time<%d,%s,%s)" % (f, g5(h0 + extra), s)
            return s

        for kind in ("Mirrored", "Pillars") if not F.world or F.world.ground == "mirror" else ("Pillars",):
            for side in (-1, 1):
                layer(
                    kind + ("Left" if side < 0 else "Right"),
                    {
                        **BASE,
                        **STEEL,
                        "FaceColor": (0.5, 0.5, 0.52),
                        "SideColor": (0.5, 0.5, 0.52),
                        "EnvironmentTop": (0.12, 0.125, 0.135),
                        "ExtrusionDepth": high,
                        "BevelDepth": 0,
                        "BevelWidth": 0,
                        "T3Roughness": 0.34,
                        "T3KeyIntensity": 0,
                        "T3AmbientIntensity": 0,
                        "T3Specular": 0.5,
                        "T3Shadows": 0,
                        "T3FloorMode": 0,
                        "T3WallMode": 0,
                        "Text": " ".join("." * n),
                        "Font": "Inter",
                        "Style": "Black",
                        "Size": thick,
                        "DepthSize": "%g" % thick,
                        "Tracking": step / ((dot[0] + space) * thick),
                        "EdgeSmoothing": 4,
                        "RotationX": -90,
                        "RotationY": 90,
                        **at((side * side_x + lift, ground(high if kind == "Pillars" else 0), row)),
                        "T3FillAngle": -side * 82,
                        "T3FillIntensity": ("expr", "HALL_LIGHTS.Level", 0.1),
                        "T3EnvIntensity": ("expr", "min(1.2,3*HALL_LIGHTS.Level)", 0.3),
                        "FillColorRed": ("expr", "HALL_LIGHTS.Red", 1),
                        "FillColorGreen": ("expr", "HALL_LIGHTS.Green", 1),
                        "FillColorBlue": ("expr", "HALL_LIGHTS.Blue", 1),
                        **(painted(F.world) if F.world else {}),
                    },
                    None,
                    soft=3 if kind == "Mirrored" else 1.2,
                    add=kind == "Mirrored" and not F.world,
                    blend=0.30 if kind == "Mirrored" else 1,
                )
    # the words
    order = sorted(F.words, key=lambda w: w.pos[2])
    for w in F.words:
        w.id = safe(w.name)

    def angle(w, f, x):
        e = eye(F.cam(f))
        a = math.radians(w.turn)
        dx, dz = e[0] - w.pos[0], e[2] - w.pos[2]
        u, n = dx * math.cos(a) - dz * math.sin(a), dx * math.sin(a) + dz * math.cos(a)
        return max(-75, min(75, w.turn + math.degrees(math.atan2(x * (w.box[1] - w.box[0]) / 2 - u, max(n, 0.3)))))

    if F.world:
        picture(F, c, angle, layer, at, far, see, chain, px)
        return finish(F, c, chain, px, path)
    for w in F.words:
        k = w.lights()
        w.li = {}
        fam, style = w.font.rsplit(" ", 1)
        look = LOOKS[w.look]
        for n, q in (("T3FillIntensity", "Fill"), ("T3EnvIntensity", "Env"), ("T3KeyIntensity", "Key")):
            if max(v for f, v in k[q]) < 1e-6:
                w.li[n] = 0
            else:
                c.spline(w.id + "_" + q, k[q], True)
                w.li[n] = ("from", w.id + "_" + q, "Value")
        if w.shine:
            c.spline(w.id + "_Shine", [(f, angle(w, f, x)) for f, x in w.shine])
            w.li["T3FillAngle"] = ("from", w.id + "_Shine", "Value")
        w.base = {
            **BASE,
            **w.metal,
            "Text": w.text,
            "Font": fam,
            "Style": style,
            "Size": w.size,
            "DepthSize": "%g" % w.size,
            "FillColor": look[0],
            "KeyColor": look[1],
            "T3FillAngle": w.angle,
            "T3KeyAngle": w.back,
            "T3KeyHeight": 16 if w.look == "dim" and w.big else 30,
            "T3KeySpread": 44,
            "T3KeyFalloff": 60,
            "T3AmbientIntensity": 0,
            "T3ShadowSoftness": 0.03,
            "T3ShadowDarkness": 0.95,
            "T3Specular": 0.5,
            "T3FloorMode": 0,
            "T3WallMode": 0,
        }
        if w.burst:
            w.base.update(burst(w))
        w.place = (w.pos[0], w.fall or w.pos[1], w.pos[2])
    for w in order:
        if w.r3 and w.r3[1] >= w.r3[0]:
            c.spline(w.id + "_Glow", w.lights()["Floor"], True)
            layer(
                w.id + "_floor",
                {
                    **w.base,
                    **at(w.place),
                    "T3Shadows": 1,
                    "RotationY": w.turn,
                    "T3FloorMode": 2,
                    "T3FloorGap": 0,
                    "FloorColor": (0.34, 0.34, 0.355),
                    "T3Specular": 0.12,
                    "T3FillIntensity": 0,
                    "T3EnvIntensity": 0,
                    "T3KeyIntensity": ("from", w.id + "_Glow", "Value"),
                },
                (max(0, w.r3[0]), w.r3[1]),
                add=True,
            )
    for w in order:
        if w.r2:
            strong = 0.36
            if w.gone:  # letters that fly down through the floor would come up above it in the reflection
                c.spline(w.id + "_Reflection", [(w.gone[0], strong), (w.gone[1], 0)], True)
                strong = ("from", w.id + "_Reflection", "Value")
            p = below(w)
            layer(
                w.id + "_mirror",
                {
                    **w.base,
                    **at(p),
                    "T3Shadows": 0,
                    "RotationX": 180,
                    "RotationY": w.turn,
                    **{n: (("expr", "%s.%s" % (w.id, n), 0) if isinstance(v, tuple) else v) for n, v in w.li.items()},
                },
                w.r2,
                focus=far(p),
                soft=2.2,
                add=True,
                blend=strong,
            )
    for w in order:
        if w.r:
            layer(w.id, {**w.base, **at(w.place), "T3Shadows": 0, "RotationY": w.turn, **w.li}, w.r, focus=far(w.place))
    return finish(F, c, chain, px, path)


def finish(F, c, chain, px, path):
    # the title, the grain. The last node is on for the whole film: outside its EnabledRegion the last node would be black
    x = px[0] + 110
    last = chain[-1]
    sp = F.spec
    t = F.title if not F.world else None  # (there it is one of the picture's letters)
    flat = False  # is the title a TextizoFX text? Without that plugin, and in narrow pictures, Textizo3D writes it
    if t:
        flat = (t["with"] == "TextizoFX") if t.get("with") else installed("TextizoFX") and F.aspect > 1.2
    if t:
        u = t["until"]
        inn = max(8, min(44, int(u * 0.6)))
        fam, style = F.small_font.rsplit(" ", 1)
    if t and not flat:
        wide1 = sum((letter(F.small_font, ch) or LETTERS[F.small_font]["H"])[0] for ch in t["text"]) * 1.3
        box = shape(t["text"], F.small_font)
        size = min(0.8, 0.0265 * len(t["text"]) * 1.7778 / F.aspect) * F.wide(5) / wide1 * t.get("size", 1)
        rows = {
            "T3InOpacityOn": 1,
            "T3InOpacityStart": 4,
            "T3InOpacityEnd": inn,
            "T3InOpacityStagger": 24,
            "T3InBlurOn": 1,
            "T3InBlurStart": 4,
            "T3InBlurEnd": inn + 2,
            "T3InBlurStagger": 20,
            "T3InBlurFrom": 0.08,
            "T3OutOpacityOn": 1,
            "T3OutOpacityPieces": 2,
            "T3OutOpacityStart": max(1, u - 6),
            "T3OutOpacityEnd": u,
            "T3OutOpacityStagger": 0,
        }
        c.node(
            "Title",
            P3,
            {
                **BASE,
                "Text": t["text"],
                "Font": fam,
                "Style": style,
                "Size": size,
                "Tracking": 1.3,
                "PositionY": -(box[2] + box[3]) / 2 * size,
                "ExtrusionDepth": 0,
                "BevelDepth": 0,
                "BevelWidth": 0,
                "FaceColor": (1, 1, 1),
                "T3Emission": 1,
                "T3KeyIntensity": 0,
                "T3FillIntensity": 0,
                "T3AmbientIntensity": 0,
                "T3EnvIntensity": 0,
                "T3Shadows": 0,
                "T3FloorMode": 0,
                "T3WallMode": 0,
                "T3CamOrbit": 0,
                "T3CamTilt": 0,
                "T3CamDistance": 5,
                "T3CamFov": FOV,
                **rows,
            },
            (x, 0),
            (0, u),
        )
        c.node(
            "Title_over",
            "Merge",
            {"Background": ("from", last, "Output"), "Foreground": ("from", "Title", "Output"), "PerformDepthMerge": 0},
            (x, 99),
            (0, u),
        )
        last = "Title_over"
        x += 110
    if sp.get("grain", True):
        c.node(
            "Grain",
            "FilmGrain",
            {"Input": ("from", last, "Output"), "MasterStrength": 0.014 if F.world else 0.035, "MasterXSize": 0.7, "MasterYSize": 0.7},
            (x, 99),
        )
        last = "Grain"
        x += 110
    if t and flat:
        rows = [
            ("InopacityAnimationStart", 4),
            ("InopacityAnimationEnd", inn),
            ("InopacityStagger", 24),
            ("InopacityCurvePreset", 15),
            ("InblurAnimationStart", 4),
            ("InblurAnimationEnd", inn + 2),
            ("InblurStagger", 20),
            ("InblurStartValue", 0.08),
            ("InblurCurvePreset", 5),
            ("OutopacityAnimationStart", max(1, u - 6)),
            ("OutopacityAnimationEnd", u),
            ("OutopacityStagger", 0),
            ("RowExtrasKept", 2),  # all the title's settings are here: TextizoFX adds none from a look
        ]
        c.node(
            "Title",
            P2,
            {
                "StateVersion": 12,
                "StyledText": t["text"],
                "TextEdited": 1,
                "Font": fam,
                "Style": style,
                "Size": 0.62 * min(1, 22 / len(t["text"])) * t.get("size", 1),
                "Center": (0.5, 0.5),
                "Tracking": 0.010,
                "FitToFrame": 0,
                "MotionBlurEnable": 0,
                "InopacityEnable": 1,
                "InblurEnable": 1,
                "OutopacityEnable": 1,
                "TextizoStore": "".join("%s\t%s\n" % q for q in rows),
                "Source": ("from", last, "Output"),
            },
            (x, 99),
        )
        last = "Title"
    if last not in ("Grain", "Title"):
        c.node("Film", "Transform", {"Input": ("from", last, "Output")}, (x, 99))
        last = "Film"
    try:
        with open(path, "w", encoding="utf-8", newline="\n") as handle:
            handle.write(c.text(last))
    except OSError as e:
        raise SystemExit("can't write %s (%s)" % (path, e.strerror))
    print("%s: %d nodes. Paste it on the Fusion page, then connect %s to MediaOut1." % (path, c.n, last))
    return last


def main(a):
    for stream in (sys.stdout, sys.stderr):  # words in every alphabet
        try:
            stream.reconfigure(encoding="utf-8", errors="replace")
        except (AttributeError, ValueError):
            pass
    replace = "--overwrite" in a
    a = [q for q in a if q != "--overwrite"]
    if len(a) != {"example": 2, "fonts": 2, "plan": 3, "build": 4}.get(a[1] if len(a) > 1 else ""):
        raise SystemExit(__doc__)
    if a[1] == "example":
        print(json.dumps(EXAMPLE, indent=1))
        return
    if a[1] == "fonts":
        print("\n".join(LETTERS))
        return
    if a[1] == "build" and os.path.exists(a[3]) and not replace:
        if not os.path.normcase(os.path.abspath(a[3])).startswith(os.path.normcase(MINE) + os.sep):
            raise SystemExit("%s already exists; pass --overwrite to replace it" % a[3])
    F = Flight(read_json(a[2], "the song"))
    F.report()
    if a[1] == "build":
        write(F, a[3])


if __name__ == "__main__":
    main(sys.argv)
