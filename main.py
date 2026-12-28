from kivy.app import App
from kivy.uix.widget import Widget
from kivy.graphics import Color, Line, Ellipse, RoundedRectangle
from kivy.core.window import Window
from kivy.core.text import Label as CoreLabel
import math

class DrawCarrom(Widget):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.day, self.menu, self.snap, self.a45, self.g = False, True, True, True, True
        self.lines, self.mode, self.c_idx = list(), 1, 0
        self.p1, self.p2, self.mpos, self.drag = None, None, (20, 500), False
        self.bind(size=self.on_sz, pos=self.draw_all)

    def on_sz(self, *a):
        self.mpos = (self.width * 0.04, self.height * 0.85)
        self.draw_all()

    def col(self, i):
        c = ((0.98,0.05,0.05),(0.05,0.45,1),(0.95,0.8,0),(0.15,0.15,0.15) if self.day else (1,1,1),(1,0.42,0),(0,0.82,0.25),(0.75,0.1,0.9))
        return c[i % 7]

    def txt(self, t, x, y, s=14, c=(1,1,1,1)):
        l = CoreLabel(text=t, font_size=s, bold=True, color=c)
        l.refresh()
        Color(1, 1, 1, 1)
        RoundedRectangle(texture=l.texture, pos=(x - l.texture.width * 0.5, y - l.texture.height * 0.5), size=l.texture.size, radius=(0,))

    def trace(self, x1, y1, tx, ty, b):
        w, h = self.width, self.height
        S = w * 0.936
        rs = S * (2.065 / 74.0)
        bx, by, rx, tw = (w*0.5-S*0.5)+rs, (h*0.469-S*0.5)+rs, (w*0.5+S*0.5)-rs, (h*0.469+S*0.5)-rs
        if math.hypot(tx - x1, ty - y1) < 5: return list((x1, y1))
        ang = math.atan2(ty - y1, tx - x1)
        if self.a45:
            for tg in (0.785398, 2.356194, -0.785398, -2.356194):
                if abs(ang - tg) < 0.035: ang = tg; break
        vx, vy, pts, cx, cy = math.cos(ang), math.sin(ang), list((x1, y1)), x1, y1
        for _ in range(b + 1):
            tm, hw = 99999.0, ''
            if vx > 0.001 and 0.1 < (rx - cx)/vx < tm: tm, hw = (rx - cx)/vx, 'x'
            elif vx < -0.001 and 0.1 < (bx - cx)/vx < tm: tm, hw = (bx - cx)/vx, 'x'
            if vy > 0.001 and 0.1 < (tw - cy)/vy < tm: tm, hw = (tw - cy)/vy, 'y'
            elif vy < -0.001 and 0.1 < (by - cy)/vy < tm: tm, hw = (by - cy)/vy, 'y'
            cx += vx * tm; cy += vy * tm; pts.extend((cx, cy))
            if hw == 'x': vx = -vx
            elif hw == 'y': vy = -vy
        return pts

    def snap_b(self, sx, sy):
        if not self.snap: return sx, sy
        w, h = self.width, self.height
        S = w * 0.936
        bx, by, off = w*0.5-S*0.5, h*0.469-S*0.5, S*0.13716
        p1, p2, y1, y2 = bx+S*0.18243, bx+S*0.81757, by+S*0.18243, by+S*0.81757
        if abs(sy-(by+off))<38 and p1-20<=sx<=p2+20: return max(p1,min(p2,sx)), by+off
        if abs(sy-(by+S-off))<38 and p1-20<=sx<=p2+20: return max(p1,min(p2,sx)), by+S-off
        if abs(sx-(bx+off))<38 and y1-20<=sy<=y2+20: return bx+off, max(y1,min(y2,sy))
        if abs(sx-(bx+S-off))<38 and y1-20<=sy<=y2+20: return bx+S-off, max(y1,min(y2,sy))
        return sx, sy

    def on_touch_down(self, t):
        w, h, x, y = self.width, self.height, t.x, t.y
        if not self.menu:
            mx, my = self.mpos
            if mx <= x <= mx + 95 and my <= y <= my + 44:
                self.drag, self.ts = True, (x, y); return True
        else:
            mw, mh = w * 0.86, 410
            mx, my = (w - mw) * 0.5, (h - mh) * 0.48
            if mx <= x <= mx + mw and my <= y <= my + mh:
                ry = (my + mh) - y
                if ry < 52 and x > mx + mw * 0.65: self.menu = False
                elif 52 <= ry < 105: self.day = (x > mx + mw * 0.5)
                elif 105 <= ry < 158: self.mode = 1 if x < mx+mw*0.33 else (2 if x < mx+mw*0.66 else 3)
                elif 158 <= ry < 208: self.snap = not self.snap
                elif 208 <= ry < 258: self.a45 = not self.a45
                elif 258 <= ry < 308: self.g = not self.g
                elif 308 <= ry < 358: self.c_idx += 1
                elif 358 <= ry <= 410:
                    if x < mx + mw * 0.5:
                        if self.lines: self.lines.pop()
                    else: self.lines = list()
                self.draw_all(); return True
        self.p1, self.p2 = self.snap_b(x, y), (x, y); self.draw_all(); return True

    def on_touch_move(self, t):
        if self.drag: self.mpos = (t.x - 47, t.y - 22); self.draw_all(); return True
        if self.p1: self.p2 = (t.x, t.y); self.draw_all(); return True
        return False

    def on_touch_up(self, t):
        if self.drag:
            self.drag = False
            if math.hypot(t.x - self.ts[0], t.y - self.ts[1]) < 12: self.menu = True
            self.draw_all(); return True
        if self.p1:
            if math.hypot(t.x - self.p1[0], t.y - self.p1[1]) > 12:
                self.lines.append((self.trace(self.p1[0], self.p1[1], t.x, t.y, self.mode-1), self.col(self.c_idx)))
            self.p1, self.p2 = None, None; self.draw_all(); return True
        return False

    def draw_all(self, *a):
        self.canvas.clear()
        w, h = self.width, self.height
        if w < 100 or h < 100: return
        Window.clearcolor = (0.94, 0.87, 0.72, 1) if self.day else (0.01, 0.08, 0.05, 1)
        lr = (0.2, 0.12, 0.05) if self.day else (1, 1, 1)
        S, cx, cy = w * 0.936, w * 0.5, h * 0.469
        bx, by = cx - S * 0.5, cy - S * 0.5
        with self.canvas:
            Color(0.08, 0.12, 0.1, 0.92); RoundedRectangle(pos=(w*0.16, h*0.945), size=(w*0.68, 34), radius=(17,))
            Color(0.85, 0.7, 0.2, 0.95); Line(rounded_rectangle=(w*0.16, h*0.945, w*0.68, 34, 17), width=1.3)
            self.txt("SUBSCRIPTION: 996 DAYS", w*0.5, h*0.945+17, 13, (0.95, 0.85, 0.35, 1))
            Color(*lr, 0.8); Line(rectangle=(bx, by, S, S), width=1.4)
            rp = S * (2.225 / 74.0); po = rp + S * 0.006; Color(*lr, 0.9)
            for px, py in ((bx+po,by+S-po),(bx+S-po,by+S-po),(bx+po,by+po),(bx+S-po,by+po)): Line(circle=(px, py, rp), width=1.5)
            if self.g:
                Color(*lr, 0.4); Line(circle=(cx, cy, S*(8.5/74.0)), width=1.1)
                Color(0.9, 0.15, 0.15, 0.75); Line(circle=(cx, cy, S*(1.59/74.0)), width=1.2)
                off, p1, p2, y1, y2, rb = S*0.13716, bx+S*0.18243, bx+S*0.81757, by+S*0.18243, by+S*0.81757, S*(1.59/74.0)
                Color(*lr, 0.55)
                for pts in ((p1,by+off,p2,by+off),(p1,by+S-off,p2,by+S-off),(bx+off,y1,bx+off,y2),(bx+S-off,y1,bx+S-off,y2)): Line(points=pts, width=1.1)
                Color(*lr, 0.8)
                for dx in (p1, p2):
                    for dy in (by+off, by+S-off): Line(circle=(dx, dy, rb), width=1.2)
                for dx in (bx+off, bx+S-off):
                    for dy in (y1, y2): Line(circle=(dx, dy, rb), width=1.2)
            for pts, c in self.lines: Color(*c, 1); Line(points=pts, width=2.2)
            if self.p1 and self.p2:
                Color(*self.col(self.c_idx), 1); Line(points=self.trace(self.p1[0], self.p1[1], self.p2[0], self.p2[1], self.mode-1), width=2.5)
                Ellipse(pos=(self.p1[0]-4, self.p1[1]-4), size=(8, 8))
            if not self.menu:
                mx, my = self.mpos; Color(0.85, 0.15, 0.15, 0.95); RoundedRectangle(pos=(mx, my), size=(95, 44), radius=(12,))
                self.txt("MENU", mx+47.5, my+22, 16)
            else:
                mw, mh = w * 0.86, 410; mx, my = (w - mw)*0.5, (h - mh)*0.48; top = my + mh
                Color(0.95, 0.96, 0.97, 0.97); RoundedRectangle(pos=(mx, my), size=(mw, mh), radius=(18,))
                Color(0.85, 0.15, 0.15, 1); Line(rounded_rectangle=(mx, my, mw, mh, 18), width=2.2)
                self.txt("CARROM MENU", mx+mw*0.32, top-26, 17, (0.12,0.12,0.12,1))
                Color(0.84, 0.85, 0.87, 1); RoundedRectangle(pos=(mx+mw-105, top-44), size=(92, 36), radius=(10,))
                self.txt("Minimize", mx+mw-59, top-26, 14, (0.15,0.15,0.15,1))
                Color(*( (0.84,0.85,0.87,1) if self.day else (0.1,0.55,0.25,1) )); RoundedRectangle(pos=(mx+12, top-95), size=(mw*0.5-16, 40), radius=(10,))
                self.txt("NIGHT MODE", mx+mw*0.25+2, top-75, 14, (0.15,0.15,0.15,1) if self.day else (1,1,1,1))
                Color(*( (0.1,0.55,0.25,1) if self.day else (0.84,0.85,0.87,1) )); RoundedRectangle(pos=(mx+mw*0.5+4, top-95), size=(mw*0.5-16, 40), radius=(10,))
                self.txt("DAY MODE", mx+mw*0.75-2, top-75, 14, (1,1,1,1) if self.day else (0.15,0.15,0.15,1))
                bw = (mw - 36) / 3.0
                for idx, tx in enumerate(("1 Line", "2 Bounce", "3 Bounce"), 1):
                    bx_i = mx + 12 + (idx - 1) * (bw + 6)
                    Color(*( (0.1,0.55,0.25,1) if self.mode==idx else (0.84,0.85,0.87,1) )); RoundedRectangle(pos=(bx_i, top-146), size=(bw, 40), radius=(10,))
                    self.txt(tx, bx_i+bw*0.5, top-126, 14, (1,1,1,1) if self.mode==idx else (0.15,0.15,0.15,1))
                for lb, st, yo in (("Snap Base Line", self.snap, 198), ("45 Angle Assist", self.a45, 248), ("Board Guides", self.g, 298)):
                    Color(0.88, 0.9, 0.92, 1); RoundedRectangle(pos=(mx+12, top-yo), size=(mw-24, 40), radius=(10,))
                    self.txt(f"{lb} - {'ON' if st else 'OFF'}", mx+mw*0.5, top-yo+20, 14, (0.1,0.55,0.25,1) if st else (0.8,0.15,0.15,1))
                c = self.col(self.c_idx); Color(*c, 1); RoundedRectangle(pos=(mx+12, top-350), size=(mw-24, 40), radius=(10,))
                self.txt("Change Line Color", mx+mw*0.5, top-330, 14, (0,0,0,1) if sum(c)>1.8 else (1,1,1,1))
                Color(0.25, 0.3, 0.38, 1); RoundedRectangle(pos=(mx+12, top-400), size=(mw*0.5-16, 40), radius=(10,))
                self.txt("Undo Line", mx+mw*0.25+2, top-380, 14)
                Color(0.82, 0.18, 0.18, 1); RoundedRectangle(pos=(mx+mw*0.5+4, top-400), size=(mw*0.5-16, 40), radius=(10,))
                self.txt("Clear All X", mx+mw*0.75-2, top-380, 14)

class DrawApp(App):
    def build(self): return DrawCarrom()

if __name__ == '__main__': DrawApp().run()
