import ctypes
from math import cos, pi, sin, sqrt
import random
import shutil
import sys
import time

RAMP = " .:-=+*#%@"


def enable_windows_ansi():
  if sys.platform != "win32":
    return
  try:
    kernel32 = ctypes.windll.kernel32
    handle = kernel32.GetStdHandle(-11)
    mode = ctypes.c_ulong()
    if kernel32.GetConsoleMode(handle, ctypes.byref(mode)):
      kernel32.SetConsoleMode(handle, mode.value | 0x0004)
  except Exception:
    pass


def clamp01(v):
  return 0.0 if v < 0.0 else (1.0 if v > 1.0 else v)


def build_static_geometry():
  """
    Gera a geometria 3D estatica sem o disco/chao cinza inferior,
    com mais camadas de galhos, mais bolas e mais presentes detalhados.
    """
  pts = []
  add = pts.append

  # 1. 11 Camadas densas de folhagem de pinheiro
  layers = [
      (-5.4, -3.5, 1.05, (66, 250, 130), 6),
      (-4.5, -2.5, 1.75, (56, 238, 116), 7),
      (-3.5, -1.5, 2.45, (48, 224, 104), 7),
      (-2.5, -0.4, 3.15, (40, 208, 92), 8),
      (-1.5, 0.7, 3.85, (32, 192, 82), 8),
      (-0.5, 1.8, 4.55, (26, 176, 72), 9),
      (0.5, 2.9, 5.25, (21, 160, 62), 9),
      (1.5, 4.0, 5.90, (17, 144, 54), 10),
      (2.4, 4.9, 6.45, (14, 130, 48), 10),
      (3.2, 5.7, 6.90, (12, 118, 44), 11),
  ]

  for y0, y1, r_max, (br, bg, bb), lobes in layers:
    y_steps = 30
    for iy in range(y_steps + 1):
      t = iy / y_steps
      droop = 0.36 * (t**1.85)
      y_base = y0 + t * (y1 - y0) + droop
      base_r = 0.05 + (t**0.84) * r_max
      a_steps = max(34, int(base_r * 46))

      for ia in range(a_steps):
        th = 2.0 * pi * ia / a_steps
        ct, st = cos(th), sin(th)

        bough = 1.0 + 0.14 * cos(lobes * th + y0 * 1.7) + 0.045 * cos(lobes * 2.0 * th - y0)
        needles = 0.90 + 0.10 * sin(56.0 * th + y_base * 18.0)
        r = base_r * bough * needles

        x = r * ct
        z = r * st
        y = y_base + 0.06 * sin(38.0 * th + t * 13.0)

        slope = (y1 - y0) / max(base_r, 0.04)
        nx = ct * slope
        ny = 0.56
        nz = st * slope
        nlen = sqrt(nx * nx + ny * ny + nz * nz) or 1.0

        tip = 0.72 + 0.42 * t * bough
        rr = min(255, int(br * tip))
        gg = min(255, int(bg * tip))
        bb2 = min(255, int(bb * tip))

        add((x, y, z, nx / nlen, ny / nlen, nz / nlen, rr, gg, bb2, 0.07, 0.20))

  # 2. Guirlanda dupla em espiral (dourada e prateada)
  for strand, (gr, gg, gb), offset_ang in (
      (0, (255, 212, 65), 0.0),
      (1, (225, 238, 255), pi),
  ):
    steps_g = 260
    for ig in range(steps_g):
      u = ig / steps_g
      gy = 5.4 - u * 10.7
      gr_rad = (0.12 + (1.0 - u) * 6.45) * 1.035
      gth = u * 12.0 * pi + offset_ang
      sag = 0.15 * abs(sin(gth * 4.0))
      gx = gr_rad * cos(gth)
      gz = gr_rad * sin(gth)
      add((
          gx,
          gy + sag,
          gz,
          cos(gth),
          -0.2,
          sin(gth),
          gr,
          gg,
          gb,
          0.78,
          0.45,
      ))

  # 3. 22 Bolas natalinas 3D bem distribuidas
  ornaments = [
      (-4.9, 4.9, 2.9, 0.46, (238, 36, 50)),
      (4.8, 4.7, 2.8, 0.45, (40, 140, 252)),
      (-1.2, 5.2, -5.3, 0.49, (252, 198, 28)),
      (4.1, 3.3, -3.9, 0.43, (236, 72, 153)),
      (-4.2, 3.1, -3.1, 0.44, (56, 189, 248)),
      (3.5, 1.5, 3.0, 0.40, (245, 158, 11)),
      (-3.4, 1.3, 2.7, 0.40, (239, 68, 68)),
      (2.8, -0.3, -2.6, 0.37, (168, 85, 247)),
      (-2.7, -0.5, 2.4, 0.37, (250, 204, 21)),
      (2.1, -1.9, 2.0, 0.34, (236, 72, 153)),
      (-2.0, -2.1, -1.9, 0.34, (52, 211, 153)),
      (1.4, -3.3, -1.3, 0.30, (251, 146, 60)),
      (-1.3, -3.4, 1.2, 0.30, (96, 165, 250)),
      (0.0, 4.0, 5.1, 0.45, (250, 204, 21)),
      (5.1, 5.1, -1.3, 0.43, (168, 85, 247)),
      (-5.0, 5.0, -1.6, 0.43, (52, 211, 153)),
      (2.2, 3.8, 4.2, 0.42, (239, 68, 68)),
      (-2.4, 3.6, 4.0, 0.42, (56, 189, 248)),
      (0.8, 0.5, 3.8, 0.38, (250, 204, 21)),
      (-0.9, 0.3, -3.7, 0.38, (236, 72, 153)),
      (1.6, -1.3, -2.1, 0.35, (52, 211, 153)),
      (-1.5, -1.5, 2.0, 0.35, (245, 158, 11)),
  ]

  s_steps = 10
  for ox, oy, oz, rad, (or_, og, ob) in ornaments:
    for i in range(s_steps + 1):
      phi = pi * (i / s_steps) - pi * 0.5
      cp, sp = cos(phi), sin(phi)
      for j in range(s_steps * 2):
        lam = 2.0 * pi * j / (s_steps * 2)
        ux = cp * cos(lam)
        uy = sp
        uz = cp * sin(lam)
        add((
            ox + rad * ux,
            oy + rad * uy,
            oz + rad * uz,
            ux,
            uy,
            uz,
            or_,
            og,
            ob,
            0.95,
            0.35,
        ))

  # 4. Estrela 3D de 5 pontas no topo
  star_y = -6.35
  steps_a = 64
  for ia in range(steps_a):
    ang = 2.0 * pi * ia / steps_a
    mod = abs(((ang * 5.0 / pi) % 2.0) - 1.0)
    max_r = 0.48 + 1.02 * (1.0 - mod)
    ca_s, sa_s = cos(ang), sin(ang)

    for ir in range(1, 9):
      frac = ir / 8.0
      rr = max_r * frac
      sx = rr * ca_s
      sy = star_y + rr * sa_s
      for side in (-1.0, 1.0):
        sz = side * 0.26 * (1.0 - frac * 0.85)
        add((
            sx,
            sy,
            sz,
            sx * 0.4,
            (sy - star_y) * 0.4,
            side,
            255,
            224,
            52,
            0.92,
            0.72,
        ))

  # 5. Tronco detalhado
  for iy in range(13):
    y = 5.85 + iy * 0.13
    for ia in range(28):
      th = 2.0 * pi * ia / 28
      bark = 0.88 + 0.12 * cos(12.0 * th + iy * 0.7)
      r = 1.02 * bark
      add((
          r * cos(th),
          y,
          r * sin(th),
          cos(th),
          0.0,
          sin(th),
          int(132 * bark),
          int(74 * bark),
          int(35 * bark),
          0.14,
          0.25,
      ))

  # 6. 8 Presentes variados ao redor do tronco (sem chao cinza embaixo)
  presents = [
      (-4.3, 6.72, 2.6, 1.20, 0.60, 1.20, (220, 34, 50), (255, 224, 65)),
      (4.2, 6.76, 2.3, 1.25, 0.56, 1.10, (38, 118, 245), (245, 248, 255)),
      (0.3, 6.56, -4.3, 1.40, 0.76, 1.30, (148, 52, 220), (255, 224, 65)),
      (-1.3, 6.88, 4.3, 0.95, 0.44, 0.95, (235, 132, 22), (255, 242, 125)),
      (2.5, 6.90, -1.8, 0.90, 0.42, 0.90, (20, 178, 148), (255, 224, 65)),
      (-2.8, 6.84, -2.9, 1.00, 0.48, 1.00, (236, 72, 153), (255, 245, 220)),
      (1.6, 6.92, 3.8, 0.82, 0.40, 0.82, (59, 130, 246), (255, 215, 50)),
      (-3.5, 6.94, 0.4, 0.86, 0.38, 0.86, (245, 158, 11), (255, 255, 255)),
  ]

  g = 11
  for cx, cy, cz, hw, hh, hd, bcol, rcol in presents:
    for a in range(g + 1):
      fa = -1.0 + 2.0 * a / g
      for b in range(g + 1):
        fb = -1.0 + 2.0 * b / g
        is_rib = abs(fa) < 0.17 or abs(fb) < 0.17
        faces = [
            (cx + fa * hw, cy + fb * hh, cz + hd, 0.0, 0.0, 1.0),
            (cx + fa * hw, cy + fb * hh, cz - hd, 0.0, 0.0, -1.0),
            (cx + hw, cy + fb * hh, cz + fa * hd, 1.0, 0.0, 0.0),
            (cx - hw, cy + fb * hh, cz + fa * hd, -1.0, 0.0, 0.0),
            (cx + fa * hw, cy - hh, cz + fb * hd, 0.0, -1.0, 0.0),
        ]
        for px, py, pz, nx, ny, nz in faces:
          cr, cg, cb = rcol if is_rib else bcol
          sp = 0.80 if is_rib else 0.24
          add((px, py, pz, nx, ny, nz, cr, cg, cb, sp, 0.28))

    for ib in range(18):
      th = 2.0 * pi * ib / 18
      loop_r = 0.34 * (0.65 + 0.35 * abs(cos(2.0 * th)))
      bx = cx + loop_r * cos(th)
      by = cy - hh - 0.14 - 0.10 * abs(sin(2.0 * th))
      bz = cz + loop_r * sin(th)
      add((bx, by, bz, 0.0, -1.0, 0.0, rcol[0], rcol[1], rcol[2], 0.82, 0.65))

  return pts


def build_dynamic_lights(phase):
  """130 lampadas pisca-pisca pulsantes em espiral."""
  lights = []
  add = lights.append
  bulbs = 130
  palette = [
      (255, 228, 85),
      (255, 68, 88),
      (78, 208, 255),
      (255, 160, 48),
      (215, 120, 255),
      (80, 250, 150),
  ]
  for k in range(bulbs):
    u = k / bulbs
    ly = 5.4 - u * 10.8
    lr = (0.14 + (1.0 - u) * 6.4) * 1.05
    lang = u * 14.0 * pi + phase * 0.20
    lx = lr * cos(lang)
    lz = lr * sin(lang)
    tw = 0.50 + 0.50 * sin(phase * 5.5 + k * 1.65)
    pr, pg, pb = palette[k % len(palette)]
    add((
        lx,
        ly,
        lz,
        cos(lang),
        -0.25,
        sin(lang),
        min(255, int(pr * tw)),
        min(255, int(pg * tw)),
        min(255, int(pb * tw)),
        0.75,
        0.85,
    ))
  return lights


def render_frame(static_pts, dyn_pts, angle, phase, snow, w, h):
  size = w * h
  zbuf = [-1e9] * size
  bright = [0.0] * size
  rgb_r = [0] * size
  rgb_g = [0] * size
  rgb_b = [0] * size

  lx, ly, lz = -0.56, -0.66, -0.50
  llen = sqrt(lx * lx + ly * ly + lz * lz)
  lx, ly, lz = lx / llen, ly / llen, lz / llen

  hx, hy, hz = lx, ly, lz - 1.0
  hlen = sqrt(hx * hx + hy * hy + hz * hz) or 1.0
  hx, hy, hz = hx / hlen, hy / hlen, hz / hlen

  ca, sa = cos(angle), sin(angle)
  fov = 29.0
  cam_z = 22.5

  # Centro real da cena em Y fica entre a estrela (-6.35) e os presentes (~6.94) -> ~ +0.30
  scene_center_y = 0.30
  cx_scr = w * 0.5
  cy_scr = h * 0.5
  base_scale = min(w / 36.0, h / 17.5)
  scale_k = fov * base_scale * 0.78

  for point_cloud in (static_pts, dyn_pts):
    for px, py, pz, nx, ny, nz, br, bg, bb, spec, amb in point_cloud:
      rx = px * ca + pz * sa
      rz = -px * sa + pz * ca
      dist = cam_z + rz
      if dist <= 3.0:
        continue

      persp = scale_k / dist
      sx = int(cx_scr + rx * persp * 2.0)
      sy = int(cy_scr + (py - scene_center_y) * persp)

      if 0 <= sy < h:
        row_off = sy * w
        for dx in (0, 1):
          x_i = sx + dx
          if 0 <= x_i < w:
            idx1d = row_off + x_i
            if rz > zbuf[idx1d]:
              zbuf[idx1d] = rz

              rnx = nx * ca + nz * sa
              rnz = -nx * sa + nz * ca

              diff = rnx * lx + ny * ly + rnz * lz
              if diff < 0.0:
                diff = 0.0

              rim_t = 1.0 + rnz if rnz < 0.0 else 1.0
              if rim_t < 0.0:
                rim_t = 0.0
              rim = (rim_t * rim_t) * 0.24

              light = amb + (1.0 - amb) * diff + rim
              if light > 1.0:
                light = 1.0

              hi = 0.0
              if spec > 0.0:
                nh = rnx * hx + ny * hy + rnz * hz
                if nh > 0.0:
                  nh2 = nh * nh
                  nh4 = nh2 * nh2
                  nh8 = nh4 * nh4
                  hi = (nh8 * nh8) * spec

              total_l = light + hi
              if total_l > 1.0:
                total_l = 1.0
              bright[idx1d] = total_l

              rr = int(br * light + 255.0 * hi)
              gg = int(bg * light + 245.0 * hi)
              bb2 = int(bb * light + 215.0 * hi)
              rgb_r[idx1d] = 255 if rr > 255 else rr
              rgb_g[idx1d] = 255 if gg > 255 else gg
              rgb_b[idx1d] = 255 if bb2 > 255 else bb2

  # Neve caindo no resto da tela (apenas onde nao ha nada da arvore/presentes)
  for fx, fy, fch in snow:
    ix, iy = int(fx), int(fy)
    if 0 <= ix < w and 0 <= iy < h:
      idx1d = iy * w + ix
      if bright[idx1d] <= 0.01:
        bright[idx1d] = -1.0
        rgb_r[idx1d] = ord(fch)

  out = ["\033[H\033[40m"]
  n_ramp = len(RAMP)
  ramp_local = RAMP

  for y in range(h):
    row = []
    append_row = row.append
    off = y * w
    for x in range(w):
      idx1d = off + x
      bval = bright[idx1d]
      if bval > 0.02:
        c_idx = int(bval * n_ramp)
        if c_idx >= n_ramp:
          c_idx = n_ramp - 1
        elif c_idx == 0:
          c_idx = 1
        append_row(
            f"\033[40;38;2;{rgb_r[idx1d]};{rgb_g[idx1d]};{rgb_b[idx1d]}m{ramp_local[c_idx]}"
        )
      elif bval < 0.0:
        append_row(f"\033[40;38;2;200;226;255m{chr(rgb_r[idx1d])}")
      else:
        append_row("\033[40m ")
    out.append("".join(row) + "\033[0m\033[0K")

  return "\n".join(out) + "\033[0m\n"


def main():
  enable_windows_ansi()
  static_pts = build_static_geometry()

  rng = random.Random(2026)
  sys.stdout.write("\033[2J\033[H\033[40m\033[?25l")
  sys.stdout.flush()

  angle = 0.0
  phase = 0.0
  last_dyn = -1.0
  dyn_pts = []
  snow = []

  try:
    while True:
      ts = shutil.get_terminal_size(fallback=(116, 44))
      w = max(50, min(144, ts.columns - 2))
      h = max(24, min(52, ts.lines - 2))

      if not snow:
        snow = [
            [rng.uniform(0, w - 1), rng.uniform(0, h - 1), "." if i % 2 == 0 else "*"]
            for i in range(max(45, (w * h) // 65))
        ]

      if last_dyn < 0.0 or abs(phase - last_dyn) >= 0.14:
        dyn_pts = build_dynamic_lights(phase)
        last_dyn = phase

      sys.stdout.write(render_frame(static_pts, dyn_pts, angle, phase, snow, w, h))
      sys.stdout.flush()

      angle = (angle + 0.075) % (2.0 * pi)
      phase += 0.075

      for fl in snow:
        fl[1] += 0.28
        fl[0] += 0.11 * sin(phase + fl[1] * 0.22)
        if fl[1] >= h - 1 or fl[0] < 0 or fl[0] >= w:
          fl[1] = 0.0
          fl[0] = rng.uniform(0, max(1, w - 1))

      time.sleep(0.01)
  except KeyboardInterrupt:
    pass
  finally:
    sys.stdout.write("\033[?25h\033[0m\n")


if __name__ == "__main__":
  main()