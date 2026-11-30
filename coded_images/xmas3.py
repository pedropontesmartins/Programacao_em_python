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


def add_box(
    add,
    cx,
    cy,
    cz,
    hw,
    hh,
    hd,
    col_a,
    col_b,
    grid=10,
    ribbon_thick=0.16,
    spec_box=0.22,
    spec_rib=0.78,
):
  """Caixa 3D com fitas cruzadas opcionais."""
  for a in range(grid + 1):
    fa = -1.0 + 2.0 * a / grid
    for b in range(grid + 1):
      fb = -1.0 + 2.0 * b / grid
      is_rib = ribbon_thick > 0.0 and (
          abs(fa) < ribbon_thick or abs(fb) < ribbon_thick
      )
      cr, cg, cb = col_b if is_rib else col_a
      sp = spec_rib if is_rib else spec_box
      faces = [
          (cx + fa * hw, cy + fb * hh, cz + hd, 0.0, 0.0, 1.0),
          (cx + fa * hw, cy + fb * hh, cz - hd, 0.0, 0.0, -1.0),
          (cx + hw, cy + fb * hh, cz + fa * hd, 1.0, 0.0, 0.0),
          (cx - hw, cy + fb * hh, cz + fa * hd, -1.0, 0.0, 0.0),
          (cx + fa * hw, cy - hh, cz + fb * hd, 0.0, -1.0, 0.0),
          (cx + fa * hw, cy + hh, cz + fb * hd, 0.0, 1.0, 0.0),
      ]
      for px, py, pz, nx, ny, nz in faces:
        add((px, py, pz, nx, ny, nz, cr, cg, cb, sp, 0.28))


def add_sphere(add, cx, cy, cz, rad, col, steps=9, spec=0.85, amb=0.35):
  cr, cg, cb = col
  for i in range(steps + 1):
    phi = pi * (i / steps) - pi * 0.5
    cp, sp = cos(phi), sin(phi)
    for j in range(steps * 2):
      lam = 2.0 * pi * j / (steps * 2)
      ux = cp * cos(lam)
      uy = sp
      uz = cp * sin(lam)
      add((
          cx + rad * ux,
          cy + rad * uy,
          cz + rad * uz,
          ux,
          uy,
          uz,
          cr,
          cg,
          cb,
          spec,
          amb,
      ))


def build_static_geometry():
  """
    Cena natalina autoral: Trenó festivo com rena iluminada e carga de presentes
    sobre o fundo preto puro, sem piso cinza embaixo.
    """
  pts = []
  add = pts.append

  # 1. Corpo do trenó (casco vermelho curvo com borda dourada)
  sled_y_top = -0.8
  sled_y_bot = 1.35
  y_steps = 22
  for iy in range(y_steps + 1):
    t = iy / y_steps
    y = sled_y_top + t * (sled_y_bot - sled_y_top)
    # Alarga levemente na traseira (-z) e afina na frente (+z)
    half_w = 1.45 + 0.35 * sin(t * pi)
    z_steps = 36
    for iz in range(z_steps + 1):
      u = -1.0 + 2.0 * iz / z_steps  # -1 = traseira, +1 = frente
      z = u * 4.4
      # Curva de subida na frente do trenó
      front_lift = 1.15 * max(0.0, u - 0.55) ** 2.1
      # Curva lateral da casca
      curve_x = half_w * (1.0 - 0.25 * (t**1.6))
      for side in (-1.0, 1.0):
        x = side * curve_x
        yy = y - front_lift
        # Borda superior dourada
        if iy < 3:
          col = (255, 212, 62)
          sp = 0.85
        else:
          shade = 0.82 + 0.18 * (1.0 - abs(u) * 0.4)
          col = (int(222 * shade), int(34 * shade), int(48 * shade))
          sp = 0.35
        add((x, yy, z, side * 0.7, -0.25, 0.2 * u, col[0], col[1], col[2], sp, 0.25))

  # Fundo e traseira do trenó
  for ix in range(-12, 13):
    fx = ix / 12.0
    for iz in range(-28, 25):
      fz = iz / 28.0
      z = fz * 4.2
      lift = 1.15 * max(0.0, fz - 0.55) ** 2.1
      add((fx * 1.4, sled_y_bot - lift, z, 0.0, 1.0, 0.0, 145, 22, 32, 0.2, 0.22))

  # 2. Patins dourados / prateados embaixo do trenó + suportes
  for side in (-1.0, 1.0):
    rx = side * 1.55
    for k in range(65):
      u = -1.0 + 2.0 * k / 64.0
      rz = u * 4.9
      # Patim ergue na frente como lâmina de trenó
      ry = 2.05 - 0.85 * max(0.0, u - 0.65) ** 1.8
      add((rx, ry, rz, side * 0.4, 0.9, 0.1, 245, 215, 85, 0.88, 0.45))

    # 3 suportes verticais unindo a casca ao patim
    for sz in (-2.8, 0.0, 2.6):
      for step in range(8):
        f = step / 7.0
        sy = 1.25 + f * 0.80
        add((rx, sy, sz, side * 0.8, 0.0, 0.0, 235, 195, 70, 0.75, 0.35))

  # 4. Pilha de presentes dentro do trenó
  cargo = [
      (-0.55, -1.25, -1.6, 0.75, 0.52, 0.75, (42, 128, 245), (255, 224, 65)),
      (0.55, -1.20, -1.2, 0.68, 0.48, 0.68, (245, 158, 11), (255, 248, 230)),
      (-0.35, -1.32, 0.5, 0.82, 0.58, 0.82, (156, 56, 225), (255, 224, 65)),
      (0.45, -1.18, 1.6, 0.62, 0.44, 0.62, (22, 182, 148), (255, 224, 65)),
      (0.05, -2.02, -0.5, 0.58, 0.40, 0.58, (236, 72, 153), (255, 224, 65)),
  ]
  for gx, gy, gz, hw, hh, hd, bcol, rcol in cargo:
    add_box(add, gx, gy, gz, hw, hh, hd, bcol, rcol, grid=8)
    # Laço no topo
    for ib in range(14):
      th = 2.0 * pi * ib / 14
      lr = 0.25 * (0.65 + 0.35 * abs(cos(2.0 * th)))
      add((
          gx + lr * cos(th),
          gy - hh - 0.10,
          gz + lr * sin(th),
          0.0,
          -1.0,
          0.0,
          rcol[0],
          rcol[1],
          rcol[2],
          0.85,
          0.65,
      ))

  # 5. Rena natalina na frente do trenó (corpo, pescoço, cabeça, chifres e nariz vermelho)
  deer_z = 7.4
  # Corpo
  for i in range(28):
    u = -1.0 + 2.0 * i / 27.0
    bz = deer_z + u * 1.45
    br = 0.78 * sqrt(max(0.05, 1.0 - 0.55 * u * u))
    for j in range(22):
      th = 2.0 * pi * j / 22
      add((
          br * cos(th),
          0.35 + br * sin(th),
          bz,
          cos(th),
          sin(th),
          u * 0.3,
          155,
          92,
          48,
          0.25,
          0.28,
      ))

  # 4 pernas
  for lx_s in (-0.48, 0.48):
    for lz_s in (deer_z - 0.95, deer_z + 0.95):
      for step in range(12):
        f = step / 11.0
        ly = 0.85 + f * 1.25
        add_sphere(add, lx_s, ly, lz_s, 0.16, (132, 74, 36), steps=6, spec=0.2)

  # Pescoço e cabeça
  for step in range(12):
    f = step / 11.0
    ny = 0.10 - f * 1.55
    nz = deer_z + 1.15 + f * 0.75
    add_sphere(add, 0.0, ny, nz, 0.44 - 0.08 * f, (158, 95, 50), steps=7, spec=0.25)

  head_y = -1.65
  head_z = deer_z + 2.15
  add_sphere(add, 0.0, head_y, head_z, 0.48, (165, 100, 54), steps=8, spec=0.3)
  # Focinho
  add_sphere(add, 0.0, head_y + 0.14, head_z + 0.52, 0.28, (142, 84, 44), steps=7, spec=0.3)
  # Nariz vermelho brilhante
  add_sphere(add, 0.0, head_y + 0.10, head_z + 0.80, 0.14, (255, 45, 55), steps=6, spec=0.95, amb=0.75)

  # Chifres ramificados
  for side in (-1.0, 1.0):
    for step in range(10):
      f = step / 9.0
      ax = side * (0.25 + 0.65 * f)
      ay = head_y - 0.35 - 0.95 * f
      az = head_z - 0.10 - 0.25 * f
      add_sphere(add, ax, ay, az, 0.08, (225, 195, 145), steps=5, spec=0.4, amb=0.4)
      if step in (4, 7):
        for b in range(5):
          bf = b / 4.0
          add_sphere(
              add,
              ax + side * 0.35 * bf,
              ay - 0.35 * bf,
              az + 0.15 * bf,
              0.06,
              (225, 195, 145),
              steps=4,
              spec=0.4,
              amb=0.4,
          )

  return pts


def build_dynamic_lights(phase):
  """Guirlanda de luzes quentes ao longo do trenó e coleira da rena."""
  lights = []
  add = lights.append
  palette = [
      (255, 224, 85),
      (255, 72, 88),
      (85, 212, 255),
      (255, 165, 55),
  ]
  for k in range(32):
    u = k / 31.0
    z = -3.8 + u * 8.2
    x = 1.52 * cos(u * 6.0 * pi + phase * 0.25)
    y = -0.35 + 0.65 * sin(u * 6.0 * pi + phase * 0.25)
    tw = 0.55 + 0.45 * sin(phase * 5.2 + k * 1.6)
    pr, pg, pb = palette[k % len(palette)]
    add((
        x,
        y,
        z,
        0.0,
        -1.0,
        0.0,
        min(255, int(pr * tw)),
        min(255, int(pg * tw)),
        min(255, int(pb * tw)),
        0.8,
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

  lx, ly, lz = -0.55, -0.68, -0.48
  llen = sqrt(lx * lx + ly * ly + lz * lz)
  lx, ly, lz = lx / llen, ly / llen, lz / llen

  hx, hy, hz = lx, ly, lz - 1.0
  hlen = sqrt(hx * hx + hy * hy + hz * hz) or 1.0
  hx, hy, hz = hx / hlen, hy / hlen, hz / hlen

  ca, sa = cos(angle), sin(angle)
  fov = 29.0
  cam_z = 24.0

  # Centro em Z próximo ao meio entre trenó (z~0) e rena (z~7.8)
  pivot_z = 3.2
  scene_center_y = -0.25
  cx_scr = w * 0.5
  cy_scr = h * 0.5
  base_scale = min(w / 34.0, h / 16.5)
  scale_k = fov * base_scale * 0.76

  for point_cloud in (static_pts, dyn_pts):
    for px, py, pz, nx, ny, nz, br, bg, bb, spec, amb in point_cloud:
      dz_p = pz - pivot_z
      rx = px * ca + dz_p * sa
      rz = -px * sa + dz_p * ca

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