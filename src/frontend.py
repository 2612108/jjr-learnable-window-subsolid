"""Bài 15 intensity encodings and front-end adapters (protocol v1 section 4 + Amendment 1).
Input stacks are int16 HU, shape (3, H, W) for slices z-2, z, z+2 mm. Channel order is slice-major.
  bank (A0, A1, A2): K = 8 contiguous 175-HU windows tiling -1000..400 HU -> 24 channels; mean of one slice's 8 channels = lung window.
  win3 (A3): (-850,-350), (-1000,400), (-160,240) HU -> 9 channels.
Adapters map C -> 3 channels in [0, 1] before the unchanged COCO-pretrained first convolution (images arrive divided by 255)."""
import numpy as np, torch, torch.nn as nn

K = 8; LO, HI = -1000.0, 400.0; STEP = (HI - LO) / K
BANK = [(LO + i * STEP, LO + (i + 1) * STEP) for i in range(K)]
WIN3 = [(-850.0, -350.0), (-1000.0, 400.0), (-160.0, 240.0)]
ENC = {"A0": BANK, "A1": BANK, "A2": BANK, "A3": WIN3}


_HU = np.arange(-1024, 3072, dtype=np.float32)  # every value the int16 stacks can hold (clipped in prep_hu.to16)
LUT = {a: np.stack([np.round(np.clip((_HU - lo) / (hi - lo) * 255.0, 0, 255)) for lo, hi in w], -1).astype(np.uint8) for a, w in ENC.items()}


def encode(stack, arm):
    """(3, H, W) int16 HU -> (H, W, C) uint8, slice-major channels (lookup table; identical to the direct formula)."""
    s, H, W = stack.shape
    return np.take(LUT[arm], stack.transpose(1, 2, 0).astype(np.intp) + 1024, axis=0).reshape(H, W, -1)


def n_channels(arm): return 3 * len(ENC[arm])


class Adapter(nn.Module):
    def __init__(self, arm):
        super().__init__(); self.arm = arm
        if arm in ("A0", "A1"):
            w = torch.full((K,), 1.0 / K)
            if arm == "A0": self.register_buffer("w", w); self.register_buffer("b", torch.zeros(1))
            else: self.w = nn.Parameter(w); self.b = nn.Parameter(torch.zeros(1))
        else:
            c = n_channels(arm); self.conv = nn.Conv2d(c, 3, 1); nn.init.zeros_(self.conv.weight); nn.init.zeros_(self.conv.bias)
            with torch.no_grad():
                for o in range(3):
                    if arm == "A2": self.conv.weight[o, o * K:(o + 1) * K] = 1.0 / K
                    else: self.conv.weight[o, o * 3 + 1] = 1.0  # A3: start at the lung-window channel of slice o

    def forward(self, x):
        if self.arm in ("A0", "A1"):
            B, C, H, W = x.shape
            return (x.view(B, 3, K, H, W) * self.w.view(1, 1, K, 1, 1).to(x.dtype)).sum(2) + self.b.to(x.dtype)
        return self.conv(x)

    def transfer(self):  # A1: learned transfer function on the bank breakpoints (for the figure)
        w = self.w.detach().float().cpu().numpy(); hu = np.linspace(-1100, 500, 321)
        ramps = np.stack([np.clip((hu - lo) / (hi - lo), 0, 1) for lo, hi in BANK], 0)
        return hu, (w[:, None] * ramps).sum(0) + float(self.b)


class FrontEnd(nn.Module):
    """Wraps the detector's first layer: adapter -> original layer; keeps the ultralytics routing attributes."""
    def __init__(self, layer0, arm):
        super().__init__(); self.adapter = Adapter(arm); self.layer = layer0
        for a in ("f", "i", "type", "np"):
            if hasattr(layer0, a): setattr(self, a, getattr(layer0, a))

    def forward(self, x): return self.layer(self.adapter(x))
