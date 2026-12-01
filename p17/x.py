import urllib.request, json
def get(url, timeout=15):
    try:
        req=urllib.request.Request(url)
        r=urllib.request.urlopen(req, timeout=timeout)
        return r.status, r.read().decode('utf-8','replace')
    except urllib.error.HTTPError as e:
        return e.code, e.read().decode('utf-8','replace')[:400]
    except Exception as e:
        return -1, str(e)[:200]
# Kubeflow Pipelines API via UI service (port 80) and via ml-pipeline (8888)
for base in ['http://ml-pipeline-ui.kubeflow.svc.cluster.local',
             'http://ml-pipeline.kubeflow.svc.cluster.local:8888']:
    for p in ['/apis/v1beta1/pipelines', '/apis/v1beta1/experiments', '/apis/v1beta1/runs', '/apis/v1beta1/healthz']:
        st,b=get(base+p)
        print('### GET %s%s -> %s' % (base, p, st))
        print(b[:500])
        print()
print('@@@ P17 DONE')
