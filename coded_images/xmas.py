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


def add_sphere(
    add,
    cx,
    cy,
    cz,
    rad,
    col,
    steps=14,
    spec=0.65,
    amb=0.35,
    bump_amp=0.0,
    bump_freq=8.0,
):
  cr, cg, cb = col
  for i in range(steps + 1):
    phi = pi * (i / steps) - pi * 0.5
    cp, sp = cos(phi), sin(phi)
    for j in range(steps * 2):
      lam = 2.0 * pi * j / (steps * 2)
      ux = cp * cos(lam)
      uy = sp
      uz = cp * sin(lam)
      bump = 1.0
      if bump_amp > 0.0:
        bump = 1.0 + bump_amp * sin(bump_freq * lam + phi * 5.0) * cos(
            bump_freq * phi
        )
      r_eff = rad * bump
      add((
          cx + r_eff * ux,
          cy + r_eff * uy,
          cz + r_eff * uz,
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
    Boneco de neve 3D hiper detalhado ocupando bem o quadro:
    3 bolas de neve texturizadas, cartola com faixa vermelha, cachecol com franjas,
    nariz de cenoura cônico, olhos e botoes de carvão, braços de galho ramificados
    e um presente ao lado no fundo preto puro com neve caindo.
    """
  pts = []
  add = pts.append

  # 1. Tres esferas principais do boneco de neve (base, tronco, cabeça)
  # y negativo = cima, y positivo = baixo
  add_sphere(
      add,
      0.0,
      3.45,
      0.0,
      2.55,
      (215, 232, 255),
      steps=18,
      spec=0.55,
      amb=0.36,
      bump_amp=0.025,
      bump_freq=9.0,
  )
  add_sphere(
      add,
      0.0,
      0.25,
      0.0,
      1.85,
      (222, 238, 255),
      steps=16,
      spec=0.60,
      amb=0.38,
      bump_amp=0.022,
      bump_freq=10.0,
  )
  add_sphere(
      add,
      0.0,
      -2.25,
      0.0,
      1.32,
      (230, 244, 255),
      steps=15,
      spec=0.65,
      amb=0.40,
      bump_amp=0.018,
      bump_freq=11.0,
  )

  # 2. Cartola preta com aba larga e faixa vermelha festiva
  hat_y_brim = -3.35
  # Aba da cartola
  for ir in range(1, 12):
    rr = 1.68 * (ir / 11.0)
    steps = max(24, int(rr * 24))
    for ia in range(steps):
      th = 2.0 * pi * ia / steps
      add((
          rr * cos(th),
          hat_y_brim,
          rr * sin(th),
          0.0,
          -1.0,
          0.0,
          48,
          52,
          64,
          0.70,
          0.25,
      ))

  # Copa cilíndrica da cartola + faixa vermelha na base da copa
  for iy in range(18):
    t = iy / 17.0
    hy = hat_y_brim - t * 1.45
    on_band = t < 0.22
    for ia in range(36):
      th = 2.0 * pi * ia / 36
      hr = 0.96 * (1.0 + 0.04 * (1.0 - t))
      if on_band:
        col = (225, 38, 52)
        sp = 0.75
        amb = 0.35
      else:
        col = (52, 56, 70)
        sp = 0.72
        amb = 0.24
      add((
          hr * cos(th),
          hy,
          hr * sin(th),
          cos(th),
          0.0,
          sin(th),
          col[0],
          col[1],
          col[2],
          sp,
          amb,
      ))

  # Topo da cartola
  for ir in range(1, 8):
    rr = 0.96 * (ir / 7.0)
    for ia in range(28):
      th = 2.0 * pi * ia / 28
      add((
          rr * cos(th),
          hat_y_brim - 1.45,
          rr * sin(th),
          0.0,
          -1.0,
          0.0,
          56,
          60,
          76,
          0.75,
          0.26,
      ))

  # 3. Cachecol vermelho com listras douradas e ponta caindo na frente
  scarf_y = -1.12
  for ia in range(44):
    th = 2.0 * pi * ia / 44
    stripe = int((ia * 6) / 44) % 2 == 1
    for ih in range(7):
      sy = scarf_y + (ih - 3) * 0.075
      sr = 1.44 + 0.05 * sin(th * 4.0)
      if stripe:
        col = (250, 200, 45)
        sp = 0.65
      else:
        col = (222, 36, 50)
        sp = 0.35
      add((
          sr * cos(th),
          sy,
          sr * sin(th),
          cos(th),
          0.0,
          sin(th),
          col[0],
          col[1],
          col[2],
          sp,
          0.32,
      ))

  # Faixa do cachecol caindo para frente e para baixo
  for step in range(20):
    f = step / 19.0
    fy = scarf_y + f * 1.95
    fz = 1.38 + 0.22 * sin(f * 3.5)
    for ix in range(-6, 7):
      fx = 0.42 + (ix / 6.0) * 0.34
      is_fringe = f > 0.85 and abs(ix) % 2 == 0
      col = (250, 200, 45) if (step % 5 in (2, 3)) else (222, 36, 50)
      if not is_fringe or step < 19:
        add((
            fx,
            fy,
            fz,
            0.0,
            0.0,
            1.0,
            col[0],
            col[1],
            col[2],
            0.35,
            0.32,
        ))

  # 4. Nariz de cenoura cônico (apontando para +Z)
  nose_y = -2.22
  nose_z_base = 1.24
  for iz in range(18):
    t = iz / 17.0
    nz = nose_z_base + t * 1.05
    nr = 0.22 * (1.0 - 0.82 * t)
    for ia in range(16):
      th = 2.0 * pi * ia / 16
      ring = 0.90 + 0.10 * sin(iz * 2.2)
      add((
          nr * ring * cos(th),
          nose_y + nr * ring * sin(th),
          nz,
          cos(th),
          sin(th),
          0.25,
          int(248 * ring),
          int(116 * ring),
          int(28 * ring),
          0.45,
          0.32,
      ))

  # 5. Olhos e sorriso de carvão
  for side in (-1.0, 1.0):
    add_sphere(
        add,
        side * 0.42,
        -2.55,
        1.18,
        0.13,
        (32, 35, 42),
        steps=7,
        spec=0.85,
        amb=0.25,
    )

  for k in range(-3, 4):
    ang_s = (k / 3.0) * 0.65
    sx = 0.72 * sin(ang_s)
    sy = -1.78 + 0.22 * (k * k / 9.0)
    sz = 0.72 * cos(ang_s) * 1.65
    add_sphere(
        add, sx, sy, sz, 0.09, (32, 35, 42), steps=6, spec=0.80, amb=0.25
    )

  # 6. Botões de carvão no tronco
  for by, bz in ((-0.45, 1.82), (0.35, 1.86), (1.15, 1.72)):
    add_sphere(
        add, 0.0, by, bz, 0.16, (30, 34, 40), steps=7, spec=0.85, amb=0.25
    )

  # 7. Braços de galho ramificados nos dois lados
  for side in (-1.0, 1.0):
    # Galho principal subindo em ângulo
    for step in range(24):
      f = step / 23.0
      bx = side * (1.65 + f * 2.45)
      by = 0.10 - f * 1.45 + 0.12 * sin(f * 5.0)
      bz = 0.10 * sin(f * 3.0)
      br = 0.17 * (1.0 - 0.55 * f)
      add_sphere(
          add, bx, by, bz, br, (124, 72, 36), steps=6, spec=0.20, amb=0.26
      )

      # Ramificações secundárias saindo do braço
      if step in (11, 17):
        for sub in range(9):
          sf = sub / 8.0
          sx = bx + side * sf * 0.95
          sy = by - sf * (0.85 if step == 11 else -0.55)
          sz = bz + (0.45 if step == 11 else -0.45) * sf
          add_sphere(
              add,
              sx,
              sy,
              sz,
              br * 0.68,
              (112, 64, 30),
              steps=5,
              spec=0.18,
              amb=0.25,
          )

  # 8. Presente festivo ao lado da base do boneco
  gx, gy, gz = 3.25, 4.95, 1.25
  hw, hh, hd = 0.95, 0.95, 0.95
  grid = 9
  for a in range(grid + 1):
    fa = -1.0 + 2.0 * a / grid
    for b in range(grid + 1):
      fb = -1.0 + 2.0 * b / grid
      is_rib = abs(fa) < 0.17 or abs(fb) < 0.17
      cr, cg, cb = (255, 222, 65) if is_rib else (45, 132, 245)
      sp = 0.80 if is_rib else 0.25
      faces = [
          (gx + fa * hw, gy + fb * hh, gz + hd, 0.0, 0.0, 1.0),
          (gx + fa * hw, gy + fb * hh, gz - hd, 0.0, 0.0, -1.0),
          (gx + hw, gy + fb * hh, gz + fa * hd, 1.0, 0.0, 0.0),
          (gx - hw, gy + fb * hh, gz + fa * hd, -1.0, 0.0, 0.0),
          (gx + fa * hw, gy - hh, gz + fb * hd, 0.0, -1.0, 0.0),
      ]
      for px, py, pz, nx, ny, nz in faces:
        add((px, py, pz, nx, ny, nz, cr, cg, cb, sp, 0.28))

  for ib in range(16):
    th = 2.0 * pi * ib / 16
    lr = 0.30 * (0.65 + 0.35 * abs(cos(2.0 * th)))
    add((
        gx + lr * cos(th),
        gy - hh - 0.12,
        gz + lr * sin(th),
        0.0,
        -1.0,
        0.0,
        255,
        222,
        65,
        0.85,
        0.65,
    ))

  return pts


def build_dynamic_lights(phase):
  """Pequenos brilhos cintilantes ao redor do chapéu e cachecol."""
  lights = []
  add = lights.append
  for k in range(24):
    u = k / 24.0
    ang = u * 2.0 * pi + phase * 0.35
    r = 1.85 + 0.15 * sin(phase * 3.0 + k)
    lx = r * cos(ang)
    ly = -3.35 + 0.45 * sin(u * 6.0 * pi + phase)
    lz = r * sin(ang)
    tw = 0.55 + 0.45 * sin(phase * 5.0 + k * 1.7)
    add((
        lx,
        ly,
        lz,
        cos(ang),
        0.0,
        sin(ang),
        min(255, int(255 * tw)),
        min(255, int(230 * tw)),
        min(255, int(120 * tw)),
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
  cam_z = 21.0

  # Centro vertical real entre o topo da cartola (-4.8) e a base do boneco (6.0) -> ~ +0.55
  scene_center_y = 0.55
  cx_scr = w * 0.5
  cy_scr = h * 0.5

  # Escala ampla para pegar quase o CMD inteiro sem estourar
  base_scale = min(w / 26.0, h / 12.2)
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
            [
                rng.uniform(0, w - 1),
                rng.uniform(0, h - 1),
                "." if i % 2 == 0 else "*",
            ]
            for i in range(max(45, (w * h) // 65))
        ]

      if last_dyn < 0.0 or abs(phase - last_dyn) >= 0.14:
        dyn_pts = build_dynamic_lights(phase)
        last_dyn = phase

      sys.stdout.write(
          render_frame(static_pts, dyn_pts, angle, phase, snow, w, h)
      )
      sys.stdout.flush()

      angle = (angle + 0.075) % (2.0 * pi)
      phase += 0.075

      step = 0.028  # era 0.075 -> gira bem mais devagar
      angle = (angle + step) % (2.0 * pi)
      phase += step

      for fl in snow:
        fl[1] += 0.14  # neve caindo mais devagar
        fl[0] += 0.07 * sin(phase + fl[1] * 0.22)
        if fl[1] >= h - 1 or fl[0] < 0 or fl[0] >= w:
          fl[1] = 0.0
          fl[0] = rng.uniform(0, max(1, w - 1))

      time.sleep(0.02)
  except KeyboardInterrupt:
    pass
  finally:
    sys.stdout.write("\033[?25h\033[0m\n")


if __name__ == "__main__":
  main()