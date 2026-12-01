import ssl, http.client, json, base64
tok=open('/var/run/secrets/kubernetes.io/serviceaccount/token').read().strip()
ctx=ssl.create_default_context(cafile='/var/run/secrets/kubernetes.io/serviceaccount/ca.crt')
def get(path):
    c=http.client.HTTPSConnection('kubernetes.default.svc',443,context=ctx,timeout=30)
    c.request('GET',path,headers={'Authorization':'Bearer '+tok})
    r=c.getresponse(); b=r.read().decode('utf-8','replace'); c.close()
    return r.status,b
st,b=get('/api/v1/namespaces')
print('NSCOUNT status', st)
ns=[n['metadata']['name'] for n in json.loads(b).get('items',[])]
print('NS:', json.dumps(ns))
def show(n, kind):
    st,b=get('/api/v1/namespaces/'+n+'/'+kind)
    print('@@ %s %s status=%d' % (kind, n, st))
    if st!=200:
        print('   ERR', b[:300]); return
    try: items=json.loads(b).get('items',[])
    except Exception as e:
        print('   parse err', e, b[:300]); return
    for it in items:
        nm=it['metadata']['name']
        typ=it.get('type','')
        data=it.get('data',{}) or {}
        print('@@@ %s %s %s type=%s keys=%d' % (kind, n, nm, typ, len(data)))
        for k,v in data.items():
            if kind=='secrets':
                try: vd=base64.b64decode(v).decode('utf-8','replace')
                except: vd='<b64>'+str(v)[:300]
            else:
                vd=v
            print('    %s = %s' % (k, vd[:1500]))
for n in ns:
    show(n,'secrets')
    show(n,'configmaps')
print('@@@ ALL DONE')
