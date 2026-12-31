"""Thumbnail B, for title B ("How Did Jensen Huang Build NVIDIA?"): HUANG'S / 3 BETS. usage: python3 make_thumbnail_b.py -> thumbnail-b.png
True to the film: its answer is three bets, a chip for games, CUDA and the data centre, drawn on the three cards of its own promise and payoff scenes (three_cards_v3).
The film's own pictures only, with its drawn Jensen Huang (refs/huang_63). The small marks in the corner of the first card are painted out (P1)."""
from film_kit import *
c = Image.open(PICS / 'three_cards_v3.jpg').convert('RGB'); c.paste(c.crop((120, 455, 170, 555)).resize((50, 100)), (212, 455))
s = .66; w, h = round(c.width * s), round(c.height * s); c = c.resize((w, h), Image.LANCZOS)
im = Image.new('RGB', (W, H)); im.paste(c, (0, 0)); a = np.asarray(im).copy()      # the picture, then its table cloth and wall carried on smoothly to the frame's edges
a[h:, :w] = np.asarray(c)[h - 30:h - 4].mean((0, 1)); a[:, w:] = a[:, w - 12:w - 2].mean(1, keepdims=True)
soft = cv2.GaussianBlur(a, (0, 0), 14); k = np.zeros((H, W), np.float32); k[h - 30:, :] = 1; k[round(h * .8):, w - 30:] = 1; k = cv2.GaussianBlur(k, (0, 0), 14)[..., None]
noise = np.random.default_rng(3).normal(0, 3.5, (H, W, 1)); im = Image.fromarray((a * (1 - k) + (soft + noise) * k).clip(0, 255).astype(np.uint8))
im = grade(im, 1.35, 1.1, .95); im = shade(im, (0, 22, 8), 'bottom', .6, .5, .95)
person(im, cutout(HERE.parent / 'visuals/refs/huang_63.jpg'), 900, 600, 40, rim=(255, 225, 120), rim_dir=(8, 4), rim_k=.6, sat=1.2, con=1.08, gain=1.05)
words(im, "HUANG'S", (44, 494), 100); words(im, '3 BETS', (40, 694), 200, YEL); save(im, 'thumbnail-b.png')
