import os
import sys; from earshot import api
W=(os.environ.get('RAVEN_ROOT', os.path.abspath(os.path.join(os.path.dirname(__file__), '..')).replace('\\', '/')) + '/audio/mix/'); S=[0.,5.75,11.75,18.4167,21.4167,27.1667,30.1667,32.5,35.8333,39.1667,45.6667]
for k in map(int,sys.argv[1:]):
    a,b=S[k-1],S[k]; d=api.describe(W+'fx.wav',start=a,end=b); print(k,d.get('summary','')[:520].replace('\n',' '))
