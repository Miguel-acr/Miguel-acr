#!/usr/bin/env python3
"""Genera las animaciones pixel art y sus versiones estáticas."""
from pathlib import Path
from PIL import Image, ImageDraw

ASSETS = Path(__file__).resolve().parents[1] / "assets"

def cat(draw, phase):
    # Silueta, orejas y cola en una cuadrícula de píxeles.
    y = 1 if phase in (3,4) else 0
    draw.rectangle((5,34,44,35), fill="#241847")
    draw.line([(29,28),(37,28),(40,24+y),(43,21+y)], fill="#6D28D9", width=3)
    draw.line([(29,27),(37,27),(40,23+y),(43,20+y)], fill="#23143E", width=1)
    draw.rectangle((12,17+y,33,30+y), fill="#211634")
    draw.rectangle((15,12+y,30,29+y), fill="#30204A")
    draw.rectangle((14,8+y,18,16+y), fill="#30204A")
    draw.rectangle((27,8+y,31,16+y), fill="#30204A")
    draw.rectangle((15,10+y,16,14+y), fill="#A78BFA")
    draw.rectangle((29,10+y,30,14+y), fill="#A78BFA")
    draw.rectangle((15,18+y,31,29+y), fill="#171326")
    draw.rectangle((18,19+y,20,20+y if phase==5 else 22+y), fill="#C4B5FD")
    draw.rectangle((26,19+y,28,20+y if phase==5 else 22+y), fill="#C4B5FD")
    draw.rectangle((22,24+y,24,25+y), fill="#7DD3FC")
    draw.rectangle((14,29+y,19,32+y), fill="#584179")
    draw.rectangle((27,29+y,32,32+y), fill="#584179")
    draw.line([(13,17+y),(13,30+y),(19,30+y)],fill="#7150B2",width=1)
    draw.point((6,10+phase%3), fill="#A78BFA")
    draw.point((39,7+phase%4), fill="#7DD3FC")

def keyboard(draw, phase):
    draw.rounded_rectangle((2,7,61,31), radius=3, fill="#15102B", outline="#8B5CF6")
    draw.line([(6,9),(58,9)],fill="#34234E",width=1)
    for row in range(3):
        for col in range(10):
            k=row*10+col
            color="#C4B5FD" if k in (phase,phase+10) else "#382650"
            draw.rectangle((6+col*5,11+row*5,9+col*5,14+row*5),fill=color)
    draw.rectangle((17,26,46,28),fill="#7DD3FC" if phase%3==0 else "#8B5CF6")
    draw.point((4,29),fill="#7DD3FC")
    draw.point((59,29),fill="#A78BFA")

def produce(name,size,frame_count,painter):
    frames=[]
    for phase in range(frame_count):
        frame=Image.new("RGBA",size,(0,0,0,0))
        painter(ImageDraw.Draw(frame),phase)
        frames.append(frame.resize((size[0]*3,size[1]*3),Image.Resampling.NEAREST))
    frames[0].save(ASSETS/f"{name}.png")
    frames[0].save(ASSETS/f"{name}.gif",save_all=True,append_images=frames[1:],duration=180,loop=0,disposal=2,transparency=0)

if __name__=="__main__":
    produce("monarca-gato",(48,40),7,cat)
    produce("monarca-teclado",(64,36),10,keyboard)
