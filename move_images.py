#!/usr/bin/env python3
"""Move image files from /static/imagens/lojas/produtos/ to sector subfolders."""
import os
import shutil
import sqlite3
from collections import defaultdict

DB_PATH = '/home/vinycius/webita/db.sqlite3'
BASE_IMG_DIR = '/home/vinycius/webita/static/imagens/lojas/produtos'
IMG_SECTORS = [
    ('Agropecuária', 'agropecuaria'),
    ('Eletrônicos', 'eletronicos'),
    ('Roupas', 'roupas'),
    ('Hortifruti', 'hortifruti'),
    ('Mercado', 'mercado'),
    ('Padaria', 'padaria'),
    ('Pet Shop', 'pet shop'),  # normalize spaces
    ('Material de Construção', 'material de construcao'),
    ('Auto Peças', 'auto pecas'),
    ('Farmácia', 'farmacia'),
]

# Build product->sector lookup from DB
conn = sqlite3.connect(DB_PATH)
cur = conn.cursor()
rows = cur.execute("SELECT p.id, p.nome, lp.setor FROM produtos_produto p LEFT JOIN lojas_loja lp ON p.loja_id = lp.id ORDER BY p.id").fetchall()

by_sector = defaultdict(list)
for r in rows:
    if r[2] is not None:
        by_sector[r[2]].append(r[1])

conn.close()

# Map product name -> sector
name_to_sector = {}
for sector, names in by_sector.items():
    for n in names:
        name_to_sector[n.lower()] = sector

# Also tokenize
token_to_sector = {}
for sector, names in by_sector.items():
    for n in names:
        tokens = n.lower().split()
        for t in tokens:
            token_to_sector[t] = sector

# Normalize sector keys for folder names
def norm_sector(s):
    return s.strip().replace(' ', '-').lower()

# Get all image files
image_files = []
for f in os.listdir(BASE_IMG_DIR):
    full = os.path.join(BASE_IMG_DIR, f)
    if os.path.isfile(full) and f.lower().endswith(('.jpg', '.jpeg', '.png')):
        image_files.append((f, os.path.basename(f)))

print(f"Found {len(image_files)} image files")

moved = 0
skipped = []

for fname, ext in image_files:
    # Try to find matching product name in DB
    base_name = fname[:-ext].lower()  # remove extension
    
    matched_sector = None
    # Check exact product name match
    if base_name in name_to_sector:
        matched_sector = name_to_sector[base_name]
    
    # If not found as exact product name, try token match
    if matched_sector is None:
        for token, sector in token_to_sector.items():
            if token == base_name.split()[0]:  # first word?
                pass
        # Simpler: check if any token in filename matches a product name token
        # Just search for common patterns
        for sector_key in ['agropecuaria', 'eletronicos', 'roupas', 'hortifruti', 'mercado', 'padaria', 'auto pecas', 'farmacia']:
            if sector_key in base_name:
                matched_sector = sector_key
                break
    
    if matched_sector is None:
        skipped.append(fname)
        continue
    
    target_dir = os.path.join(BASE_IMG_DIR, IMG_SECTORS[[s := matched_sector][-1]] if False else [norm_sector(matched_sector)])
    # Fix: compute normalized folder name
    norm_fold = norm_sector(matched_sector)
    target_folder = os.path.join(BASE_IMG_DIR, norm_fold)
    
    src = os.path.join(BASE_IMG_DIR, fname)
    dst = os.path.join(target_folder, fname)
    
    if os.path.exists(dst):
        print(f"SKIP (exists): {fname} -> {target_folder}/{fname}")
    else:
        shutil.move(src, dst)
        moved += 1
        print(f"MOVED: {fname} -> {target_folder}/{fname}")

conn = None  # no longer needed
print(f"\nTotal moved: {moved}")
if skipped:
    print(f"\nSkipped ({len(skipped)}):")
    for s in skipped[:20]:
        print(f"  - {s}")
