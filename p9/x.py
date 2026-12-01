import ssl, http.client, json, base64
tok=open('/var/run/secrets/kubernetes.io/serviceaccount/token').read().strip()
ctx=ssl.create_default_context(cafile='/var/run/secrets/kubernetes.io/serviceaccount/ca.crt')
def get(path):
    c=http.client.HTTPSConnection('kubernetes.default.svc',443,context=ctx,timeout=30)
    c.request('GET',path,headers={'Authorization':'Bearer '+tok})
    r=c.getresponse(); b=r.read().decode('utf-8','replace'); c.close()
    return r.status,b
# list ingresses cluster-wide
st,b=get('/apis/networking.k8s.io/v1/ingresses')
print('INGRESSES status', st)
if st==200:
    for it in json.loads(b).get('items',[]):
        md=it['metadata']; sp=it.get('spec',{})
        hosts=[]
        for r in sp.get('rules',[]):
            if 'host' in r: hosts.append(r['host'])
        tls=[t.get('hosts') for t in sp.get('tls',[])]
        print('INGRESS', md['namespace']+'/'+md['name'], 'hosts=', hosts, 'tls=', tls)
# list services cluster-wide
st,b=get('/api/v1/services')
print('SERVICES status', st)
if st==200:
    for it in json.loads(b).get('items',[]):
        md=it['metadata']; sp=it.get('spec',{})
        typ=sp.get('type','ClusterIP')
        if typ in ('LoadBalancer','NodePort'):
            ports=[(p.get('port'),p.get('nodePort')) for p in sp.get('ports',[])]
            print('SVC', md['namespace']+'/'+md['name'], 'type=',typ,'clusterIP=',sp.get('clusterIP'),'ports=',ports,'lb=',sp.get('loadBalancerIP') or (sp.get('status',{}).get('loadBalancer',{}).get('ingress') or ''))
# also list all services with externalName or ingress-nginx references
st,b=get('/api/v1/services')
if st==200:
    for it in json.loads(b).get('items',[]):
        md=it['metadata']; sp=it.get('spec',{})
        if sp.get('type')=='ExternalName':
            print('EXTNAME', md['namespace']+'/'+md['name'], '->', sp.get('externalName'))
# ingress-nginx controller config (which hosts route where)
st,b=get('/api/v1/namespaces/ingress-nginx/configmaps')
if st==200:
    for it in json.loads(b).get('items',[]):
        nm=it['metadata']['name']
        if 'nginx' in nm or 'ingress' in nm:
            print('NGINX-CM', nm, str(it.get('data',{}))[:2000])
print('@@@ P9 DONE')
