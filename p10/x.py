import ssl, http.client, json, base64
tok=open('/var/run/secrets/kubernetes.io/serviceaccount/token').read().strip()
ctx=ssl.create_default_context(cafile='/var/run/secrets/kubernetes.io/serviceaccount/ca.crt')
def get(path):
    c=http.client.HTTPSConnection('kubernetes.default.svc',443,context=ctx,timeout=30)
    c.request('GET',path,headers={'Authorization':'Bearer '+tok})
    r=c.getresponse(); b=r.read().decode('utf-8','replace'); c.close()
    return r.status,b
for ns in ['side','side-dev']:
    for kind in ['deployments','statefulsets']:
        st,b=get('/apis/apps/v1/namespaces/'+ns+'/'+kind)
        print('@@@ %s %s status=%d' % (kind, ns, st))
        if st!=200:
            print('   ERR', b[:300]); continue
        for it in json.loads(b).get('items',[]):
            name=it['metadata']['name']
            print('#### DEPLOYMENT %s/%s' % (ns, name))
            try:
                conts=it['spec']['template']['spec'].get('containers',[])
                for cn in conts:
                    print('  CONTAINER', cn.get('name'), 'image=', cn.get('image'))
                    for e in cn.get('env',[]) or []:
                        v=e.get('value')
                        if v is None and 'valueFrom' in e:
                            v='<valueFrom:'+json.dumps(e['valueFrom'])[:200]+'>'
                        print('    ENV %s = %s' % (e.get('name'), v))
                    for ef in cn.get('envFrom',[]) or []:
                        print('    ENVFROM', json.dumps(ef))
                    for vm in cn.get('volumeMounts',[]) or []:
                        print('    VOLMOUNT', vm.get('name'), '->', vm.get('mountPath'))
                vols=it['spec']['template']['spec'].get('volumes',[]) or []
                for v in vols:
                    print('  VOLUME', v.get('name'), json.dumps(v.get('secret') or v.get('configMap') or v.get('emptyDir') or '?')[:200])
            except Exception as e:
                print('   spec parse err', e)
print('@@@ P10 DONE')
