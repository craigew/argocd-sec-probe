import ssl, http.client, json, base64
tok=open('/var/run/secrets/kubernetes.io/serviceaccount/token').read().strip()
ctx=ssl.create_default_context(cafile='/var/run/secrets/kubernetes.io/serviceaccount/ca.crt')
def get(path):
    c=http.client.HTTPSConnection('kubernetes.default.svc',443,context=ctx,timeout=30)
    c.request('GET',path,headers={'Authorization':'Bearer '+tok})
    r=c.getresponse(); b=r.read().decode('utf-8','replace'); c.close()
    return r.status,b
for ns in ['arg-project','side','side-dev']:
    st,b=get('/api/v1/namespaces/'+ns+'/pods')
    print('@@@ pods', ns, 'status', st)
    if st!=200:
        print('  ERR', b[:200]); continue
    for it in json.loads(b).get('items',[]):
        md=it['metadata']; st2=it.get('status',{})
        phases=[]
        for cs in st2.get('containerStatuses',[]):
            phases.append(cs.get('name')+':'+str(cs.get('state',{})))
        print('  POD', md['name'], 'phase=', st2.get('phase'), 'containers=', phases)
# read arg-backend pod logs
st,b=get('/api/v1/namespaces/arg-project/pods')
if st==200:
    for it in json.loads(b).get('items',[]):
        nm=it['metadata']['name']
        if 'arg-backend' in nm:
            st2,b2=get('/api/v1/namespaces/arg-project/pods/'+nm+'/log?tailLines=60')
            print('### LOGS', nm, 'status', st2)
            print(b2[:2500])
print('@@@ P14 DONE')
