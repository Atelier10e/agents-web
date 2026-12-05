#!/usr/bin/env python3
"""sheet_to_spriteframes_godot3.py - turn a sprite sheet into a Godot 3.x SpriteFrames .tres

Each row of the sheet is one animation. Example:
  python3 sheet_to_spriteframes_godot3.py slime_all.png res://art/slime_all.png 16 16 \
      idle:4:6:loop hop:6:10:loop hurt:2:8 death:5:10 > slime_spriteframes.tres
Arguments: sheet file (only checked for existence), its res:// path,
frame width, frame height, then one name:frames:fps[:loop] per row, top to bottom.
Output uses the Godot 3 text format (format=2). It is NOT valid for Godot 4.
MIT licence - Slime Forge.
"""
import os
import sys


def main(argv):
    if len(argv) < 6:
        sys.exit(__doc__)
    sheet, res_path, fw, fh = argv[1], argv[2], int(argv[3]), int(argv[4])
    if not os.path.exists(sheet):
        sys.exit(f"sheet not found: {sheet}")
    subs, anims = [], []
    next_id = 2  # id 1 is the texture
    for row, spec in enumerate(argv[5:]):
        parts = spec.split(":")
        name, count, fps = parts[0], int(parts[1]), float(parts[2])
        loop = len(parts) > 3 and parts[3] == "loop"
        ids = []
        for i in range(count):
            subs.append(f'[sub_resource type="AtlasTexture" id={next_id}]\n'
                        f'atlas = ExtResource( 1 )\n'
                        f'region = Rect2( {i * fw}, {row * fh}, {fw}, {fh} )\n')
            ids.append(next_id)
            next_id += 1
        frames = ", ".join(f"SubResource( {s} )" for s in ids)
        anims.append('{\n"frames": [ %s ],\n"loop": %s,\n"name": "%s",\n"speed": %s\n}'
                     % (frames, "true" if loop else "false", name, repr(fps)))
    out = [f'[gd_resource type="SpriteFrames" load_steps={len(subs) + 2} format=2]\n',
           f'[ext_resource path="{res_path}" type="Texture" id=1]\n']
    out += subs
    out.append("[resource]\nanimations = [ %s ]\n" % ", ".join(anims))
    sys.stdout.write("\n".join(out))


if __name__ == "__main__":
    main(sys.argv)
