import sys,glob; from PIL import Image
out=sys.argv[1]; fs=[f for a in sys.argv[3:] for f in sorted(glob.glob(a))]; c=int(sys.argv[2]); I=[Image.open(f).convert('RGB') for f in fs]; w,h=I[0].size
S=Image.new('RGB',(w*c,h*((len(I)+c-1)//c)))
for i,m in enumerate(I): S.paste(m.resize((w,h)),(i%c*w,i//c*h))
S.save(out)
