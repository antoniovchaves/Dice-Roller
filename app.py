"""
Dice Roller Recreativo — Imagens locais (./dados/d4|d6|d8|d12|d20)
- RNG: CSPRNG caótico (os.urandom + sen/cos/log/slicing -> SHA-256) + rejeição (uniforme)
- UI: Streamlit
- Imagens: ./dados/d{sides}/{face}.png  (ex.: ./dados/d20/17.png)
           (opcionalmente .jpg/.jpeg; tenta nessa ordem .png, .jpg, .jpeg)
"""

from __future__ import annotations
from typing import Dict, List, Tuple
from collections import Counter
import os, io, math, time, struct, hashlib
from secrets import randbits

import streamlit as st
from PIL import Image, ImageDraw, ImageFont

# ===================== Config UI =====================
st.set_page_config(page_title="🎲 Dice Roller (Imagens locais)", page_icon="🎲", layout="wide")
st.title("🎲 Dice Roller — Imagens Locais + CSPRNG caótico")

# ===================== RNG caótico + rejeição (uniforme) =====================
def _uniform_from_bits(span: int, get_bits) -> int:
    if span <= 0:
        raise ValueError("span must be > 0")
    k = span.bit_length()
    if k == 0:
        return 0
    limit = (1 << k) - ((1 << k) % span)
    while True:
        x = get_bits(k)
        if x < limit:
            return x % span

def _chaos_mix_bytes(seed_bytes: bytes) -> bytes:
    """Sen/cos/log + slicing de string (tempero), uniformizado via SHA-256."""
    hexs = seed_bytes.hex()
    i = randbits(16) % (len(hexs) + 1)
    j = i + (randbits(16) % (len(hexs) - i + 1))
    part = hexs[i:j][::-1]
    mixed = (hexs[:i] + part + hexs[j:]).encode()

    ints = list(seed_bytes)
    s1 = sum(ints)
    s2 = sum(v * v for v in ints)
    f1 = math.sin(s1) + math.cos(s2)
    f2 = math.log1p(s2) * math.sin(s1 * 0.001)
    f3 = math.tan(((s1 ^ s2) % 179) * math.pi / 180.0) if (s1 ^ s2) % 90 != 45 else 0.0
    blob = mixed + struct.pack("!ddd", f1, f2, f3)
    return hashlib.sha256(seed_bytes + blob).digest()

def rand_int_chaotic(a: int, b: int) -> int:
    """Uniforme em [a,b] via bits de hash com rejeição (sem viés)."""
    if a > b:
        raise ValueError("a must be <= b")
    span = b - a + 1

    def get_bits(k: int) -> int:
        raw = os.urandom(64) + struct.pack("!dQI", time.time(), os.getpid(), randbits(32))
        h = _chaos_mix_bytes(raw)
        nbytes = (k + 7) // 8
        while len(h) < nbytes:
            h = hashlib.sha256(h + os.urandom(32)).digest()
        v = int.from_bytes(h[:nbytes], "big")
        if k < nbytes * 8:
            v &= (1 << k) - 1
        return v

    off = _uniform_from_bits(span, get_bits)
    return a + off

# ===================== Dice utils =====================
_ALLOWED = {4, 6, 8, 12, 20}

def parse_group_spec(spec: str) -> Tuple[int, int]:
    s = spec.lower().strip().replace(" ", "")
    if not s:
        raise ValueError("Especificação vazia")
    if s.startswith("d"):
        return 1, int(s[1:])
    if "d" in s:
        a, b = s.split("d", 1)
        return int(a), int(b)
    raise ValueError("Formato inválido. Use 'NdM' (ex.: 3d8) ou 'd20'.")

def roll_die(sides: int) -> int:
    if sides not in _ALLOWED:
        raise ValueError(f"d{sides} não permitido (use d4, d6, d8, d12, d20)")
    return rand_int_chaotic(1, sides)

def roll_many(n: int, sides: int) -> List[int]:
    if n <= 0:
        raise ValueError("Quantidade deve ser > 0")
    return [roll_die(sides) for _ in range(n)]

def summarize(rolls: List[int], sides: int) -> Dict[str, object]:
    raw = Counter(rolls)
    counts = {face: int(raw.get(face, 0)) for face in range(1, sides + 1)}
    total = len(rolls)
    ideal = 1 / sides
    diffs = {f: ((counts[f] / total) - ideal) * 100 for f in counts}
    return {"sum": sum(rolls), "min": min(rolls), "max": max(rolls), "counts": counts, "diffs": diffs}

# ===================== Imagens locais =====================
BASE_DIR = os.path.abspath("./dados")

def _first_existing(path_no_ext: str) -> str | None:
    for ext in (".png", ".jpg", ".jpeg"):
        p = path_no_ext + ext
        if os.path.exists(p):
            return p
    return None

@st.cache_data(show_spinner=False)
def load_face_image_local(sides: int, value: int, size: Tuple[int, int] = (256, 256)) -> Image.Image:
    """
    Tenta carregar ./dados/d{sides}/{value}.png|.jpg|.jpeg
    Se não existir, tenta ./dados/d{sides}/base.png (sobrepondo o número).
    Se nada existir, gera placeholder com o número.
    """
    folder = os.path.join(BASE_DIR, f"d{sides}")
    os.makedirs(folder, exist_ok=True)  # não falha se já existir

    # 1) face específica (1..M)
    p = _first_existing(os.path.join(folder, str(value)))
    if p:
        try:
            img = Image.open(p).convert("RGBA").resize(size, Image.LANCZOS)
            return img
        except Exception:
            pass

    # 2) base.png para o dado e escreve o número
    base_path = _first_existing(os.path.join(folder, "base"))
    if base_path:
        try:
            base = Image.open(base_path).convert("RGBA").resize(size, Image.LANCZOS)
            return _overlay_number(base, str(value))
        except Exception:
            pass

    # 3) placeholder
    placeholder = Image.new("RGBA", size, (235, 235, 235, 255))
    draw = ImageDraw.Draw(placeholder)
    draw.rectangle([2, 2, size[0]-2, size[1]-2], outline=(80, 80, 80, 255), width=4)
    return _overlay_number(placeholder, str(value))

def _overlay_number(img: Image.Image, text: str) -> Image.Image:
    img = img.copy()
    draw = ImageDraw.Draw(img)
    w, h = img.size
    # tenta fonte do sistema; se falhar, default
    try:
        font = ImageFont.truetype("arial.ttf", max(18, w // 3))
    except Exception:
        font = ImageFont.load_default()
    bbox = draw.textbbox((0, 0), text, font=font)
    tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
    x = (w - tw) // 2
    y = (h - th) // 2
    pad = max(8, w // 20)
    draw.rounded_rectangle([x - pad, y - pad, x + tw + pad, y + th + pad], radius=12, fill=(0, 0, 0, 120))
    draw.text((x, y), text, font=font, fill=(255, 255, 255, 235))
    return img

# ===================== Sidebar =====================
with st.sidebar:
    st.header("Configuração")
    st.caption("Digite uma especificação por linha (ex.: `4d6`, `d20`, `8d12`). As imagens vêm de ./dados/dM/face.png")
    specs = st.text_area("Grupos (um por linha)", value="d20\n4d6\n2d8", height=140)
    max_show = st.slider("Máximo de imagens por grupo (para não travar)", 20, 600, 240, 20)
    img_size = st.slider("Tamanho da imagem (px)", 80, 320, 160, 10)
    cols_grid = st.slider("Colunas na grade", 3, 10, 6, 1)
    st.divider()
    st.header("Atalhos")
    c1, c2 = st.columns(2)
    if c1.button("Vantagem (2d20)"):
        specs = "2d20"
    if c2.button("6× d6"):
        specs = "6d6"

roll = st.button("🎲 Rolar agora!", type="primary", use_container_width=True)

# ===================== Execução =====================
if roll:
    lines = [ln for ln in specs.splitlines() if ln.strip()]
    if not lines:
        st.warning("Nenhuma especificação informada.")
    else:
        st.balloons()
        grand_total = 0
        for i, spec in enumerate(lines, start=1):
            try:
                n, sides = parse_group_spec(spec)
                if sides not in _ALLOWED:
                    st.error(f"Grupo {i}: d{sides} não permitido (use d4, d6, d8, d12, d20)")
                    continue
                rolls = roll_many(n, sides)
                info = summarize(rolls, sides)
                grand_total += info["sum"]

                with st.container(border=True):
                    st.subheader(f"{i}. {n}d{sides}")
                    k1, k2, k3 = st.columns(3)
                    k1.metric("Soma", info["sum"])
                    k2.metric("Mínimo", info["min"])
                    k3.metric("Máximo", info["max"])

                    # Grade de imagens (truncada para max_show)
                    render_n = min(n, max_show)
                    grid_cols = st.columns(cols_grid)
                    for j in range(render_n):
                        face = rolls[j]
                        img = load_face_image_local(sides, face, size=(img_size, img_size))
                        with grid_cols[j % cols_grid]:
                            st.image(img, caption=f"{face}", use_container_width=True)
                    if n > render_n:
                        st.info(f"Mostrando {render_n} de {n} imagens (truncado).")

                    # Frequências rápidas (barras horizontais simples)
                    st.markdown("**Frequências por face**")
                    bar_cols = st.columns(min(sides, 10))
                    for face in range(1, sides + 1):
                        c = bar_cols[(face - 1) % len(bar_cols)]
                        with c:
                            st.caption(f"{face}")
                            st.progress(min(1.0, info["counts"][face] / max(1, n)), text=f"{info['counts'][face]}")

                    # Rolagens em texto (opcional)
                    with st.expander("Ver rolagens (texto)"):
                        if len(rolls) > 500:
                            st.code(", ".join(map(str, rolls[:500])) + " ... (truncado)")
                        else:
                            st.code(", ".join(map(str, rolls)))

            except Exception as e:
                st.error(f"Erro no grupo '{spec}': {e}")

        st.success(f"TOTAL GERAL: {grand_total}")
else:
    st.info(
        "Configure os grupos na barra lateral, garanta as imagens em `./dados/dM/face.png`, "
        "e clique em **Rolar agora!**.\n\n"
        "Dica: forneça também um `base.png` em cada pasta para usarmos de fundo quando uma face específica estiver ausente."
    )
