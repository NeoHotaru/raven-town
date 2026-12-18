"""search freesound (CC0 only), list candidates"""
import sys,re,urllib.parse,urllib.request,json,html,time
def search(q,n=8,dmin=0,dmax=600):
    f=f'license:"Creative Commons 0" duration:[{dmin} TO {dmax}]'; u='https://freesound.org/search/?'+urllib.parse.urlencode({'q':q,'f':f,'s':'Number of downloads desc' if '!' in q else 'Automatic by relevance'})
    h=urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'Mozilla/5.0'}),timeout=40).read().decode('utf8','ignore'); R=[]
    for b in re.split(r'(?=data-sound-id=")',h)[1:]:
        g=lambda k:(re.search(k+r'="([^"]*)"',b) or [0,''])[1]; i=g('data-sound-id'); o=g('data-ogg')
        if i and o and i not in [r['id'] for r in R]: 
            m=re.search(r'/people/([^/]+)/sounds/'+i,h); R.append(dict(id=i,title=html.unescape(g('data-title')),dur=round(float(g('data-duration') or 0),1),ogg=o.replace('-lq','-hq'),user=m[1] if m else ''))
    return R[:n]
if __name__=='__main__':
    J=json.load(open(sys.argv[1])); out={}
    for k,(q,a,b) in J.items():
        try: out[k]=search(q,10,a,b)
        except Exception as e: out[k]=[]; print(k,e)
        print('##',k,q); [print('  ',r['id'],r['dur'],r['title'][:70],'|',r['user']) for r in out[k]]; time.sleep(1.2)
    json.dump(out,open(sys.argv[1].replace('.json','_r.json'),'w'),indent=1)
