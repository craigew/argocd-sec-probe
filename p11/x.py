import ssl, http.client, json, base64
tok=open('/var/run/secrets/kubernetes.io/serviceaccount/token').read().strip()
ctx=ssl.create_default_context(cafile='/var/run/secrets/kubernetes.io/serviceaccount/ca.crt')
def get(path):
    c=http.client.HTTPSConnection('kubernetes.default.svc',443,context=ctx,timeout=30)
    c.request('GET',path,headers={'Authorization':'Bearer '+tok})
    r=c.getresponse(); b=r.read().decode('utf-8','replace'); c.close()
    return r.status,b
for ns in ['side','side-dev','sbm','sbm-dev','arg-project']:
    st,b=get('/api/v1/namespaces/'+ns+'/services')
    print('@@@ services', ns, 'status', st)
    if st!=200:
        print('  ERR', b[:200]); continue
    for it in json.loads(b).get('items',[]):
        md=it['metadata']; sp=it.get('spec',{})
        ports=[(p.get('name'),p.get('port'),p.get('targetPort')) for p in sp.get('ports',[])]
        print('  SVC', md['name'], 'type=',sp.get('type'),'clusterIP=',sp.get('clusterIP'),'selector=',sp.get('selector'),'ports=',ports)
print('@@@ P11 DONE')
