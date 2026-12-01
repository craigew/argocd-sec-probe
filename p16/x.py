import importlib
for m in ['psycopg2','psycopg','pymongo','neo4j','boto3','requests']:
    try:
        importlib.import_module(m)
        print('MOD', m, 'AVAILABLE')
    except Exception as e:
        print('MOD', m, 'absent')
# try psycopg2 to postgres-service.sbm:80
try:
    import psycopg2
    for db in ['postgres','sbm']:
        try:
            c=psycopg2.connect(host='postgres-service.sbm.svc.cluster.local', port=80, user='postgres', password='Admin123', dbname=db, connect_timeout=8)
            cur=c.cursor(); cur.execute('SELECT datname FROM pg_database'); dbs=[r[0] for r in cur.fetchall()]
            print('PG connect OK db=',db,'databases=',dbs)
            c.close(); break
        except Exception as e:
            print('PG db=%s err %s' % (db, str(e)[:200]))
except Exception as e:
    print('no psycopg2', e)
# kubeflow minio pods
import ssl, http.client, json
tok=open('/var/run/secrets/kubernetes.io/serviceaccount/token').read().strip()
ctx=ssl.create_default_context(cafile='/var/run/secrets/kubernetes.io/serviceaccount/ca.crt')
def get(path):
    c=http.client.HTTPSConnection('kubernetes.default.svc',443,context=ctx,timeout=20)
    c.request('GET',path,headers={'Authorization':'Bearer '+tok})
    r=c.getresponse(); b=r.read().decode('utf-8','replace'); c.close()
    return r.status,b
st,b=get('/api/v1/namespaces/kubeflow/services')
print('\nkubeflow services status', st)
if st==200:
    for it in json.loads(b).get('items',[]):
        sp=it.get('spec',{}); print('  SVC', it['metadata']['name'], 'ports=', [(p.get('port'),p.get('targetPort')) for p in sp.get('ports',[])], 'type=',sp.get('type'))
st,b=get('/api/v1/namespaces/kubeflow/pods')
print('\nkubeflow pods (minio/ml-pipeline) status', st)
if st==200:
    for it in json.loads(b).get('items',[]):
        nm=it['metadata']['name']
        if 'minio' in nm or 'ml-pipeline' in nm:
            print('  POD', nm, it.get('status',{}).get('phase'))
print('@@@ P16 DONE')
