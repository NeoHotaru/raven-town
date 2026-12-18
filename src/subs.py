"""subs.py: English subtitles as an ASS file. One clause at a time, timed from the narration recordings."""
import os,sys,soundfile as sf
R=(os.environ.get('RAVEN_ROOT', os.path.abspath(os.path.join(os.path.dirname(__file__), '..')).replace('\\', '/')) + ''); sys.path.insert(0,R+'/src/rt'); import timing as TM; ST={n:TM.start(n)/24 for n in TM.SHOTS}; VO=[ST[n]+TM.SHOTS[n][1] for n in range(1,11)]; EN=[v+sf.info(f'{R}/audio/vo2/A_{i:02d}.wav').duration-.12 for i,v in enumerate(VO,1)]
# (line, text, start offset from the line start, end offset or None = end of the line)
T=[(1,'When first I came unto this place,',0,2.55),(1,'all things were quickened with life.',3.30,None),(2,'There prevailed a spirit of concord,',0,2.84),(2,'and in serene repose they abided.',3.59,None),
(3,'Therefore did I resolve to dwell in this place,',0,3.44),(3,'to preach,',4.19,4.97),(3,'and to scatter abroad the truth.',5.72,None),(4,'Yet I was mistaken.',0,None),(5,'For when a certain thing came to pass,',0,2.50),(5,'all began swiftly to turn downward.',3.25,None),
(6,'Hypocrisy.',0,None),(7,'Death.',0,None),(8,'Crisis.',0,None),(9,'Yet despair came not.',0,None),(10,'For the final hour is not yet appointed.',0,None)]
CUT=[ST[n] for n in range(1,12)]
ts=lambda t:f'{int(t//3600)}:{int(t//60)%60:02d}:{t%60:05.2f}'
H='''[Script Info]
ScriptType: v4.00+
PlayResX: 1440
PlayResY: 1080
WrapStyle: 2
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Sub,IM FELL English,44,&H14ECECEC,&H14ECECEC,&H78000000,&H78000000,0,0,0,0,100,100,0.6,0,1,1.3,0.9,2,120,120,58,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
'''
o=[]
for i,(l,t,a,b) in enumerate(T):
    s=VO[l-1]+a-.06; e=(VO[l-1]+b) if b else EN[l-1]+.30; nx=[c for c in CUT if c>s+.2]; e=min(e,(nx[0] if nx else 99)-.02) if b is None else e
    h='{\\1a&HFF&\\4a&HFF&\\3c&H000000&\\3a&H58&\\bord9\\shad0\\blur11\\fad(90,130)}'; o.append(f'Dialogue: 0,{ts(s)},{ts(e)},Sub,,0,0,0,,{h}{t}'); o.append(f'Dialogue: 1,{ts(s)},{ts(e)},Sub,,0,0,0,,{{\\blur0.9\\fad(90,130)}}{t}'); print(ts(s),ts(e),t)
open(R+'/audio/raven_town.ass','w',encoding='utf-8').write(H+'\n'.join(o)+'\n')
