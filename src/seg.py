import os
import sys; from earshot import api
A=(os.environ.get('RAVEN_ROOT', os.path.abspath(os.path.join(os.path.dirname(__file__), '..')).replace('\\', '/')) + '/audio/assets/')
Q=[('raven/fs-519591','a single raven croak','event',8),('raven/fs-651186','a raven cawing loudly','event',12),('raven/fs-716962','a raven caw','event',4),('raven/fs-156227','crows cawing in the distance','event',6),('raven/fs-346318','a raven croak','event',4),
('wing/fs-655322','a large bird flapping its wings fast','event',5),('wing/fs-445259','a large bird flapping its wings','event',4),
('bell/fs-824588','a single church bell toll','event',5),('bell/fs-329324','a single church bell toll','event',5),('bell/fs-569356','a single church bell toll','event',3),
('cart/fs-437078','wooden cart wheels creaking','texture',5),('cart/fs-437085','wooden wagon creaking and rattling','texture',5),('cart/fs-841364','horse hooves and carriage wheels','texture',4),
('horse/fs-752136','a horse chewing grass','texture',3),('horse/fs-475483','a horse snort','event',3),
('laugh/fs-346039','people laughing together','texture',3),('laugh/fs-480748','family dinner with laughter','texture',3),('laugh/fs-72848','people laughing at a dinner table','texture',3),('laugh/fs-503620','people laughing warmly','texture',3),
('sob/fs-790618','a woman sobbing','texture',3),('sob/fs-790620','a woman sobbing quietly','texture',3),('sob/fs-849642','quiet sobbing','texture',3),
('glass/fs-487138','a large window shattering','event',5),('glass/fs-675853','a large pane of glass breaking','event',3),('glass/fs-675854','small glass pieces falling','event',5),
('mud/fs-543775','wet mud squelching','texture',3),('mud/fs-560289','wheels through mud','texture',3),('cloth/fs-330638','a sheet flapping in the wind','texture',3)]
for f,q,k,n in Q:
    try:
        r=api.find(A+f+'.ogg',q,top=n,kind=k); S=r.get('segments') or r.get('matches') or r.get('results') or []
        print('##',f,q); 
        for s in S: print('  ',round(s['start'],2),round(s['end'],2),'z',round(s.get('z',0),1),'head',s.get('head_db',s.get('head')),'tail',s.get('tail_db',s.get('tail')),'pk',s.get('peak_dbfs',''),flush=True)
        if not S: print(list(r)[:12])
    except Exception as e: print(f,'ERR',e,flush=True)
