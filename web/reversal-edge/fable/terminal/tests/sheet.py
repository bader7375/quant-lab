"""cut a tall phone picture into columns side by side: python3 sheet.py <in.png> <out.png> <column height> [first column] [columns]"""
import sys
from PIL import Image
a,b,h=sys.argv[1],sys.argv[2],int(sys.argv[3]); i0=int(sys.argv[4]) if len(sys.argv)>4 else 0; n=int(sys.argv[5]) if len(sys.argv)>5 else 99
im=Image.open(a).convert("RGB"); W,H=im.size; k=min(n,-(-H//h)-i0); out=Image.new("RGB",(k*(W+14)-14,h),(120,130,140))
for i in range(k): out.paste(im.crop((0,(i0+i)*h,W,min(H,(i0+i+1)*h))),(i*(W+14),0))
out.save(b); print(out.size,H)
