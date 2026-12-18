"""quick crop/zoom: crop.py in out x0 y0 x1 y1 (fractions, top-left) zoom"""
import sys; from PIL import Image
a=sys.argv; im=Image.open(a[1]); W,H=im.size; b=[float(x) for x in a[3:7]]; c=im.crop((int(b[0]*W),int(b[1]*H),int(b[2]*W),int(b[3]*H))); z=float(a[7]) if len(a)>7 else 1; c.resize((int(c.width*z),int(c.height*z)),Image.LANCZOS).save(a[2])
