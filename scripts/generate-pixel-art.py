#!/usr/bin/env python3
"""Regenerate the original pixel-art GIFs and reduced-motion PNGs (requires Pillow)."""
from pathlib import Path
from PIL import Image, ImageDraw

ASSETS = Path(__file__).resolve().parents[1] / "assets"

def cat(draw, phase):
    draw.rectangle((11,18,36,31), fill="#0F172A")
    draw.rectangle((13,13,31,29), fill="#94A3B8")
    for x in (13,27):
        draw.rectangle((x,8,x+4,15), fill="#94A3B8")
        draw.rectangle((x+(2 if x==13 else 1),11,x+(3 if x==13 else 2),14), fill="#C4B5FD")
    for x in (17,25):
        draw.rectangle((x,18,x+2,19 if phase==4 else 21), fill="#020617")
    draw.rectangle((21,23,23,24), fill="#38BDF8")
    for x in (13,27):
        draw.rectangle((x,29,x+5,32), fill="#CBD5E1")
    draw.line([(32,28),(38,28),(40,24+phase%3),(43,22+phase%3)], fill="#94A3B8", width=3)
    draw.rectangle((4,33,45,35), fill="#172554")
    draw.point((7,9+phase%3), fill="#7DD3FC")
    draw.point((40,10), fill="#C4B5FD")

def keyboard(draw, phase):
    draw.rounded_rectangle((2,7,61,31), radius=3, fill="#172554", outline="#7DD3FC")
    for y in range(3):
        for x in range(10):
            color = "#7DD3FC" if y*10+x in (phase,phase+10) else "#475569"
            draw.rectangle((6+x*5,11+y*5,9+x*5,14+y*5), fill=color)
    draw.rectangle((17,26,46,28), fill="#C4B5FD")

def produce(name, size, frame_count, painter):
    frames=[]
    for phase in range(frame_count):
        frame=Image.new("RGBA",size,(0,0,0,0))
        painter(ImageDraw.Draw(frame),phase)
        frames.append(frame.resize((size[0]*3,size[1]*3),Image.Resampling.NEAREST))
    frames[0].save(ASSETS / f"{name}.png")
    frames[0].save(ASSETS / f"{name}.gif",save_all=True,append_images=frames[1:],
                   duration=180,loop=0,disposal=2,transparency=0)

if __name__=="__main__":
    produce("cat",(48,40),6,cat)
    produce("keyboard",(64,36),10,keyboard)
