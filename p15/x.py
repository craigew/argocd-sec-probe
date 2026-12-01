import ssl, http.client, json, base64, urllib.request
def get(url, headers=None, timeout=15):
    try:
        req=urllib.request.Request(url, headers=headers or {})
        r=urllib.request.urlopen(req, timeout=timeout)
        return r.status, r.read().decode('utf-8','replace')
    except urllib.error.HTTPError as e:
        return e.code, e.read().decode('utf-8','replace')[:400]
    except Exception as e:
        return -1, str(e)[:200]

# tools availability
import shutil
for t in ['psql','cypher-shell','mongosh','mongo','curl','wget','python3']:
    print('TOOL', t, shutil.which(t) or 'absent')

# 1. Neo4j (arg-neo4j, neo4j/AltenLabSophia2023)
print('\n=== Neo4j auth check (7474) ===')
st,b=get('http://arg-neo4j-lb-neo4j.arg-project.svc.cluster.local:7474')
print('GET / ->', st, b[:200])
import base64 as b64
auth=b64.b64encode(b'neo4j:AltenLabSophia2023').decode()
print('\n=== Neo4j tx/commit count nodes ===')
st,b=get('http://arg-neo4j-lb-neo4j.arg-project.svc.cluster.local:7474/db/neo4j/tx/commit', headers={'Authorization':'Basic '+auth,'Content-Type':'application/json'})
print('GET tx/commit ->', st, b[:200])
# POST query
try:
    req=urllib.request.Request('http://arg-neo4j-lb-neo4j.arg-project.svc.cluster.local:7474/db/neo4j/tx/commit',
        data=json.dumps({"statements":[{"statement":"MATCH (n) RETURN count(n) AS cnt"}]}).encode(),
        headers={'Authorization':'Basic '+auth,'Content-Type':'application/json'})
    r=urllib.request.urlopen(req, timeout=20)
    print('POST count ->', r.status, r.read().decode()[:400])
except Exception as e:
    print('POST count err', str(e)[:300])

# 2. MinIO health
print('\n=== MinIO health (kubeflow) ===')
st,b=get('http://minio-service.kubeflow.svc.cluster.local:9000/minio/health/live')
print('health/live ->', st, b[:200])

# 3. Postgres (sbm) reachability
print('\n=== Postgres sbm reachability ===')
import socket
for host,port in [('postgres-service.sbm.svc.cluster.local',80),('postgres-service.sbm.svc.cluster.local',5432)]:
    try:
        s=socket.create_connection((host,port),timeout=5); s.close()
        print(host,port,'OPEN')
    except Exception as e:
        print(host,port,'closed', str(e)[:120])
print('@@@ P15 DONE')
