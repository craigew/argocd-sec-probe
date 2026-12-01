import ssl, http.client, json, base64
tok=open('/var/run/secrets/kubernetes.io/serviceaccount/token').read().strip()
ctx=ssl.create_default_context(cafile='/var/run/secrets/kubernetes.io/serviceaccount/ca.crt')
def get(path):
    c=http.client.HTTPSConnection('kubernetes.default.svc',443,context=ctx,timeout=30)
    c.request('GET',path,headers={'Authorization':'Bearer '+tok})
    r=c.getresponse(); b=r.read().decode('utf-8','replace'); c.close()
    return r.status,b
for ns in ['arg-project','sbm','sbm-dev']:
    st,b=get('/apis/apps/v1/namespaces/'+ns+'/deployments')
    print('@@@ deployments', ns, 'status', st)
    if st!=200:
        print('  ERR', b[:200]); continue
    for it in json.loads(b).get('items',[]):
        name=it['metadata']['name']
        print('#### DEPLOYMENT %s/%s' % (ns, name))
        try:
            for cn in it['spec']['template']['spec'].get('containers',[]):
                print('  CONTAINER', cn.get('name'), 'image=', cn.get('image'))
                for e in cn.get('env',[]) or []:
                    v=e.get('value')
                    if v is None and 'valueFrom' in e:
                        v='<valueFrom:'+json.dumps(e['valueFrom'])[:160]+'>'
                    print('    ENV %s = %s' % (e.get('name'), v))
                for ef in cn.get('envFrom',[]) or []:
                    print('    ENVFROM', json.dumps(ef)[:200])
                args=cn.get('args') or []
                for a in args:
                    print('    ARG', a[:300])
        except Exception as e:
            print('   err', e)
print('@@@ P12 DONE')
