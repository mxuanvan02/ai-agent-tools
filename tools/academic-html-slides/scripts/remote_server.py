#!/usr/bin/env python3
"""
Local Tailscale / Wi-Fi / Hotspot Remote-Control Server for Grade 12 AI Slides.
Zero third-party dependencies (Python 3 standard library only).

- Laptop opens http://127.0.0.1:8799/ (launcher + scannable QR code)
- Cover slide (Slide 01) shows a discreet corner QR that auto-hides once phone connects
- Prefers Tailscale private network (100.x.y.z) for hall security, with Wi-Fi / Hotspot fallback
- Phone scans QR code -> opens mirrored remote control (?role=remote)
- Tap right/left empty space -> next/previous beat or slide
- Tap any button/tab/table row/timer on phone -> executes synchronously on laptop
- Teacher Notes (Ghi chú GV) stay strictly private on the phone
"""

from __future__ import annotations

import argparse
import errno
import glob
import http.cookies
import http.server
import json
import os
import queue
import re
import secrets
import shutil
import socket
import socketserver
import subprocess
import sys
import threading
import time
import urllib.parse
import webbrowser
from typing import Dict, List, Optional, Tuple

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DEFAULT_PORT = 8799
_BENIGN_ERRNOS = {
    errno.EPIPE,
    errno.ECONNRESET,
    errno.ECONNABORTED,
    errno.ENOTCONN,
    getattr(errno, "ESHUTDOWN", 58),
    104,
    107,
}


def _is_benign_socket_err(exc: Optional[BaseException]) -> bool:
    if exc is None:
        return False
    if isinstance(exc, (BrokenPipeError, ConnectionResetError, ConnectionAbortedError, TimeoutError)):
        return True
    if isinstance(exc, OSError) and getattr(exc, "errno", None) in _BENIGN_ERRNOS:
        return True
    return False


def _normalize_ip(ip: str) -> str:
    ip = (ip or "").strip()
    if ip.startswith("::ffff:"):
        ip = ip[7:]
    return ip


def _is_tailscale_ip(ip: str) -> bool:
    ip = _normalize_ip(ip)
    parts = ip.split(".")
    if len(parts) != 4:
        return False
    try:
        nums = [int(p) for p in parts]
    except ValueError:
        return False
    return nums[0] == 100 and 64 <= nums[1] <= 127 and all(0 <= n <= 255 for n in nums)


def _is_loopback_ip(ip: str) -> bool:
    ip = _normalize_ip(ip)
    return ip.startswith("127.") or ip == "::1"


def get_tailscale_ip() -> Optional[str]:
    """Return the active Tailscale IPv4 address (100.64.0.0/10) if available."""
    exes: List[str] = []
    which_ts = shutil.which("tailscale")
    if which_ts:
        exes.append(which_ts)
    for cand in (
        "/opt/homebrew/bin/tailscale",
        "/usr/local/bin/tailscale",
        "/Applications/Tailscale.app/Contents/MacOS/Tailscale",
    ):
        if cand not in exes and os.path.isfile(cand):
            exes.append(cand)

    for exe in exes:
        try:
            out = subprocess.check_output(
                [exe, "ip", "-4"],
                text=True,
                stderr=subprocess.DEVNULL,
                timeout=1.5,
            )
            for line in out.splitlines():
                ip = _normalize_ip(line)
                if _is_tailscale_ip(ip):
                    return ip
        except Exception:
            pass

    # Fallback via ifconfig utun interfaces
    try:
        out = subprocess.check_output(["ifconfig"], text=True, stderr=subprocess.DEVNULL, timeout=1.5)
        for m in re.finditer(r"\binet\s+(\d+\.\d+\.\d+\.\d+)\b", out):
            ip = m.group(1)
            if _is_tailscale_ip(ip):
                return ip
    except Exception:
        pass
    return None


def get_lan_ip() -> str:
    """Return the active Wi-Fi or Personal Hotspot IPv4 address (excluding Tailscale)."""
    for target in (("192.0.2.1", 80), ("8.8.8.8", 80), ("1.1.1.1", 80)):
        sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        try:
            sock.settimeout(0.3)
            sock.connect(target)
            ip = _normalize_ip(sock.getsockname()[0])
            if ip and not ip.startswith("127.") and not _is_tailscale_ip(ip):
                return ip
        except OSError:
            pass
        finally:
            sock.close()

    # Offline fallback on macOS/Linux (including iPhone Hotspot bridge/en0)
    try:
        out = subprocess.check_output(["ifconfig"], text=True, stderr=subprocess.DEVNULL, timeout=1.5)
        candidates: List[str] = []
        for m in re.finditer(r"\binet\s+(\d+\.\d+\.\d+\.\d+)\b", out):
            ip = m.group(1)
            if not ip.startswith("127.") and not ip.startswith("169.254.") and not _is_tailscale_ip(ip):
                candidates.append(ip)
        for pref in ("172.20.10.", "192.168.", "10."):
            for ip in candidates:
                if ip.startswith(pref):
                    return ip
        if candidates:
            return candidates[0]
    except Exception:
        pass
    return "127.0.0.1"


# ============================================================================
# Offline ISO-18004 QR Code SVG Generator (Versions 1-6, Error Correction L)
# ============================================================================
_GF_EXP = [0] * 512
_GF_LOG = [0] * 256
_x = 1
for _i in range(255):
    _GF_EXP[_i] = _x
    _GF_LOG[_x] = _i
    _x <<= 1
    if _x & 0x100:
        _x ^= 0x11D
for _i in range(255, 512):
    _GF_EXP[_i] = _GF_EXP[_i - 255]


def _gf_mul(a: int, b: int) -> int:
    if a == 0 or b == 0:
        return 0
    return _GF_EXP[_GF_LOG[a] + _GF_LOG[b]]


def _rs_gen_poly(nsym: int) -> List[int]:
    g = [1]
    for i in range(nsym):
        nxt = [0] * (len(g) + 1)
        a = _GF_EXP[i]
        for j, coef in enumerate(g):
            nxt[j] ^= coef
            nxt[j + 1] ^= _gf_mul(coef, a)
        g = nxt
    return g


def _rs_encode(data: List[int], nsym: int) -> List[int]:
    gen = _rs_gen_poly(nsym)
    res = list(data) + [0] * nsym
    for i in range(len(data)):
        coef = res[i]
        if coef != 0:
            for j in range(1, len(gen)):
                res[i + j] ^= _gf_mul(gen[j], coef)
    return res[len(data):]


# (version, size, data_codewords, ec_per_block, num_blocks, align_coords)
_QR_VERSIONS = [
    (1, 21, 19, 7, 1, []),
    (2, 25, 34, 10, 1, [6, 18]),
    (3, 29, 55, 15, 1, [6, 22]),
    (4, 33, 80, 20, 1, [6, 26]),
    (5, 37, 108, 26, 1, [6, 30]),
    (6, 41, 136, 18, 2, [6, 34]),
]


def _bch_format(data5: int) -> int:
    d = data5 << 10
    g = 0x537
    for bit in range(14, 9, -1):
        if (d >> bit) & 1:
            d ^= g << (bit - 10)
    return ((data5 << 10) | d) ^ 0x5412


def _qr_matrix(text: str) -> List[List[int]]:
    raw = text.encode("utf-8")
    spec = None
    for cand in _QR_VERSIONS:
        # 4-bit mode + 8-bit len + payload + 4-bit terminator fits in data_codewords * 8
        if len(raw) + 2 <= cand[2]:
            spec = cand
            break
    if spec is None:
        raise ValueError("URL too long for QR Versions 1-6")

    ver, size, data_cw, ec_cw, nblocks, align = spec
    bits: List[int] = [0, 1, 0, 0]  # Byte mode (0100)
    for b in range(7, -1, -1):
        bits.append((len(raw) >> b) & 1)
    for byte in raw:
        for b in range(7, -1, -1):
            bits.append((byte >> b) & 1)
    for _ in range(min(4, data_cw * 8 - len(bits))):
        bits.append(0)
    while len(bits) % 8 != 0:
        bits.append(0)

    cw: List[int] = []
    for i in range(0, len(bits), 8):
        val = 0
        for j in range(8):
            val = (val << 1) | bits[i + j]
        cw.append(val)
    pad = [0xEC, 0x11]
    idx = 0
    while len(cw) < data_cw:
        cw.append(pad[idx % 2])
        idx += 1

    # Split into blocks and interleave (for v1-5 nblocks=1; for v6 equal 2 blocks of 68)
    bsize = data_cw // nblocks
    d_blocks = [cw[i * bsize : (i + 1) * bsize] for i in range(nblocks)]
    e_blocks = [_rs_encode(b, ec_cw) for b in d_blocks]
    stream: List[int] = []
    for i in range(bsize):
        for b in d_blocks:
            stream.append(b[i])
    for i in range(ec_cw):
        for b in e_blocks:
            stream.append(b[i])

    all_bits: List[int] = []
    for byte in stream:
        for b in range(7, -1, -1):
            all_bits.append((byte >> b) & 1)
    # Remainder bits: v2-v6 all have 7 remainder bits, v1 has 0
    rem = 0 if ver == 1 else 7
    all_bits.extend([0] * rem)

    # Function pattern setup: -1 = empty, 0 = white, 1 = black
    grid = [[-1] * size for _ in range(size)]
    func = [[False] * size for _ in range(size)]

    def set_func(r: int, c: int, v: int) -> None:
        if 0 <= r < size and 0 <= c < size:
            grid[r][c] = v
            func[r][c] = True

    def place_finder(r0: int, c0: int) -> None:
        for r in range(-1, 8):
            for c in range(-1, 8):
                rr, cc = r0 + r, c0 + c
                if not (0 <= rr < size and 0 <= cc < size):
                    continue
                if r == -1 or r == 7 or c == -1 or c == 7:
                    set_func(rr, cc, 0)
                elif r in (0, 6) or c in (0, 6) or (2 <= r <= 4 and 2 <= c <= 4):
                    set_func(rr, cc, 1)
                else:
                    set_func(rr, cc, 0)

    place_finder(0, 0)
    place_finder(0, size - 7)
    place_finder(size - 7, 0)

    for r0 in align:
        for c0 in align:
            if func[r0][c0]:
                continue
            for dr in range(-2, 3):
                for dc in range(-2, 3):
                    v = 1 if max(abs(dr), abs(dc)) in (0, 2) else 0
                    set_func(r0 + dr, c0 + dc, v)

    for i in range(8, size - 8):
        if not func[6][i]:
            set_func(6, i, 1 if i % 2 == 0 else 0)
        if not func[i][6]:
            set_func(i, 6, 1 if i % 2 == 0 else 0)

    set_func(4 * ver + 9, 8, 1)  # Dark module

    # Reserve format bits
    for i in range(9):
        if i != 6:
            set_func(8, i, 0)
            set_func(i, 8, 0)
    for i in range(8):
        set_func(8, size - 1 - i, 0)
        if i < 7:
            set_func(size - 1 - i, 8, 0)

    # Zig-zag place data bits
    bit_idx = 0
    col = size - 1
    up = True
    while col > 0:
        if col == 6:
            col -= 1
        rows = range(size - 1, -1, -1) if up else range(size)
        for r in rows:
            for dc in (0, -1):
                c = col + dc
                if not func[r][c]:
                    grid[r][c] = all_bits[bit_idx] if bit_idx < len(all_bits) else 0
                    bit_idx += 1
        col -= 2
        up = not up

    def mask_cond(m: int, r: int, c: int) -> bool:
        if m == 0: return (r + c) % 2 == 0
        if m == 1: return r % 2 == 0
        if m == 2: return c % 3 == 0
        if m == 3: return (r + c) % 3 == 0
        if m == 4: return ((r // 2) + (c // 3)) % 2 == 0
        if m == 5: return ((r * c) % 2) + ((r * c) % 3) == 0
        if m == 6: return (((r * c) % 2) + ((r * c) % 3)) % 2 == 0
        return (((r + c) % 2) + ((r * c) % 3)) % 2 == 0

    def apply_format(mat: List[List[int]], m: int) -> None:
        # ECC L = 01
        fmt = _bch_format((0b01 << 3) | m)
        bits15 = [(fmt >> i) & 1 for i in range(14, -1, -1)]
        coords1 = [(8, 0), (8, 1), (8, 2), (8, 3), (8, 4), (8, 5), (8, 7), (8, 8), (7, 8), (5, 8), (4, 8), (3, 8), (2, 8), (1, 8), (0, 8)]
        coords2 = [(size - 1, 8), (size - 2, 8), (size - 3, 8), (size - 4, 8), (size - 5, 8), (size - 6, 8), (size - 7, 8), (8, size - 8), (8, size - 7), (8, size - 6), (8, size - 5), (8, size - 4), (8, size - 3), (8, size - 2), (8, size - 1)]
        for k in range(15):
            r1, c1 = coords1[k]
            r2, c2 = coords2[k]
            mat[r1][c1] = bits15[k]
            mat[r2][c2] = bits15[k]

    def penalty(mat: List[List[int]]) -> int:
        p = 0
        for r in range(size):
            run = 1
            for c in range(1, size):
                if mat[r][c] == mat[r][c - 1]:
                    run += 1
                else:
                    if run >= 5: p += run - 2
                    run = 1
            if run >= 5: p += run - 2
        for c in range(size):
            run = 1
            for r in range(1, size):
                if mat[r][c] == mat[r - 1][c]:
                    run += 1
                else:
                    if run >= 5: p += run - 2
                    run = 1
            if run >= 5: p += run - 2
        for r in range(size - 1):
            for c in range(size - 1):
                s = mat[r][c] + mat[r + 1][c] + mat[r][c + 1] + mat[r + 1][c + 1]
                if s in (0, 4): p += 3
        pat1 = [1, 0, 1, 1, 1, 0, 1, 0, 0, 0, 0]
        pat2 = [0, 0, 0, 0, 1, 0, 1, 1, 1, 0, 1]
        for r in range(size):
            row = mat[r]
            for c in range(size - 10):
                sl = row[c : c + 11]
                if sl == pat1 or sl == pat2: p += 40
        for c in range(size):
            colv = [mat[r][c] for r in range(size)]
            for r in range(size - 10):
                sl = colv[r : r + 11]
                if sl == pat1 or sl == pat2: p += 40
        dark = sum(sum(r) for r in mat)
        pct = abs((dark * 100) / (size * size) - 50)
        p += int(pct // 5) * 10
        return p

    best_mat = None
    best_pen = 10**9
    for m in range(8):
        cand = [list(row) for row in grid]
        for r in range(size):
            for c in range(size):
                if not func[r][c] and mask_cond(m, r, c):
                    cand[r][c] ^= 1
        apply_format(cand, m)
        pen = penalty(cand)
        if pen < best_pen:
            best_pen = pen
            best_mat = cand
    assert best_mat is not None
    return best_mat


def make_qr_svg(url: str) -> str:
    mat = _qr_matrix(url)
    size = len(mat)
    quiet = 4
    dim = size + quiet * 2
    rects = [
        f'<rect x="{c + quiet}" y="{r + quiet}" width="1" height="1"/>'
        for r in range(size)
        for c in range(size)
        if mat[r][c] == 1
    ]
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {dim} {dim}" '
        f'width="240" height="240" shape-rendering="crispEdges">'
        f'<rect width="{dim}" height="{dim}" fill="#FFFFFF"/>'
        f'<g fill="#0F172A">{"".join(rects)}</g></svg>'
    )


# ============================================================================
# Deck Discovery
# ============================================================================
def discover_decks(root: str) -> List[Dict[str, str]]:
    patterns = [
        os.path.join(root, "bai-*.html"),
        os.path.join(root, "01_Slide_Bai_Giang", "Bai_*.html"),
        os.path.join(root, "Bai_*.html"),
    ]
    seen = set()
    files: List[str] = []
    for pat in patterns:
        for p in sorted(glob.glob(pat)):
            rel = os.path.relpath(p, root).replace(os.sep, "/")
            if rel not in seen:
                seen.add(rel)
                files.append(rel)
        if files:
            break

    decks: List[Dict[str, str]] = []
    for rel in files:
        full = os.path.join(root, rel)
        with open(full, encoding="utf-8") as f:
            head = f.read(4096)
        m = re.search(r"<title>(.*?)</title>", head, re.S | re.I)
        title = re.sub(r"\s+", " ", m.group(1)).strip() if m else rel
        decks.append({"path": rel, "title": title})
    return decks


# ============================================================================
# Client Bridge JS (/ _remote_bridge.js)
# ============================================================================
REMOTE_BRIDGE_JS = r"""
(function () {
  if (window.__aiRemoteInitialized) return;
  window.__aiRemoteInitialized = true;

  const params = new URLSearchParams(window.location.search);
  const role = params.get('role') === 'remote' ? 'remote' : 'screen';
  const senderId = role + '-' + Math.random().toString(36).slice(2, 9);
  const deckPath = decodeURIComponent(window.location.pathname.replace(/^\/+/, ''));

  let isApplyingRemote = false;
  let remoteDeckList = [];
  let es = null;

  function sendCmd(payload) {
    if (isApplyingRemote) return;
    fetch('/api/cmd', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(Object.assign({ sender: senderId, deck: deckPath }, payload))
    }).catch(() => {});
  }

  function getDomSelector(el) {
    if (!el || el === document.body) return null;
    if (el.id && document.querySelectorAll('#' + CSS.escape(el.id)).length === 1) {
      return '#' + CSS.escape(el.id);
    }
    const parts = [];
    let cur = el;
    while (cur && cur.nodeType === 1 && cur !== document.body) {
      if (cur.id && document.querySelectorAll('#' + CSS.escape(cur.id)).length === 1) {
        parts.unshift('#' + CSS.escape(cur.id));
        return parts.join(' > ');
      }
      const parent = cur.parentElement;
      if (!parent) break;
      const tag = cur.tagName.toLowerCase();
      const siblings = Array.from(parent.children).filter((c) => c.tagName === cur.tagName);
      if (siblings.length > 1) {
        const idx = siblings.indexOf(cur) + 1;
        parts.unshift(tag + ':nth-of-type(' + idx + ')');
      } else {
        parts.unshift(tag);
      }
      cur = parent;
    }
    return 'body > ' + parts.join(' > ');
  }

  function isLocalOnlyControl(el) {
    if (!el) return false;
    if (el.closest('.remote-local-only, #cover-remote-qr, #remote-qr-modal, #remote-top-bar, #notes-drawer')) return true;
    const id = el.id || '';
    if (id === 'notes-btn' || id === 'remote-notes-btn' || id === 'remote-qr-btn') return true;
    const oc = el.getAttribute('onclick') || '';
    if (oc.includes('toggleNotes') || oc.includes('toggleFullscreen')) return true;
    return false;
  }

  function flashStatus(connected) {
    const dot = document.getElementById('remote-conn-dot');
    const txt = document.getElementById('remote-conn-text');
    if (dot) dot.style.background = connected ? '#15803D' : '#DC2626';
    if (txt) txt.textContent = connected ? 'Đã nối Laptop' : 'Mất kết nối — đang nối lại';
  }

  function showTapRipple(dir) {
    let el = document.getElementById('remote-tap-ripple');
    if (!el) {
      el = document.createElement('div');
      el.id = 'remote-tap-ripple';
      document.body.appendChild(el);
    }
    el.textContent = dir === 'prev' ? '← Lùi' : 'Tiếp →';
    el.className = 'show ' + dir;
    clearTimeout(window.__tapRippleTimer);
    window.__tapRippleTimer = setTimeout(() => { el.className = ''; }, 360);
  }

  function syncToState(msg) {
    if (!msg) return;
    if (msg.deck && msg.deck !== deckPath) {
      window.location.href = '/' + msg.deck + '?role=' + role;
      return;
    }
    if (typeof goToSlide === 'function' && typeof msg.slide === 'number') {
      isApplyingRemote = true;
      try {
        if (currentIndex !== msg.slide) goToSlide(msg.slide);
        if (typeof setSlideBeat === 'function' && typeof msg.beat === 'number' && currentBeat !== msg.beat) {
          setSlideBeat(msg.slide, msg.beat);
        }
      } finally {
        isApplyingRemote = false;
      }
    }
  }

  function updateClientPresence(counts) {
    if (role !== 'screen' || !counts) return;
    const connected = (counts.remotes || 0) > 0;
    const cqr = document.getElementById('cover-remote-qr');
    if (cqr) cqr.classList.toggle('is-connected', connected);
    const qbtn = document.getElementById('remote-qr-btn');
    if (qbtn) qbtn.textContent = connected ? 'Điều khiển ĐT · Đã nối' : 'Điều khiển ĐT';
  }

  function handleIncoming(msg) {
    if (!msg) return;
    if (msg.type === 'clients') {
      updateClientPresence(msg);
      return;
    }
    if (msg.sender === senderId) return;
    if (msg.type === 'deck' && msg.deck && msg.deck !== deckPath) {
      window.location.href = '/' + msg.deck + '?role=' + role;
      return;
    }
    if (msg.deck && msg.deck !== deckPath) {
      window.location.href = '/' + msg.deck + '?role=' + role;
      return;
    }

    isApplyingRemote = true;
    try {
      if (msg.type === 'nav') {
        syncToState(msg);
      } else if (msg.type === 'click') {
        if (typeof msg.slideBefore === 'number' && typeof goToSlide === 'function' && currentIndex !== msg.slideBefore) {
          goToSlide(msg.slideBefore);
        }
        const target = msg.selector ? document.querySelector(msg.selector) : null;
        if (target && !isLocalOnlyControl(target)) {
          target.click();
        }
        if (typeof msg.slide === 'number' && typeof goToSlide === 'function' && currentIndex !== msg.slide) {
          goToSlide(msg.slide);
        }
        if (typeof msg.beat === 'number' && typeof setSlideBeat === 'function' && currentBeat !== msg.beat) {
          setSlideBeat(currentIndex, msg.beat);
        }
      }
    } finally {
      setTimeout(() => { isApplyingRemote = false; }, 10);
    }
  }

  function setupUI() {
    const style = document.createElement('style');
    style.textContent = `
      html, body { touch-action: manipulation; -webkit-tap-highlight-color: transparent; }
      #remote-tap-ripple {
        position: fixed; top: 50%; left: 50%; transform: translate(-50%, -50%) scale(0.92);
        background: rgba(15, 23, 42, 0.78); color: #FFFFFF; font-weight: 800; font-size: 20px;
        padding: 10px 22px; border-radius: 999px; pointer-events: none; opacity: 0;
        transition: opacity 0.16s ease, transform 0.16s ease; z-index: 9999;
      }
      #remote-tap-ripple.show { opacity: 1; transform: translate(-50%, -50%) scale(1); }
      #remote-qr-modal {
        display: none; position: fixed; inset: 0; background: rgba(15, 23, 42, 0.52);
        z-index: 9990; align-items: center; justify-content: center; padding: 20px;
      }
      #remote-qr-modal.open { display: flex; }
      .qr-card {
        background: #FFFFFF; border: 2px solid #0054A6; border-radius: 14px;
        padding: 20px 24px; max-width: 410px; width: 100%; text-align: center;
        box-shadow: 0 20px 50px rgba(15, 23, 42, 0.25); font-family: inherit;
      }
      .qr-card h3 { margin: 0 0 8px; color: #0054A6; font-size: 18px; font-weight: 800; }
      .qr-card p { margin: 6px 0; font-size: 13.5px; color: #334155; line-height: 1.45; }
      .qr-mode-badge {
        display: inline-block; padding: 4px 10px; border-radius: 999px; font-size: 12px;
        font-weight: 800; margin-bottom: 8px; background: #DCFCE7; color: #166534; border: 1px solid #86EFAC;
      }
      .qr-mode-badge.lan { background: #FEF3C7; color: #92400E; border-color: #FCD34D; }
      .qr-url { background: #EFF6FF; color: #0054A6; font-weight: 700; padding: 6px 10px; border-radius: 6px; font-size: 13px; word-break: break-all; margin: 8px 0; }
      .qr-toggle-btn {
        background: #F1F5F9; color: #0F172A; border: 1px solid #CBD5E1; border-radius: 8px;
        padding: 6px 12px; font-size: 12.5px; font-weight: 700; cursor: pointer; margin-top: 4px;
      }
      .qr-toggle-btn:hover { background: #E2E8F0; }
      #cover-remote-qr {
        position: absolute; right: 24px; bottom: 20px; z-index: 40;
        background: rgba(255, 255, 255, 0.96); border: 1.5px solid #CBD5E1;
        border-radius: 10px; padding: 7px 8px 6px; text-align: center;
        box-shadow: 0 4px 14px rgba(15, 23, 42, 0.08); cursor: pointer;
        transition: opacity 0.2s ease, transform 0.2s ease, border-color 0.15s ease;
      }
      #cover-remote-qr:hover { border-color: #0054A6; transform: translateY(-1px); }
      #cover-remote-qr.is-connected { display: none !important; }
      #cover-remote-qr img { display: block; width: 104px; height: 104px; border-radius: 4px; }
      #cover-remote-qr .cqr-label {
        margin-top: 3px; font-size: 10.5px; font-weight: 800; color: #0054A6;
        letter-spacing: 0.01em; line-height: 1.15; white-space: nowrap;
      }
      .is-fullscreen #remote-qr-btn { display: none; }
      body.remote-mode { display: flex; flex-direction: column; height: 100dvh; overflow: hidden; }
      body.remote-mode #stage-viewport {
        flex: 1 1 0 !important; width: 100%; height: auto !important; min-height: 0; position: relative;
      }
      body.remote-mode #presenter-bar {
        position: static !important; flex: 0 0 auto; width: 100%;
        height: auto !important; min-height: 44px; padding: 6px 8px !important;
        flex-wrap: wrap; gap: 5px; justify-content: center !important;
      }
      body.remote-mode .bar-group { flex-wrap: wrap; justify-content: center; gap: 4px; }
      body.remote-mode .bar-btn { padding: 5px 9px !important; font-size: 12.5px !important; min-height: 30px; }
      #remote-top-bar {
        flex: 0 0 auto; display: flex; align-items: center; justify-content: space-between;
        gap: 8px; padding: 6px 10px; background: #0054A6; color: #FFFFFF;
        font-size: 13px; font-weight: 700; z-index: 600;
      }
      #remote-deck-select {
        flex: 1 1 auto; min-width: 0; max-width: 55vw; padding: 4px 8px; border-radius: 6px;
        border: 1px solid rgba(255,255,255,0.45); background: #FFFFFF; color: #0F172A;
        font-size: 12.5px; font-weight: 700; font-family: inherit;
      }
      #remote-notes-btn {
        background: #F37021; color: #FFFFFF; border: none; border-radius: 6px;
        padding: 5px 10px; font-size: 12.5px; font-weight: 800; cursor: pointer; white-space: nowrap;
      }
      .remote-status { display: flex; align-items: center; gap: 5px; font-size: 12px; white-space: nowrap; }
      #remote-conn-dot { width: 8px; height: 8px; border-radius: 50%; background: #F59E0B; display: inline-block; }
      body.remote-mode #notes-drawer { top: 42px !important; bottom: auto !important; max-height: 55vh; overflow-y: auto; z-index: 700; }
      @media (max-width: 720px) {
        body.remote-mode #presenter-bar button[onclick*="toggleFullscreen"] { display: none; }
      }
    `;
    document.head.appendChild(style);

    if (role === 'screen') {
      const barGroups = document.querySelectorAll('#presenter-bar .bar-group');
      const rightGroup = barGroups[barGroups.length - 1];
      if (rightGroup) {
        const btn = document.createElement('button');
        btn.id = 'remote-qr-btn';
        btn.className = 'bar-btn remote-local-only';
        btn.textContent = 'Điều khiển ĐT';
        btn.onclick = () => {
          const modal = document.getElementById('remote-qr-modal');
          if (modal) modal.classList.toggle('open');
        };
        rightGroup.insertBefore(btn, rightGroup.firstChild);
      }

      const modal = document.createElement('div');
      modal.id = 'remote-qr-modal';
      modal.className = 'remote-local-only';
      modal.innerHTML = `
        <div class="qr-card">
          <h3>Quét mã để điều khiển từ điện thoại</h3>
          <div class="qr-mode-badge" id="qr-mode-badge">Đang kiểm tra mạng...</div>
          <img id="modal-qr-img" src="/api/qr.svg" alt="QR Code" style="width:210px;height:210px;border:1px solid #E2E8F0;border-radius:8px;margin:4px auto 6px;display:block;"/>
          <div class="qr-url" id="qr-url-text">Đang lấy địa chỉ mạng...</div>
          <button type="button" class="qr-toggle-btn remote-local-only" id="qr-mode-toggle" style="display:none;"></button>
          <p>Mã QR này chỉ hiện ở góc Trang bìa trước khi điện thoại kết nối; khi nối xong sẽ tự động ẩn để màn chiếu sạch đẹp.</p>
          <button class="act-btn primary remote-local-only" style="margin-top:8px;" onclick="document.getElementById('remote-qr-modal').classList.remove('open')">Đóng</button>
        </div>
      `;
      modal.addEventListener('click', (ev) => {
        if (ev.target === modal) modal.classList.remove('open');
      });
      document.body.appendChild(modal);

      const firstSlide = document.querySelector('#deck .slide');
      if (firstSlide) {
        const cqr = document.createElement('div');
        cqr.id = 'cover-remote-qr';
        cqr.className = 'remote-local-only';
        cqr.title = 'Quét bằng điện thoại để điều khiển slide (bấm để phóng to hoặc đổi mạng)';
        cqr.innerHTML = `
          <img id="cover-qr-img" src="/api/qr.svg" width="104" height="104" alt="QR Điều khiển" />
          <div class="cqr-label" id="cover-qr-label">Tailscale · ĐT</div>
        `;
        cqr.addEventListener('click', (ev) => {
          ev.stopPropagation();
          const m = document.getElementById('remote-qr-modal');
          if (m) m.classList.add('open');
        });
        firstSlide.appendChild(cqr);
      }

      let serverInfo = null;
      let currentQrMode = 'tailscale';

      function applyQrMode(mode) {
        currentQrMode = mode;
        const cImg = document.getElementById('cover-qr-img');
        const mImg = document.getElementById('modal-qr-img');
        const cLbl = document.getElementById('cover-qr-label');
        const urlEl = document.getElementById('qr-url-text');
        const badge = document.getElementById('qr-mode-badge');
        const toggleBtn = document.getElementById('qr-mode-toggle');
        const qrSrc = '/api/qr.svg?mode=' + encodeURIComponent(mode);
        if (cImg) cImg.src = qrSrc;
        if (mImg) mImg.src = qrSrc;
        if (cLbl) cLbl.textContent = mode === 'tailscale' ? 'Tailscale · ĐT' : 'Wi-Fi · ĐT';
        if (badge) {
          badge.className = 'qr-mode-badge' + (mode === 'lan' ? ' lan' : '');
          badge.textContent = mode === 'tailscale'
            ? 'Tailscale — Riêng tư, học sinh không quét được'
            : 'Wi-Fi / Hotspot — Kênh dự phòng nội bộ';
        }
        if (serverInfo && urlEl) {
          urlEl.textContent = mode === 'tailscale'
            ? (serverInfo.tailscale_url || serverInfo.remote_url)
            : (serverInfo.lan_url || serverInfo.remote_url);
        }
        if (toggleBtn && serverInfo) {
          if (serverInfo.has_both_modes) {
            toggleBtn.style.display = 'inline-block';
            toggleBtn.textContent = mode === 'tailscale'
              ? 'Đổi sang Wi-Fi / Hotspot dự phòng'
              : 'Quay lại Tailscale riêng tư';
          } else {
            toggleBtn.style.display = 'none';
          }
        }
      }

      const toggleBtnEl = document.getElementById('qr-mode-toggle');
      if (toggleBtnEl) {
        toggleBtnEl.addEventListener('click', () => {
          applyQrMode(currentQrMode === 'tailscale' ? 'lan' : 'tailscale');
        });
      }

      fetch('/api/info').then(r => r.json()).then(d => {
        serverInfo = d;
        applyQrMode(d.default_mode || 'lan');
        if (d.counts) updateClientPresence(d.counts);
      }).catch(() => {});
    } else {
      document.body.classList.add('remote-mode');
      const topBar = document.createElement('div');
      topBar.id = 'remote-top-bar';
      topBar.className = 'remote-local-only';
      topBar.innerHTML = `
        <div class="remote-status"><span id="remote-conn-dot"></span><span id="remote-conn-text">Đang nối...</span></div>
        <select id="remote-deck-select" aria-label="Chọn bài giảng"></select>
        <button id="remote-notes-btn" type="button" class="remote-local-only">Ghi chú GV</button>
      `;
      document.body.insertBefore(topBar, document.body.firstChild);
      document.getElementById('remote-notes-btn').addEventListener('click', () => {
        if (typeof toggleNotes === 'function') toggleNotes();
      });
      const sel = document.getElementById('remote-deck-select');
      sel.addEventListener('change', (ev) => {
        const nextDeck = ev.target.value;
        if (!nextDeck || nextDeck === deckPath) return;
        fetch('/api/cmd', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({ sender: senderId, type: 'deck', deck: nextDeck, slide: 0, beat: 0 })
        }).finally(() => {
          window.location.href = '/' + nextDeck + '?role=remote';
        });
      });

      fetch('/api/info').then(r => r.json()).then(d => {
        remoteDeckList = d.decks || [];
        sel.innerHTML = remoteDeckList.map((dk, i) => {
          const shortTitle = dk.title.length > 42 ? dk.title.slice(0, 42) + '…' : dk.title;
          const chosen = dk.path === deckPath ? 'selected' : '';
          return `<option value="${dk.path}" ${chosen}>${shortTitle}</option>`;
        }).join('');
      }).catch(() => {});

      if (typeof fitStage === 'function') {
        requestAnimationFrame(() => { fitStage(); });
        window.addEventListener('orientationchange', () => setTimeout(fitStage, 120));
      }
    }
  }

  function installInteractionHooks() {
    // Track swipe gestures on #stage-viewport for phone remote
    let touchStartX = null;
    let touchStartY = null;
    const vp = document.getElementById('stage-viewport');

    if (role === 'remote' && vp) {
      vp.addEventListener('touchstart', (ev) => {
        if (ev.touches.length !== 1) return;
        touchStartX = ev.touches[0].clientX;
        touchStartY = ev.touches[0].clientY;
      }, { passive: true });

      vp.addEventListener('touchend', (ev) => {
        if (touchStartX === null || ev.changedTouches.length !== 1) return;
        const dx = ev.changedTouches[0].clientX - touchStartX;
        const dy = ev.changedTouches[0].clientY - touchStartY;
        touchStartX = null; touchStartY = null;
        if (Math.abs(dx) > 55 && Math.abs(dx) > Math.abs(dy) * 1.5) {
          if (dx < 0 && typeof nextSlide === 'function') {
            nextSlide();
            showTapRipple('next');
            sendCmd({ type: 'nav', slide: currentIndex, beat: currentBeat });
          } else if (dx > 0 && typeof prevSlide === 'function') {
            prevSlide();
            showTapRipple('prev');
            sendCmd({ type: 'nav', slide: currentIndex, beat: currentBeat });
          }
        }
      }, { passive: true });
    }

    // Capture-phase click listener for BOTH interactive clicks and empty-space taps
    document.addEventListener('click', (ev) => {
      if (isApplyingRemote) return;
      const target = ev.target;
      if (!(target instanceof Element)) return;
      if (isLocalOnlyControl(target)) return;

      const interactive = target.closest(
        'button, a[href], [onclick], input, select, textarea, .act-btn, .bar-btn, .stage-chip, .ribbon-step, .p6-tab, .toc-item, tr[onclick]'
      );

      if (interactive) {
        if (isLocalOnlyControl(interactive)) return;
        const slideBefore = typeof currentIndex === 'number' ? currentIndex : 0;
        const selector = getDomSelector(interactive);
        const oc = interactive.getAttribute('onclick') || '';
        const isPureNav = oc.includes('nextSlide') || oc.includes('prevSlide') || interactive.classList.contains('toc-item');
        setTimeout(() => {
          if (isPureNav) {
            sendCmd({ type: 'nav', slide: currentIndex, beat: currentBeat });
          } else {
            sendCmd({ type: 'click', selector, slideBefore, slide: currentIndex, beat: currentBeat });
          }
        }, 0);
        return;
      }

      // On phone remote: tapping empty left/right space inside #stage-viewport moves slide/beat
      if (role === 'remote' && vp && vp.contains(target)) {
        if (target.closest('#toc-overlay, #notes-drawer, #presenter-bar, #remote-top-bar')) return;
        const rect = vp.getBoundingClientRect();
        const isLeft = ev.clientX < rect.left + rect.width * 0.40;
        if (isLeft && typeof prevSlide === 'function') {
          prevSlide();
          showTapRipple('prev');
          sendCmd({ type: 'nav', slide: currentIndex, beat: currentBeat });
        } else if (!isLeft && typeof nextSlide === 'function') {
          nextSlide();
          showTapRipple('next');
          sendCmd({ type: 'nav', slide: currentIndex, beat: currentBeat });
        }
      }
    }, true);

    // Sync keyboard arrow / space navigation from laptop back to phone
    document.addEventListener('keydown', (ev) => {
      if (isApplyingRemote) return;
      if (['ArrowRight', 'ArrowLeft', 'PageDown', 'PageUp', 'Space'].includes(ev.code)) {
        setTimeout(() => {
          sendCmd({ type: 'nav', slide: currentIndex, beat: currentBeat });
        }, 0);
      }
    });
  }

  function connectSSE() {
    es = new EventSource('/api/events?role=' + encodeURIComponent(role));
    es.onopen = () => {
      flashStatus(true);
      if (role === 'remote') {
        fetch('/api/state')
          .then((r) => r.json())
          .then((st) => syncToState(st))
          .catch(() => {});
      }
    };
    es.onerror = () => flashStatus(false);
    es.onmessage = (ev) => {
      try {
        const msg = JSON.parse(ev.data);
        handleIncoming(msg);
      } catch (_) {}
    };
  }

  setupUI();
  installInteractionHooks();

  // Pull current server state cleanly once loaded
  fetch('/api/state')
    .then((r) => r.json())
    .then((st) => {
      if (role === 'screen') {
        // Laptop opening a deck declares that deck active for /remote QR scans
        fetch('/api/cmd', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({ sender: senderId, type: 'nav', deck: deckPath, slide: currentIndex, beat: currentBeat })
        }).catch(() => {});
      } else if (st && st.deck === deckPath) {
        syncToState(st);
      }
      connectSSE();
    })
    .catch(() => connectSSE());
})();
"""


# ============================================================================
# Shared Runtime State & HTTP Server
# ============================================================================
class SyncHub:
    def __init__(self, root: str, port: int, lan_ip: str, tailscale_ip: Optional[str] = None):
        self.root = root
        self.port = port
        self.lan_ip = lan_ip
        self.tailscale_ip = tailscale_ip
        self.default_mode = "tailscale" if tailscale_ip else "lan"
        self.token = secrets.token_hex(2)
        self.decks = discover_decks(root)
        self.lock = threading.Lock()
        self.state = {
            "deck": self.decks[0]["path"] if self.decks else "",
            "slide": 0,
            "beat": 0,
            "seq": 0,
        }
        self.subscribers: List[Tuple[str, queue.Queue]] = []

    def has_both_modes(self) -> bool:
        return bool(
            self.tailscale_ip
            and self.lan_ip
            and self.lan_ip != "127.0.0.1"
            and self.lan_ip != self.tailscale_ip
        )

    def remote_url(self, mode: Optional[str] = None) -> str:
        use_mode = mode or self.default_mode
        ip = self.tailscale_ip if (use_mode == "tailscale" and self.tailscale_ip) else self.lan_ip
        return f"http://{ip}:{self.port}/remote?k={self.token}"

    def launcher_url(self) -> str:
        return f"http://127.0.0.1:{self.port}/"

    def is_authorized(self, client_ip: str, qs: dict, cookie_header: str) -> bool:
        if _is_loopback_ip(client_ip) or _is_tailscale_ip(client_ip):
            return True
        if qs and qs.get("k", [""])[0] == self.token:
            return True
        if cookie_header:
            try:
                ck = http.cookies.SimpleCookie()
                ck.load(cookie_header)
                if "ai_remote_k" in ck and ck["ai_remote_k"].value == self.token:
                    return True
            except Exception:
                pass
        return False

    def _counts_locked(self) -> Dict[str, int]:
        screens = sum(1 for r, _ in self.subscribers if r == "screen")
        remotes = sum(1 for r, _ in self.subscribers if r == "remote")
        return {"screens": screens, "remotes": remotes}

    def counts(self) -> Dict[str, int]:
        with self.lock:
            return self._counts_locked()

    def _broadcast_locked(self, data: str) -> None:
        dead: List[queue.Queue] = []
        for _, q in self.subscribers:
            try:
                q.put_nowait(data)
            except queue.Full:
                dead.append(q)
        if dead:
            self.subscribers = [(r, q) for r, q in self.subscribers if q not in dead]

    def broadcast_counts(self) -> None:
        with self.lock:
            c = self._counts_locked()
            data = json.dumps({"type": "clients", "screens": c["screens"], "remotes": c["remotes"]}, ensure_ascii=False)
            self._broadcast_locked(data)

    def subscribe(self, role: str) -> queue.Queue:
        q: queue.Queue = queue.Queue(maxsize=64)
        with self.lock:
            self.subscribers.append((role, q))
            c = self._counts_locked()
            data = json.dumps({"type": "clients", "screens": c["screens"], "remotes": c["remotes"]}, ensure_ascii=False)
            self._broadcast_locked(data)
        return q

    def unsubscribe(self, q: queue.Queue) -> None:
        with self.lock:
            before = len(self.subscribers)
            self.subscribers = [(r, sub_q) for r, sub_q in self.subscribers if sub_q is not q]
            if len(self.subscribers) != before:
                c = self._counts_locked()
                data = json.dumps({"type": "clients", "screens": c["screens"], "remotes": c["remotes"]}, ensure_ascii=False)
                self._broadcast_locked(data)

    def publish(self, payload: dict) -> dict:
        with self.lock:
            self.state["seq"] += 1
            if payload.get("deck"):
                self.state["deck"] = payload["deck"]
            if isinstance(payload.get("slide"), int):
                self.state["slide"] = payload["slide"]
            if isinstance(payload.get("beat"), int):
                self.state["beat"] = payload["beat"]
            msg = dict(payload)
            msg["seq"] = self.state["seq"]
            data = json.dumps(msg, ensure_ascii=False)
            self._broadcast_locked(data)
            return dict(self.state)

    def launcher_html(self) -> str:
        qr_svg = make_qr_svg(self.remote_url())
        counts = self.counts()
        has_both = self.has_both_modes()
        ts_url = self.remote_url("tailscale") if self.tailscale_ip else ""
        lan_url = self.remote_url("lan") if (self.lan_ip and self.lan_ip != "127.0.0.1") else ""
        badge_cls = "mode-badge" if self.default_mode == "tailscale" else "mode-badge lan"
        badge_txt = (
            f"Tailscale riêng tư ({self.tailscale_ip}) — Học sinh không quét được"
            if self.default_mode == "tailscale"
            else f"Wi-Fi / Hotspot nội bộ ({self.lan_ip})"
        )
        toggle_btn_html = (
            '<button type="button" id="launcher-mode-toggle" class="mode-toggle-btn">'
            + ("Đổi sang Wi-Fi / Hotspot dự phòng" if self.default_mode == "tailscale" else "Quay lại Tailscale riêng tư")
            + "</button>"
            if has_both
            else ""
        )
        cards = []
        for dk in self.decks:
            href = urllib.parse.quote(dk["path"]) + "?role=screen"
            cards.append(
                f'<a class="deck-card" href="/{href}">'
                f'<span class="deck-title">{dk["title"]}</span>'
                f'<span class="deck-go">Mở trên Laptop →</span></a>'
            )
        cards_html = "\n".join(cards) if cards else "<p>Không tìm thấy tệp slide nào trong thư mục hiện tại.</p>"
        return f"""<!DOCTYPE html>
<html lang="vi">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>Điều khiển Slide từ xa bằng Điện thoại — Academic HTML Slides</title>
  <style>
    * {{ box-sizing: border-box; }}
    body {{
      margin: 0; font-family: "Be Vietnam Pro", system-ui, -apple-system, sans-serif;
      background: #F8FAFC; color: #0F172A; line-height: 1.5;
    }}
    header {{
      background: #FFFFFF; border-bottom: 4px solid #F37021; padding: 18px 28px;
      display: flex; align-items: center; justify-content: space-between; gap: 16px;
    }}
    header h1 {{ margin: 0; font-size: 21px; font-weight: 800; color: #0054A6; }}
    header .sub {{ font-size: 13.5px; color: #475569; font-weight: 600; }}
    .status-pill {{
      background: #EFF6FF; border: 1.5px solid #BFDBFE; color: #0054A6;
      padding: 6px 14px; border-radius: 999px; font-size: 13px; font-weight: 700; white-space: nowrap;
    }}
    main {{
      max-width: 1080px; margin: 24px auto; padding: 0 20px;
      display: grid; grid-template-columns: 340px 1fr; gap: 22px; align-items: start;
    }}
    .panel {{
      background: #FFFFFF; border: 1.5px solid #CBD5E1; border-top: 4px solid #0054A6;
      border-radius: 12px; padding: 20px; box-shadow: 0 2px 10px rgba(15, 23, 42, 0.04);
    }}
    .qr-box {{ text-align: center; }}
    .qr-box svg {{ border: 1px solid #E2E8F0; border-radius: 10px; max-width: 100%; height: auto; }}
    .mode-badge {{
      display: inline-block; padding: 4px 10px; border-radius: 999px; font-size: 12px;
      font-weight: 800; margin-bottom: 10px; background: #DCFCE7; color: #166534; border: 1px solid #86EFAC;
    }}
    .mode-badge.lan {{ background: #FEF3C7; color: #92400E; border-color: #FCD34D; }}
    .mode-toggle-btn {{
      background: #F1F5F9; color: #0F172A; border: 1px solid #CBD5E1; border-radius: 8px;
      padding: 6px 12px; font-size: 12.5px; font-weight: 700; cursor: pointer; margin-bottom: 4px;
    }}
    .mode-toggle-btn:hover {{ background: #E2E8F0; }}
    .url-chip {{
      background: #EFF6FF; color: #0054A6; font-weight: 800; font-size: 13.5px;
      padding: 8px 10px; border-radius: 8px; word-break: break-all; margin: 10px 0;
    }}
    .tip {{
      background: #FFFBEB; border: 1px solid #F59E0B; border-radius: 8px;
      padding: 10px 12px; font-size: 13px; color: #92400E; text-align: left; margin-top: 10px;
    }}
    .deck-list {{ display: flex; flex-direction: column; gap: 10px; }}
    .deck-card {{
      display: flex; align-items: center; justify-content: space-between; gap: 12px;
      padding: 13px 16px; border: 1.5px solid #CBD5E1; border-radius: 10px;
      background: #FFFFFF; color: #0F172A; text-decoration: none; font-weight: 700; font-size: 15px;
      transition: border-color 0.15s, background 0.15s;
    }}
    .deck-card:hover {{ border-color: #0054A6; background: #EFF6FF; }}
    .deck-go {{ color: #0054A6; font-weight: 800; white-space: nowrap; font-size: 14px; }}
    .guide-list {{ margin: 12px 0 0; padding-left: 18px; font-size: 13.5px; color: #334155; }}
    .guide-list li {{ margin-bottom: 5px; }}
    @media (max-width: 820px) {{ main {{ grid-template-columns: 1fr; }} }}
  </style>
</head>
<body>
  <header>
    <div>
      <h1>Trung tâm Điều khiển Slide từ xa — Academic HTML Slides</h1>
      <div class="sub">Laptop chiếu toàn màn hình · Điện thoại quét QR để điều khiển không cần cài ứng dụng</div>
    </div>
    <div class="status-pill" id="client-counts">Màn chiếu: {counts["screens"]} · Điện thoại: {counts["remotes"]}</div>
  </header>
  <main>
    <section class="panel qr-box">
      <h2 style="margin:0 0 8px; font-size:17px; color:#0054A6;">1. Quét QR bằng Điện thoại</h2>
      <div class="{badge_cls}" id="launcher-mode-badge">{badge_txt}</div>
      <div id="launcher-qr-holder">{qr_svg}</div>
      <div class="url-chip" id="launcher-url-chip">{self.remote_url()}</div>
      {toggle_btn_html}
      <div class="tip">
        <strong>Mẹo hội trường:</strong> Khi bật <strong>Tailscale</strong> trên cả Laptop và Điện thoại, thầy có thể quét luôn <strong>mã QR nhỏ ở góc dưới-phải Trang bìa Slide 01</strong> mà học sinh vẫn không vào được. Nếu hội trường mất Internet, chuyển sang <strong>Hotspot</strong> rồi đổi nút bên trên.
      </div>
    </section>

    <section class="panel">
      <h2 style="margin:0 0 12px; font-size:17px; color:#0054A6;">2. Chọn Bài giảng mở trên Laptop</h2>
      <div class="deck-list">
        {cards_html}
      </div>
      <ul class="guide-list">
        <li><strong>Quét trực tiếp trên Trang bìa (Slide 01):</strong> Ngay góc dưới-phải trang bìa có sẵn ô QR gọn; khi điện thoại kết nối thành công, ô QR tự động ẩn để trang chiếu sạch đẹp.</li>
        <li><strong>Chạm khoảng trống bên phải / trái</strong> trên điện thoại để <strong>Tiếp / Lùi</strong> từng nhịp mở đáp án hoặc đổi slide.</li>
        <li><strong>Chạm trực tiếp vào mọi nút</strong> trên slide (<em>Hiện kết quả, Tình huống A/D, Đồng hồ, Mục lục</em>) — Laptop tự bấm khớp ngay tức thì.</li>
        <li><strong>Ghi chú GV</strong> trên điện thoại chỉ hiện riêng trên tay anh, không bao giờ lộ lên màn chiếu.</li>
      </ul>
    </section>
  </main>
  <script>
    let curMode = {json.dumps(self.default_mode)};
    const urls = {{ tailscale: {json.dumps(ts_url)}, lan: {json.dumps(lan_url)} }};
    const badges = {{
      tailscale: {json.dumps(f"Tailscale riêng tư ({self.tailscale_ip}) — Học sinh không quét được" if self.tailscale_ip else "")},
      lan: {json.dumps(f"Wi-Fi / Hotspot nội bộ ({self.lan_ip})")}
    }};
    const toggleBtn = document.getElementById('launcher-mode-toggle');
    if (toggleBtn) {{
      toggleBtn.addEventListener('click', () => {{
        curMode = curMode === 'tailscale' ? 'lan' : 'tailscale';
        fetch('/api/qr.svg?mode=' + curMode).then(r => r.text()).then(svg => {{
          document.getElementById('launcher-qr-holder').innerHTML = svg;
        }}).catch(() => {{}});
        document.getElementById('launcher-url-chip').textContent = urls[curMode] || urls.lan;
        const b = document.getElementById('launcher-mode-badge');
        b.className = 'mode-badge' + (curMode === 'lan' ? ' lan' : '');
        b.textContent = badges[curMode];
        toggleBtn.textContent = curMode === 'tailscale' ? 'Đổi sang Wi-Fi / Hotspot dự phòng' : 'Quay lại Tailscale riêng tư';
      }});
    }}
    setInterval(() => {{
      fetch('/api/info').then(r => r.json()).then(d => {{
        const el = document.getElementById('client-counts');
        if (el && d.counts) el.textContent = `Màn chiếu: ${{d.counts.screens}} · Điện thoại: ${{d.counts.remotes}}`;
      }}).catch(() => {{}});
    }}, 2500);
  </script>
</body>
</html>"""


class ThreadedHTTPServer(socketserver.ThreadingMixIn, http.server.HTTPServer):
    daemon_threads = True
    allow_reuse_address = True

    def handle_error(self, request, client_address) -> None:
        _, exc, _ = sys.exc_info()
        if _is_benign_socket_err(exc):
            return
        super().handle_error(request, client_address)


def make_handler(hub: SyncHub):
    class RemoteHandler(http.server.BaseHTTPRequestHandler):
        protocol_version = "HTTP/1.1"

        def log_message(self, format: str, *args) -> None:
            return

        def handle(self) -> None:
            try:
                super().handle()
            except Exception as exc:
                if _is_benign_socket_err(exc):
                    return
                raise

        def send_bytes(self, status: int, content_type: str, body: bytes) -> None:
            self.close_connection = True
            self.send_response(status)
            self.send_header("Content-Type", content_type)
            self.send_header("Content-Length", str(len(body)))
            self.send_header("Cache-Control", "no-store")
            self.send_header("Connection", "close")
            self.end_headers()
            self.wfile.write(body)

        def do_GET(self) -> None:
            parsed = urllib.parse.urlparse(self.path)
            path = urllib.parse.unquote(parsed.path)
            qs = urllib.parse.parse_qs(parsed.query)

            if path == "/" or path == "/index.html":
                self.send_bytes(200, "text/html; charset=utf-8", hub.launcher_html().encode("utf-8"))
                return

            if path == "/remote":
                if not hub.is_authorized(self.client_address[0], qs, self.headers.get("Cookie", "")):
                    self.send_bytes(403, "text/plain; charset=utf-8", b"Forbidden: scan QR code on cover slide")
                    return
                with hub.lock:
                    cur = hub.state["deck"]
                loc = "/" + urllib.parse.quote(cur) + "?role=remote"
                self.close_connection = True
                self.send_response(302)
                self.send_header("Location", loc)
                self.send_header("Set-Cookie", f"ai_remote_k={hub.token}; Path=/; SameSite=Lax")
                self.send_header("Content-Length", "0")
                self.send_header("Connection", "close")
                self.end_headers()
                return

            if path == "/_remote_bridge.js":
                self.send_bytes(200, "application/javascript; charset=utf-8", REMOTE_BRIDGE_JS.encode("utf-8"))
                return

            if path == "/api/qr.svg":
                req_mode = qs.get("mode", [None])[0] if qs else None
                if req_mode not in ("tailscale", "lan"):
                    req_mode = None
                svg = make_qr_svg(hub.remote_url(req_mode))
                self.send_bytes(200, "image/svg+xml; charset=utf-8", svg.encode("utf-8"))
                return

            if path == "/api/state":
                with hub.lock:
                    data = json.dumps(hub.state, ensure_ascii=False).encode("utf-8")
                self.send_bytes(200, "application/json; charset=utf-8", data)
                return

            if path == "/api/info":
                ts_url = hub.remote_url("tailscale") if hub.tailscale_ip else None
                lan_url = hub.remote_url("lan") if (hub.lan_ip and hub.lan_ip != "127.0.0.1") else None
                info = {
                    "tailscale_ip": hub.tailscale_ip,
                    "lan_ip": hub.lan_ip,
                    "default_mode": hub.default_mode,
                    "remote_url": hub.remote_url(),
                    "tailscale_url": ts_url,
                    "lan_url": lan_url,
                    "has_both_modes": hub.has_both_modes(),
                    "port": hub.port,
                    "launcher_url": hub.launcher_url(),
                    "decks": hub.decks,
                    "counts": hub.counts(),
                }
                self.send_bytes(200, "application/json; charset=utf-8", json.dumps(info, ensure_ascii=False).encode("utf-8"))
                return

            if path == "/api/events":
                role = (qs.get("role", ["screen"])[0]) if qs else "screen"
                if role == "remote" and not hub.is_authorized(
                    self.client_address[0], qs, self.headers.get("Cookie", "")
                ):
                    self.send_bytes(403, "text/plain; charset=utf-8", b"Forbidden: scan QR code on cover slide")
                    return
                self.close_connection = True
                self.send_response(200)
                self.send_header("Content-Type", "text/event-stream; charset=utf-8")
                self.send_header("Cache-Control", "no-cache")
                self.send_header("Connection", "keep-alive")
                self.end_headers()
                if role == "remote":
                    print(f"[+] Dien thoai da ket noi ({self.client_address[0]})")
                    sys.stdout.flush()
                q = hub.subscribe(role)
                try:
                    self.wfile.write(b": connected\n\n")
                    self.wfile.flush()
                    while True:
                        try:
                            msg = q.get(timeout=15)
                            self.wfile.write(f"data: {msg}\n\n".encode("utf-8"))
                            self.wfile.flush()
                        except queue.Empty:
                            self.wfile.write(b": ping\n\n")
                            self.wfile.flush()
                except (BrokenPipeError, ConnectionResetError, OSError):
                    pass
                finally:
                    hub.unsubscribe(q)
                return

            # Static files inside hub.root (slides & assets)
            rel = path.lstrip("/")
            full = os.path.realpath(os.path.join(hub.root, rel))
            if not full.startswith(os.path.realpath(hub.root) + os.sep) or not os.path.isfile(full):
                self.send_bytes(404, "text/plain; charset=utf-8", b"Not Found")
                return

            if full.endswith(".html"):
                with open(full, "r", encoding="utf-8") as f:
                    html = f.read()
                if "</body>" in html:
                    html = html.replace("</body>", '  <script src="/_remote_bridge.js"></script>\n</body>', 1)
                else:
                    html += '\n<script src="/_remote_bridge.js"></script>\n'
                self.send_bytes(200, "text/html; charset=utf-8", html.encode("utf-8"))
                return

            ctype = "application/octet-stream"
            if full.endswith(".svg"): ctype = "image/svg+xml"
            elif full.endswith(".png"): ctype = "image/png"
            elif full.endswith(".jpg") or full.endswith(".jpeg"): ctype = "image/jpeg"
            elif full.endswith(".css"): ctype = "text/css; charset=utf-8"
            elif full.endswith(".js"): ctype = "application/javascript; charset=utf-8"

            with open(full, "rb") as f:
                data = f.read()
            self.send_bytes(200, ctype, data)

        def do_POST(self) -> None:
            parsed = urllib.parse.urlparse(self.path)
            if parsed.path != "/api/cmd":
                self.send_bytes(404, "text/plain; charset=utf-8", b"Not Found")
                return
            qs = urllib.parse.parse_qs(parsed.query)
            if not hub.is_authorized(self.client_address[0], qs, self.headers.get("Cookie", "")):
                self.send_bytes(403, "application/json; charset=utf-8", b'{"error":"forbidden"}')
                return
            length = int(self.headers.get("Content-Length", "0") or 0)
            raw = self.rfile.read(length) if length > 0 else b"{}"
            try:
                payload = json.loads(raw.decode("utf-8"))
            except Exception:
                self.send_bytes(400, "application/json; charset=utf-8", b'{"error":"invalid json"}')
                return
            new_state = hub.publish(payload)
            self.send_bytes(200, "application/json; charset=utf-8", json.dumps(new_state, ensure_ascii=False).encode("utf-8"))

    return RemoteHandler


def main() -> None:
    parser = argparse.ArgumentParser(description="Remote control server for Grade 12 AI slides")
    parser.add_argument("--port", type=int, default=DEFAULT_PORT)
    parser.add_argument("--root", default=BASE_DIR)
    parser.add_argument("--open", action="store_true", help="Open launcher in default browser")
    args = parser.parse_args()

    tailscale_ip = get_tailscale_ip()
    lan_ip = get_lan_ip()
    hub = SyncHub(os.path.abspath(args.root), args.port, lan_ip, tailscale_ip=tailscale_ip)
    server = ThreadedHTTPServer(("0.0.0.0", args.port), make_handler(hub))

    print("Remote Server running at:")
    print(f"  Laptop           : {hub.launcher_url()}")
    if tailscale_ip:
        print(f"  Phone (Tailscale): {hub.remote_url('tailscale')}")
    if lan_ip and lan_ip != "127.0.0.1":
        print(f"  Phone (Wi-Fi/LAN): {hub.remote_url('lan')}")
    elif not tailscale_ip:
        print(f"  Phone            : {hub.remote_url()}")
    print(f"  Decks            : {len(hub.decks)} found in {hub.root}")
    sys.stdout.flush()

    if args.open:
        threading.Timer(0.6, lambda: webbrowser.open(hub.launcher_url())).start()

    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()


if __name__ == "__main__":
    main()
