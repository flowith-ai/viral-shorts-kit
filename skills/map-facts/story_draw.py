from story import *


class Story(Paint):
    def __init__(self, j, width=720, voice="en-US-AndrewNeural"):
        super().__init__(width)
        self.j = j
        self.zh = j.get("lang") == "zh"
        validate(j)
        self.voice, self.caps, self.hits = asyncio.run(
            narrate(
                j["scenes"],
                "zh-CN-YunxiNeural" if self.zh else voice,
                Path.home() / ".cache/map-facts",
            )
        )
        self.duration = (
            float(
                sp.check_output(
                    [
                        "ffprobe",
                        "-v",
                        "error",
                        "-show_entries",
                        "format=duration",
                        "-of",
                        "csv=p=0",
                        str(self.voice),
                    ]
                )
            )
            + 0.3
        )
        self.whoosh = self.hits[1::2]
        a, b = self.center = j["center"]
        self.earth = sk.Image.fromarray(
            cv.cvtColor(globe(a, b, 3600), cv.COLOR_BGR2RGBA),
            colorType=sk.kRGBA_8888_ColorType,
        )
        self.ps = []
        if j.get("world"):
            pts = [
                abs(f)
                for s in j["scenes"]
                for pt in s.get("points", [])
                for f in project(*pt, a, b)[:2]
            ]
            self.r = min(4600, 398 / max(pts + [0.01]))
            return
        for p in land(j["country"]):
            x, y, z = project(*p.T, a, b)
            if z.min() > 0.03:
                self.ps.append(np.stack((x, y), 1))
        if not self.ps:
            raise ValueError("Center must be near focus country")
        self.r = min(6800, 370 / np.abs(self.ps[0]).max())
        self.r = max(self.r, 450)

    def frame(self, t, cover=False):
        self.begin(t)
        idx = max(0, np.searchsorted(self.hits, t, side="right") - 1)
        s = self.j["scenes"][idx]
        d = t - self.hits[idx]
        mode = s["mode"]
        r = self.r
        u = S(d, 0, 1.5)
        radius = curve(t, [(0, 655), (self.hits[1], r)]) if idx < 1 else r
        radius *= 1 + 0.036 * sin(t)
        radius *= 1 - 0.13 * S(d, 0.1, 1.5) * (mode == "target")
        radius = r if cover else radius
        if self.j.get("world"):
            radius = r * (0.92 + 0.054 * sin(t * 0.58))
        x = 540
        y = 858
        self.rect(0, 0, 1080, 1920, 0x040A17)
        self.pic(self.earth, x - radius, y - radius, radius / 1800)
        self.vignette()
        for i, p in enumerate(self.ps):
            v = p * radius + [x, y]
            if (
                v[:, 0].max() < 0
                or v[:, 0].min() > 1080
                or v[:, 1].min() > 1920
                or v[:, 1].max() < 0
            ):
                continue
            if i > 0 and np.ptp(v, axis=0).max() < 4:
                continue
            self.outline(v, 0x49DDFF, 0.96, 3.8, 0.27, 6 if i < 8 else 0)
        if cover:
            if self.j.get("world"):
                ends = [
                    project(*p, *self.center)[:2]
                    for s in self.j["scenes"]
                    if s["mode"] == "route"
                    for p in s["points"]
                ][:2]
                if len(ends) == 2:
                    p, q = [(x + dx * radius, y + dy * radius) for dx, dy in ends]
                    self.dot(*p, 21, Y)
                    self.arrow(*p, *q, 1, Y, 0, 9)
            self.text(self.j["title"], 540, 321, 129, W, 2, mx=914)
            self.text(self.j["hook"], 540, 1459, 102, Y, 2, mx=914)
        else:
            if self.ps:
                v = self.ps[0] * radius + [x, y]
                l, top = v.min(0)
                right, bottom = v.max(0)
            if mode in ("height", "width", "outline"):
                self.rect(l, top, right - l, bottom - top, W, 0.68, 1, 3)
                if mode == "height":
                    self.arrow(l - 23, bottom, l - 23, top, u, Y, w=9)
                if mode == "width":
                    self.arrow(l, bottom + 23, right, bottom + 23, u, Y, w=9)
            if mode in ("pin", "cross", "route"):
                pts = []
                for i, (a, b) in enumerate(s.get("points", [self.center])):
                    X, Z, z = project(a, b, *self.center)
                    X = X * radius + x
                    Z = Z * radius + y
                    pts.append((X, Z))
                    if not (60 < X < 1020 and 170 < Z < 1560 and z > 0):
                        raise ValueError(
                            "Point off map: adjust center or choose nearer anchors"
                        )
                    self.dot(X, Z, 22 * spring(d - i * 0.2), Y)
                    self.dot(X, Z, 35 + 21 * sin(d * 3), Y, 0.7, 4)
                    if mode == "cross":
                        self.line(X, 0, X, 1920, Y, 5, 0.69)
                if mode == "route":
                    self.arrow(
                        *pts[0], *pts[1], u, Y, 0 if self.j.get("world") else -107
                    )
            self.tag(d + 0.05, s["label"], 540, 320, 96, Y if idx % 2 else W, 888)
            self.cap(self.caps)
        return self.finish()
