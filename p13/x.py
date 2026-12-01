import ssl, http.client, json, urllib.request
# reach internal arg-backend
def get(url, headers=None):
    try:
        req=urllib.request.Request(url, headers=headers or {})
        r=urllib.request.urlopen(req, timeout=15)
        b=r.read().decode('utf-8','replace')
        return r.status, b
    except urllib.error.HTTPError as e:
        return e.code, e.read().decode('utf-8','replace')[:500]
    except Exception as e:
        return -1, str(e)[:200]
base='http://arg-backend-service.arg-project.svc.cluster.local:8000'
for p in ['/', '/docs', '/openapi.json', '/redoc', '/health', '/api', '/api/v1', '/api/docs', '/docs/']:
    st,b=get(base+p)
    print('### GET %s -> %s' % (p, st))
    print(b[:600])
    print()
print('@@@ P13 DONE')
