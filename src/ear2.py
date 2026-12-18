import os
import sys; from earshot import api
A=(os.environ.get('RAVEN_ROOT', os.path.abspath(os.path.join(os.path.dirname(__file__), '..')).replace('\\', '/')) + '/audio/assets/')
for f,a,b in (('wind/fs-215853.ogg',70,76),('wind/fs-215853.ogg',40,46),('wind/fs-215853.ogg',120,126),('wind/fs-620100.ogg',8,14),('wind/fs-620100.ogg',34,40),('wind/fs-785818.ogg',26,32),('drone/fs-266413.ogg',20,26),('drone/fs-266413.ogg',46,52),('drone/fs-473725.ogg',6,12),('bow/fs-465558.ogg',20,26)):
    try: d=api.describe(A+f,start=a,end=b); print(f,a,d.get('summary','')[:330].replace('\n',' '))
    except Exception as e: print(f,a,'ERR',e)
