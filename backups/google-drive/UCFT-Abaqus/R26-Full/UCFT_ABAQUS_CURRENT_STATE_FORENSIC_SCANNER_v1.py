# -*- coding: mbcs -*-
"""
UCFT_ABAQUS_CURRENT_STATE_FORENSIC_SCANNER_v1.py
Abaqus/CAE R2019x, Python 2.7 compatible.

Deep current-state forensic scanner. It reads the CURRENTLY OPEN mdb, exports
all current Models to new INP files through temporary Jobs, and writes a ZIP
package containing file/script provenance, CAE manifests, complete mesh
coordinates/connectivity, region/relation geometry and evidence-based geometry
candidates. It never opens another CAE, saves the CAE, submits a Job or builds a
new analysis model.

Fixed outcome boundary:
    MANUAL_REVIEW_REQUIRED = TRUE
    MODEL_BUILD_AUTHORIZED = FALSE
"""
from __future__ import print_function
from abaqus import mdb
from abaqusConstants import ANALYSIS, DEFAULT, OFF, ODB, PERCENTAGE
import os, re, sys, csv, json, gzip, math, time, zipfile, hashlib
import datetime, traceback
from collections import OrderedDict, deque

SCHEMA_VERSION = '1.0'
ROOT_DIR = r'C:\03SCI\abaqus-UCFT test'
EXPECTED_CAE_PATH = os.path.join(ROOT_DIR, 'GS_boundary.cae')
OUTPUT_ROOT = os.path.join(ROOT_DIR, 'new temp')
HASH_CHUNK = 4 * 1024 * 1024
TEXT_LIMIT = 32 * 1024 * 1024
PROGRESS_EVERY = 50000
TRACKED_EXTENSIONS = set(['.cae','.inp','.py','.rpy','.jnl','.rec','.txt','.md','.json','.csv','.odb','.fil','.dat','.msg','.sta','.log','.com','.prt','.sim','.lck','.res','.mdl'])
TEXT_EXTENSIONS = set(['.inp','.py','.rpy','.jnl','.rec','.txt','.md','.json','.csv','.dat','.msg','.sta','.log','.com','.prt','.res','.mdl'])
RESULT_EXTENSIONS = set(['.inp','.odb','.fil','.dat','.msg','.sta','.log','.com','.prt','.sim','.res'])
REGION_ATTRS = ['nodes','elements','vertices','edges','faces','cells','referencePoints','side1Elements','side2Elements','side12Elements','end1Elements','end2Elements','circumElements','face1Elements','face2Elements','face3Elements','face4Elements','face5Elements','face6Elements']
REL_REGION_ATTRS = ['region','master','slave','main','secondary','surface','controlPoint','embeddedRegion','hostRegion']
REL_VALUE_ATTRS = ['createStepName','suppressed','amplitude','distributionType','fieldName','localCsys','u1','u2','u3','ur1','ur2','ur3','cf1','cf2','cf3','m1','m2','m3','magnitude','directionVector','follower','adjust','thickness','tieRotations','constraintEnforcement','couplingType','influenceRadius','interactionProperty','property','sliding','enforcement','adjustMethod','initialClearance']
END_TOKENS = ['KJ','JIAO','DAOJIAO','HINGE','KNIFE','DB','DB-JIAO','END','LOAD','FIX','GS']
PBL_TOKENS = ['PBL','PIN','HOLE','PART-25','PART-27']

try:
    text_type = unicode
except NameError:
    text_type = str
try:
    integer_types = (int, long)
except NameError:
    integer_types = (int,)

def now_iso():
    return datetime.datetime.now().isoformat()
def now_stamp():
    return datetime.datetime.now().strftime('%Y%m%d_%H%M%S')
def s(v):
    try: return str(v)
    except Exception:
        try: return repr(v)
        except Exception: return '<unprintable>'
def u(v):
    if isinstance(v, text_type): return v
    if isinstance(v, str):
        for enc in ['mbcs','utf-8','latin-1']:
            try: return v.decode(enc)
            except Exception: pass
    try: return text_type(v)
    except Exception: return text_type(s(v))
def j(v, depth=0):
    if depth > 10: return s(v)
    if v is None or isinstance(v, (bool, float) + integer_types): return v
    if isinstance(v, text_type): return v
    if isinstance(v, str):
        for enc in ['mbcs','utf-8','latin-1']:
            try: return v.decode(enc)
            except Exception: pass
        return u(v)
    if isinstance(v, dict):
        out = OrderedDict()
        for k in sorted(v.keys(), key=lambda x:s(x)): out[s(k)] = j(v[k], depth+1)
        return out
    if isinstance(v, (list,tuple,set)): return [j(x, depth+1) for x in v]
    return s(v)
def ga(o,n,d=None):
    try: return getattr(o,n)
    except Exception: return d
def keys(r):
    try: return list(r.keys())
    except Exception: return []
def nlen(v):
    try: return len(v)
    except Exception: return 0
def npath(p): return os.path.normcase(os.path.abspath(p))
def same(a,b):
    try: return npath(a)==npath(b)
    except Exception: return False
def safe_name(v):
    x = re.sub(r'[^A-Za-z0-9_.-]+','_',s(v)).strip('._')
    return (x or 'UNNAMED')[:160]
def has_token(v,tokens):
    q=s(v).upper()
    return any(s(t).upper() in q for t in tokens)
def ff(v):
    try: return '%.15g' % float(v)
    except Exception: return ''
def fnum(v):
    try: return float(v)
    except Exception: return None
def inum(v):
    try: return int(float(v))
    except Exception: return None
def point_of(o):
    c=ga(o,'coordinates',None)
    if c is not None:
        try: return (float(c[0]),float(c[1]),float(c[2]))
        except Exception: pass
    p=ga(o,'pointOn',None)
    if p is not None:
        try:
            if len(p)==3 and isinstance(p[0],(int,float)): return (float(p[0]),float(p[1]),float(p[2]))
            p=p[0]; return (float(p[0]),float(p[1]),float(p[2]))
        except Exception: pass
    p=ga(o,'point',None)
    if p is not None:
        try: return (float(p[0]),float(p[1]),float(p[2]))
        except Exception: pass
    return None
def cent(points):
    if not points: return None
    q=float(len(points)); return (sum(x[0] for x in points)/q,sum(x[1] for x in points)/q,sum(x[2] for x in points)/q)
def bbox(points):
    if not points: return None
    xs=[x[0] for x in points]; ys=[x[1] for x in points]; zs=[x[2] for x in points]
    return {'xmin':min(xs),'xmax':max(xs),'ymin':min(ys),'ymax':max(ys),'zmin':min(zs),'zmax':max(zs)}
def bc(b):
    if not b: return None
    return ((b['xmin']+b['xmax'])/2.0,(b['ymin']+b['ymax'])/2.0,(b['zmin']+b['zmax'])/2.0)
def bl(b):
    if not b: return (0.,0.,0.)
    return (b['xmax']-b['xmin'],b['ymax']-b['ymin'],b['zmax']-b['zmin'])
def dominant(b):
    q=bl(b); i=max(range(3), key=lambda x:q[x]); return ('X','Y','Z')[i],q
def cross(a,b): return (a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0])
def sub(a,b): return (a[0]-b[0],a[1]-b[1],a[2]-b[2])
def unit(v):
    m=math.sqrt(v[0]*v[0]+v[1]*v[1]+v[2]*v[2])
    return None if m<=0 else (v[0]/m,v[1]/m,v[2]/m)
def sha_file(path):
    h=hashlib.sha256(); f=open(path,'rb')
    try:
        while True:
            q=f.read(HASH_CHUNK)
            if not q: break
            h.update(q)
    finally: f.close()
    return h.hexdigest().upper()
def sha_text(v):
    h=hashlib.sha256(); q=u(v).encode('utf-8'); h.update(q); return h.hexdigest().upper()
def mkdir(p):
    if not os.path.isdir(p): os.makedirs(p)
def progress(v): print('[%s] %s' % (datetime.datetime.now().strftime('%H:%M:%S'),v))
def write_json(path,data):
    q=json.dumps(j(data),ensure_ascii=False,indent=2,sort_keys=False)
    if isinstance(q,text_type): q=q.encode('utf-8')
    f=open(path,'wb'); f.write(q); f.write(b'\n'); f.close()
def write_text(path,q):
    if not isinstance(q,text_type): q=u(q)
    f=open(path,'wb'); f.write(q.encode('utf-8')); f.close()
def cv(v):
    if v is None: return ''
    if isinstance(v,float): return ff(v)
    if isinstance(v,(dict,list,tuple,set)): v=json.dumps(j(v),ensure_ascii=False,sort_keys=True)
    if isinstance(v,text_type): return v.encode('utf-8')
    return s(v)
def csv_open(path,headers,gz=False):
    f=gzip.open(path,'wb') if gz else open(path,'wb'); w=csv.writer(f); w.writerow([cv(x) for x in headers]); return f,w
def csv_write(path,headers,rows,gz=False):
    f,w=csv_open(path,headers,gz); c=0
    try:
        for r in rows: w.writerow([cv(r.get(h)) for h in headers]); c+=1
    finally: f.close()
    return c
def errlog(errors,scope,e): errors.append({'time':now_iso(),'scope':scope,'error':s(e),'traceback':traceback.format_exc()})
def unique_paths():
    st=now_stamp(); i=1
    while True:
        x=st if i==1 else st+'_v%d'%i; name='UCFT_FORENSIC_SCAN_'+x; d=os.path.join(OUTPUT_ROOT,name); z=os.path.join(OUTPUT_ROOT,name+'.zip')
        if not os.path.exists(d) and not os.path.exists(z): return name,d,z
        i+=1
def make_dirs(scan):
    p={'root':scan,'inp':os.path.join(scan,'03_EXPORTED_INP'),'manifest':os.path.join(scan,'04_MODEL_MANIFEST'),'geometry':os.path.join(scan,'05_GEOMETRY'),'regions':os.path.join(scan,'06_REGIONS'),'relations':os.path.join(scan,'07_MODEL_RELATIONS'),'compare':os.path.join(scan,'08_COMPARISONS'),'hash':os.path.join(scan,'09_HASHES')}
    for x in p.values(): mkdir(x)
    return p

# -----------------------------------------------------------------------------
# File and script provenance
# -----------------------------------------------------------------------------
def scan_files(scan_dir):
    progress('Hashing current project files...')
    rec=[]; names={}; fam={}; count=0
    for root,dirs,files in os.walk(ROOT_DIR):
        dirs[:]=[d for d in dirs if not same(os.path.join(root,d),scan_dir)]
        for fn in files:
            p=os.path.abspath(os.path.join(root,fn))
            if npath(p).startswith(npath(scan_dir)+os.sep): continue
            ext=os.path.splitext(fn)[1].lower(); key=fn.lower(); names.setdefault(key,[]).append(p)
            stem=os.path.splitext(fn)[0]
            if ext in RESULT_EXTENSIONS: fam.setdefault((npath(root),stem.lower()),[]).append(ext)
            r=OrderedDict([('absolute_path',p),('relative_path',os.path.relpath(p,ROOT_DIR)),('filename',fn),('extension',ext),('size_bytes',None),('created_time',None),('modified_time',None),('sha256',None),('readable',False),('empty_file',None),('inside_new_temp','new temp' in p.lower()),('inside_temp',(os.sep+'temp'+os.sep).lower() in p.lower()),('tracked_extension',ext in TRACKED_EXTENSIONS),('file_class','TEXT_CANDIDATE' if ext in TEXT_EXTENSIONS else 'BINARY_OR_UNKNOWN'),('error',None)])
            try:
                r['size_bytes']=os.path.getsize(p); r['empty_file']=r['size_bytes']==0; r['created_time']=datetime.datetime.fromtimestamp(os.path.getctime(p)).isoformat(); r['modified_time']=datetime.datetime.fromtimestamp(os.path.getmtime(p)).isoformat(); r['sha256']=sha_file(p); r['readable']=True
            except Exception as e: r['error']=s(e)
            rec.append(r); count+=1
            if count%100==0: progress('  files hashed: %d'%count)
    hb=dict((x['absolute_path'],x['sha256']) for x in rec)
    for r in rec:
        g=names.get(r['filename'].lower(),[]); hs=set(hb.get(x) for x in g if hb.get(x)); r['same_basename_count']=len(g); r['same_basename_hashes_identical']=len(hs)<=1
        stem=os.path.splitext(r['filename'])[0]; exts=sorted(set(fam.get((npath(os.path.dirname(r['absolute_path'])),stem.lower()),[]))) if r['extension'] in RESULT_EXTENSIONS else []
        r['result_family_extensions']=exts; r['orphan_result_file']=bool(exts and r['extension']!='.inp' and '.inp' not in exts); r['orphan_script']=r['extension']=='.py' and r['empty_file']
    rec.sort(key=lambda x:npath(x['absolute_path'])); progress('File inventory complete: %d'%len(rec)); return rec

def read_text_limited(path):
    if os.path.getsize(path)>TEXT_LIMIT: raise RuntimeError('text scan limit exceeded')
    q=open(path,'rb').read()
    for enc in ['utf-8-sig','mbcs','latin-1']:
        try: return q.decode(enc)
        except Exception: pass
    return q.decode('latin-1','ignore')
def rxlist(text,pat,flags=0):
    out=[]
    for v in re.findall(pat,text,flags):
        if isinstance(v,tuple): v=next((x for x in v if x),'')
        if v and v not in out: out.append(v)
    return out
def role(text):
    q=text.lower(); out=[]
    if 'modelfrominputfile' in q or re.search(r'\bmdb\.model\s*\(',q): out.append('CAE_MODEL_BUILDER')
    if 'writeinput' in q and 'submit' not in q: out.append('INP_GENERATOR')
    if 'jobfrominputfile' in q or re.search(r'\bmdb\.job\s*\(',q): out.append('JOB_DRIVER')
    if '*dynamic, explicit' in q or 'dynamicexplicitstep' in q: out.append('EXPLICIT_CONVERTER')
    if '*static, riks' in q or 'staticriksstep' in q: out.append('RIKS_CONVERTER')
    if '*static' in q and 'riks' not in q: out.append('STANDARD_CONVERTER')
    if 'constrainedsketch' in q or 'basefeature' in q: out.append('GEOMETRY_GENERATOR')
    if 'audit' in q or 'scanner' in q or 'manifest' in q: out.append('AUDIT_TOOL')
    if ('read-only' in q or 'readonly' in q) and 'writeinput' not in q: out.append('READ_ONLY_SCANNER')
    if 'model suite' in q or 'model_suite' in q: out.append('MODEL_SUITE_IMPORTER')
    return sorted(set(out)) or ['UNKNOWN']
def scan_scripts(files):
    progress('Static-scanning current Python scripts...'); out=[]
    for x in files:
        if x['extension']!='.py': continue
        r=OrderedDict([('path',x['absolute_path']),('relative_path',x['relative_path']),('sha256',x['sha256']),('size_bytes',x['size_bytes']),('line_count',None),('docstring',''),('imports',[]),('function_names',[]),('uppercase_constants',[]),('hardcoded_paths',[]),('cae_references',[]),('model_references',[]),('job_references',[]),('inp_references',[]),('odb_references',[]),('fil_references',[]),('named_objects',[]),('version_tokens',[]),('api_flags',OrderedDict()),('SCRIPT_ROLE',['UNKNOWN']),('PROVENANCE_CONFIDENCE','UNRESOLVED'),('normalized_sha256',None),('read_error',None)])
        try:
            t=read_text_limited(x['absolute_path']); r['line_count']=len(t.splitlines())
            m=re.match(r'^\s*(?:#.*\n\s*)*(?:[uUrR]{0,2})?("""|\'\'\')(.*?)(?:\1)',t,re.S); r['docstring']=(m.group(2).strip()[:12000] if m else '')
            r['imports']=sorted(set([a or b for a,b in re.findall(r'^\s*(?:from\s+([A-Za-z0-9_.]+)\s+import|import\s+([A-Za-z0-9_.]+))',t,re.M) if a or b]))
            r['function_names']=rxlist(t,r'^\s*def\s+([A-Za-z_][A-Za-z0-9_]*)\s*\(',re.M); r['uppercase_constants']=rxlist(t,r'^\s*([A-Z][A-Z0-9_]{2,})\s*=',re.M)
            r['hardcoded_paths']=rxlist(t,r'([A-Za-z]:\\[^\'"\r\n]+)',re.I); r['cae_references']=rxlist(t,r'([A-Za-z0-9_. -]+\.cae)',re.I); r['model_references']=rxlist(t,r'(UCFT_[A-Za-z0-9_.-]+)',re.I); r['job_references']=rxlist(t,r'(Job[_-][A-Za-z0-9_.-]+)',re.I); r['inp_references']=rxlist(t,r'([A-Za-z0-9_. -]+\.inp)',re.I); r['odb_references']=rxlist(t,r'([A-Za-z0-9_. -]+\.odb)',re.I); r['fil_references']=rxlist(t,r'([A-Za-z0-9_. -]+\.fil)',re.I)
            objs=[]
            for pat in [r'name\s*=\s*[\'\"]([^\'\"]+)[\'\"]',r'nset\s*=\s*([A-Za-z0-9_.-]+)',r'elset\s*=\s*([A-Za-z0-9_.-]+)',r'surface\s*=\s*([A-Za-z0-9_.-]+)']: objs.extend(rxlist(t,pat,re.I))
            r['named_objects']=sorted(set(objs))[:5000]; r['version_tokens']=sorted(set(tok for tok in ['T120','T360','GS','KJ','BUCKLE','EXPLICIT','STATIC','RIKS','0707','JIAO','DB','V23','V3'] if tok in t.upper()))
            pats=OrderedDict([('calls_openMdb',r'\bopenMdb\s*\('),('calls_ModelFromInputFile',r'\bModelFromInputFile\s*\('),('calls_mdb_Model',r'\bmdb\.Model\s*\('),('calls_mdb_Job',r'\bmdb\.Job\s*\('),('calls_JobFromInputFile',r'\bJobFromInputFile\s*\('),('calls_writeInput',r'\bwriteInput\s*\('),('calls_submit',r'\bsubmit\s*\('),('calls_save',r'\bmdb\.save\s*\('),('calls_saveAs',r'\bmdb\.saveAs\s*\('),('calls_keyword_sync',r'keywordBlock\.synchVersions\s*\('),('calls_keyword_insert_replace',r'keywordBlock\.(?:insert|replace)\s*\('),('deletes_model',r'del\s+mdb\.models\s*\['),('deletes_job',r'del\s+mdb\.jobs\s*\[')])
            for k,p in pats.items(): r['api_flags'][k]=re.search(p,t,re.I) is not None
            norm='\n'.join(re.sub(r'\s+',' ',z.strip()) for z in t.splitlines() if z.strip() and not z.strip().startswith('#')); r['normalized_sha256']=sha_text(norm); r['SCRIPT_ROLE']=role(t); r['PROVENANCE_CONFIDENCE']='HIGH' if r['function_names'] and r['hardcoded_paths'] else 'MEDIUM'
        except Exception as e: r['read_error']=s(e); r['PROVENANCE_CONFIDENCE']='LOW'
        out.append(r)
    groups={}
    for r in out:
        if r['normalized_sha256']: groups.setdefault(r['normalized_sha256'],[]).append(r['path'])
    for r in out: r['normalized_equivalent_group']=groups.get(r['normalized_sha256'],[]); r['normalized_equivalent_count']=len(r['normalized_equivalent_group'])
    progress('Script provenance complete: %d'%len(out)); return out

# -----------------------------------------------------------------------------
# CAE state and mesh helpers
# -----------------------------------------------------------------------------
def model_counts(model): return OrderedDict([('parts',len(keys(model.parts))),('instances',len(keys(model.rootAssembly.instances))),('steps',len(keys(model.steps))),('interactions',len(keys(model.interactions))),('constraints',len(keys(model.constraints))),('boundary_conditions',len(keys(model.boundaryConditions))),('loads',len(keys(model.loads))),('field_outputs',len(keys(model.fieldOutputRequests))),('history_outputs',len(keys(model.historyOutputRequests)))])
def state():
    q=OrderedDict([('cae_path',s(ga(mdb,'pathName',''))),('model_keys',sorted(keys(mdb.models))),('job_keys',sorted(keys(mdb.jobs))),('model_counts',OrderedDict())])
    for name in q['model_keys']:
        try: q['model_counts'][name]=model_counts(mdb.models[name])
        except Exception as e: q['model_counts'][name]={'ERROR':s(e)}
    return q
def state_compare(a,b): return OrderedDict([('MODEL_KEYS_UNCHANGED',a['model_keys']==b['model_keys']),('PERMANENT_JOB_KEYS_UNCHANGED',a['job_keys']==b['job_keys']),('MODEL_REPOSITORY_COUNTS_UNCHANGED',a['model_counts']==b['model_counts']),('CAE_PATH_UNCHANGED',a['cae_path']==b['cae_path'])])
def node_lookup(nodes):
    d={}
    for i,n in enumerate(nodes):
        d[i]=n; lab=ga(n,'label',None)
        if lab is not None: d[lab]=n
    return d
def element_nodes(e,lookup):
    m=ga(e,'getNodes',None)
    if m:
        try:
            q=list(m())
            if q: return q
        except Exception: pass
    return [lookup[x] for x in ga(e,'connectivity',[]) if x in lookup]
def elem_data(e,lookup):
    ns=element_nodes(e,lookup); pts=[point_of(n) for n in ns]; pts=[x for x in pts if x is not None]; c=cent(pts); b=bbox(pts)
    return ns,pts,c,b
def elem_normal(e,lookup):
    ns=element_nodes(e,lookup)
    if len(ns)<3: return None
    p=[point_of(x) for x in ns[:3]]
    if any(x is None for x in p): return None
    return unit(cross(sub(p[1],p[0]),sub(p[2],p[0])))
def shell_type(t):
    q=s(t).upper(); return q.startswith('S') or q.startswith('M3D') or q.startswith('STRI')
def obj_bbox(o):
    pts=[]
    for n in ga(o,'nodes',[]) or []:
        p=point_of(n)
        if p: pts.append(p)
    if not pts:
        for a in ['vertices','referencePoints']:
            for x in ga(o,a,[]) or []:
                p=point_of(x)
                if p: pts.append(p)
    return bbox(pts)
def model_bbox(model):
    pts=[]
    for name in keys(model.rootAssembly.instances):
        for n in model.rootAssembly.instances[name].nodes:
            p=point_of(n)
            if p: pts.append(p)
    for k in keys(model.rootAssembly.referencePoints):
        p=point_of(model.rootAssembly.referencePoints[k])
        if p: pts.append(p)
    return bbox(pts)
def sect_material(model):
    return dict((name,s(ga(model.sections[name],'material',None))) for name in keys(model.sections))
def elem_section(part):
    d={}
    try:
        for a in part.sectionAssignments:
            sec=s(ga(a,'sectionName','')); reg=ga(a,'region',None)
            for e in ga(reg,'elements',[]) or []: d[ga(e,'label',None)]=sec
    except Exception: pass
    return d
def attrs(o,names):
    d=OrderedDict()
    if o is None: return d
    for n in names:
        try: d[n]=j(getattr(o,n))
        except Exception: pass
    return d

# -----------------------------------------------------------------------------
# Region, native geometry and deep mesh export
# -----------------------------------------------------------------------------
def region_members(reg):
    out=[]; seen=set()
    if reg is None: return out
    for a in REGION_ATTRS:
        q=ga(reg,a,None)
        if q is None: continue
        try:
            for x in q:
                key=(a,s(ga(x,'instanceName','')),s(ga(x,'label',ga(x,'index',None))),s(point_of(x)))
                if key not in seen: seen.add(key); out.append((a,x))
        except Exception: pass
    return out
def item_points(x):
    p=point_of(x)
    if p: return [p]
    m=ga(x,'getNodes',None)
    if m:
        try: return [p for p in [point_of(n) for n in m()] if p]
        except Exception: pass
    return []
def region_summary(reg):
    mem=region_members(reg); pts=[]; counts={}; inst=set(); labels=[]
    for a,x in mem:
        counts[a]=counts.get(a,0)+1; q=s(ga(x,'instanceName',''))
        if q: inst.add(q)
        lab=ga(x,'label',ga(x,'index',None))
        if lab is not None: labels.append(lab)
        pts.extend(item_points(x))
    b=bbox(pts); c=bc(b)
    return {'member_counts':counts,'instance_names':sorted(inst),'member_labels':labels,'point_count':len(pts),'xmin':b['xmin'] if b else None,'xmax':b['xmax'] if b else None,'ymin':b['ymin'] if b else None,'ymax':b['ymax'] if b else None,'zmin':b['zmin'] if b else None,'zmax':b['zmax'] if b else None,'centroid_x':c[0] if c else None,'centroid_y':c[1] if c else None,'centroid_z':c[2] if c else None,'repr':s(reg)}
def relation_record(name,o,model):
    regs=OrderedDict()
    for a in REL_REGION_ATTRS:
        q=ga(o,a,None)
        if q is not None: regs[a]=region_summary(q)
    sv=OrderedDict(); m=ga(o,'getValuesInStep',None)
    if m:
        for step in keys(model.steps):
            if s(step).upper()=='INITIAL': continue
            try: sv[step]=attrs(m(stepName=step),REL_VALUE_ATTRS)
            except Exception as e: sv[step]={'status':'UNAVAILABLE','error':s(e)}
    return OrderedDict([('name',name),('object_type',o.__class__.__name__),('attributes',attrs(o,REL_VALUE_ATTRS)),('regions',regs),('step_values',sv),('repr',s(o))])
def native_size(o):
    m=ga(o,'getSize',None)
    if not m: return None
    for kw in [{'printResults':False},{}]:
        try: return float(m(**kw))
        except Exception: pass
    return None
def native_radius(o):
    m=ga(o,'getRadius',None)
    if not m: return None
    try: return float(m())
    except Exception: return None
def native_normal(o,p):
    m=ga(o,'getNormal',None)
    if not m: return None
    for kw in ([{'point':p},{}] if p else [{}]):
        try:
            q=m(**kw); return (float(q[0]),float(q[1]),float(q[2]))
        except Exception: pass
    return None
def native_related(o):
    d={}
    for mname in ['getVertices','getEdges','getFaces']:
        m=ga(o,mname,None)
        if m:
            try: d[mname]=list(m())
            except Exception: pass
    return d
def export_native(model_name,model,gdir):
    headers=['schema_version','model','part','entity_kind','entity_index','point_x','point_y','point_z','size','radius','normal_x','normal_y','normal_z','related_indices','coordinate_system','unit_assumption','extraction_method','status']
    handles={}
    for key in ['vertices','edges','faces','cells']: handles[key]=csv_open(os.path.join(gdir,'native_%s.csv.gz'%key),headers,True)
    counts={k:0 for k in handles}; radii=[]
    try:
        for pn in sorted(keys(model.parts)):
            part=model.parts[pn]
            for key,kind,seq in [('vertices','VERTEX',ga(part,'vertices',[])),('edges','EDGE',ga(part,'edges',[])),('faces','FACE',ga(part,'faces',[])),('cells','CELL',ga(part,'cells',[]))]:
                w=handles[key][1]
                for o in seq:
                    p=point_of(o); size=native_size(o); rad=native_radius(o); norm=native_normal(o,p)
                    row={'schema_version':SCHEMA_VERSION,'model':model_name,'part':pn,'entity_kind':kind,'entity_index':ga(o,'index',ga(o,'label',None)),'point_x':p[0] if p else None,'point_y':p[1] if p else None,'point_z':p[2] if p else None,'size':size,'radius':rad,'normal_x':norm[0] if norm else None,'normal_y':norm[1] if norm else None,'normal_z':norm[2] if norm else None,'related_indices':native_related(o),'coordinate_system':'PART_LOCAL_XYZ','unit_assumption':'NO_UNIT_CONVERSION_APPLIED','extraction_method':'DIRECT_CAE_NATIVE_GEOMETRY','status':'AVAILABLE' if p else 'UNAVAILABLE_IN_CAE_API'}
                    w.writerow([cv(row.get(h)) for h in headers]); counts[key]+=1
                    if rad is not None and p: radii.append({'model':model_name,'part':pn,'entity_kind':kind,'entity_index':row['entity_index'],'center_x':p[0],'center_y':p[1],'center_z':p[2],'radius':rad,'EVIDENCE_CLASS':'DIRECT_CAE_OBJECT','CONFIDENCE':'HIGH'})
    finally:
        for f,w in handles.values(): f.close()
    return counts,radii
def membership(repo):
    nm={}; em={}
    for name in keys(repo):
        reg=repo[name]
        for n in ga(reg,'nodes',[]) or []: nm.setdefault((s(ga(n,'instanceName','')),ga(n,'label',None)),[]).append(name)
        for e in ga(reg,'elements',[]) or []: em.setdefault((s(ga(e,'instanceName','')),ga(e,'label',None)),[]).append(name)
    return nm,em
def export_basic_tables(model_name,model,gdir):
    ph=['schema_version','model','part','dimensionality','type','geometry_validity','native_geometry_candidate','orphan_mesh_candidate','node_count','element_count','vertex_count','edge_count','face_count','cell_count','set_count','surface_count','section_assignment_count','datum_count','reference_point_count','xmin','xmax','ymin','ymax','zmin','zmax','centroid_x','centroid_y','centroid_z','coordinate_system','unit_assumption','extraction_method']; pr=[]; ps=OrderedDict()
    for pn in sorted(keys(model.parts)):
        p=model.parts[pn]; b=obj_bbox(p); c=bc(b); native=sum(nlen(ga(p,a,[])) for a in ['vertices','edges','faces','cells'])>0
        r={'schema_version':SCHEMA_VERSION,'model':model_name,'part':pn,'dimensionality':s(ga(p,'dimensionality',None)),'type':s(ga(p,'type',None)),'geometry_validity':s(ga(p,'geometryValidity',None)),'native_geometry_candidate':native,'orphan_mesh_candidate':nlen(p.nodes)>0 and not native,'node_count':nlen(p.nodes),'element_count':nlen(p.elements),'vertex_count':nlen(ga(p,'vertices',[])),'edge_count':nlen(ga(p,'edges',[])),'face_count':nlen(ga(p,'faces',[])),'cell_count':nlen(ga(p,'cells',[])),'set_count':len(keys(p.sets)),'surface_count':len(keys(p.surfaces)),'section_assignment_count':nlen(ga(p,'sectionAssignments',[])),'datum_count':len(keys(p.datums)),'reference_point_count':len(keys(p.referencePoints)),'xmin':b['xmin'] if b else None,'xmax':b['xmax'] if b else None,'ymin':b['ymin'] if b else None,'ymax':b['ymax'] if b else None,'zmin':b['zmin'] if b else None,'zmax':b['zmax'] if b else None,'centroid_x':c[0] if c else None,'centroid_y':c[1] if c else None,'centroid_z':c[2] if c else None,'coordinate_system':'PART_LOCAL_XYZ','unit_assumption':'NO_UNIT_CONVERSION_APPLIED','extraction_method':'DIRECT_CAE_OBJECT'}; pr.append(r); ps[pn]=r
    csv_write(os.path.join(gdir,'parts.csv'),ph,pr)
    ih=['schema_version','model','instance','part_name','dependent','suppressed','node_count','element_count','element_types','transformation','xmin','xmax','ymin','ymax','zmin','zmax','centroid_x','centroid_y','centroid_z','coordinate_system','unit_assumption','extraction_method']; ir=[]; ins=OrderedDict()
    for name in sorted(keys(model.rootAssembly.instances)):
        o=model.rootAssembly.instances[name]; b=obj_bbox(o); c=bc(b); et={}
        for e in o.elements: et[s(ga(e,'type','UNKNOWN'))]=et.get(s(ga(e,'type','UNKNOWN')),0)+1
        pos=None; m=ga(o,'getPosition',None)
        if m:
            try: pos=s(m())
            except Exception: pass
        r={'schema_version':SCHEMA_VERSION,'model':model_name,'instance':name,'part_name':s(ga(o,'partName',None)),'dependent':s(ga(o,'dependent',None)),'suppressed':s(ga(o,'suppressed',None)),'node_count':nlen(o.nodes),'element_count':nlen(o.elements),'element_types':et,'transformation':pos,'xmin':b['xmin'] if b else None,'xmax':b['xmax'] if b else None,'ymin':b['ymin'] if b else None,'ymax':b['ymax'] if b else None,'zmin':b['zmin'] if b else None,'zmax':b['zmax'] if b else None,'centroid_x':c[0] if c else None,'centroid_y':c[1] if c else None,'centroid_z':c[2] if c else None,'coordinate_system':'ASSEMBLY_GLOBAL_XYZ','unit_assumption':'NO_UNIT_CONVERSION_APPLIED','extraction_method':'DIRECT_CAE_INSTANCE'}; ir.append(r); ins[name]=r
    csv_write(os.path.join(gdir,'instances.csv'),ih,ir); return ps,ins
def export_mesh(model_name,model,gdir):
    pn_h=['schema_version','model','part','node_label','local_x','local_y','local_z','set_names','coordinate_hash_key','coordinate_system','unit_assumption','extraction_method']; pe_h=['schema_version','model','part','element_label','element_type','connectivity','node_labels','centroid_x','centroid_y','centroid_z','xmin','xmax','ymin','ymax','zmin','zmax','set_names','section_name','material_name','coordinate_system','unit_assumption','extraction_method']; pen_h=['schema_version','model','part','element_label','element_type','node_order','node_label','local_x','local_y','local_z','coordinate_system','unit_assumption','extraction_method']
    ip_h=['schema_version','model','instance','part_name','node_label','global_x','global_y','global_z','assembly_set_names','coordinate_hash_key','coordinate_system','unit_assumption','extraction_method']; ie_h=['schema_version','model','instance','part_name','element_label','element_type','connectivity','node_labels','centroid_x','centroid_y','centroid_z','xmin','xmax','ymin','ymax','zmin','zmax','assembly_set_names','coordinate_system','unit_assumption','extraction_method']; ien_h=['schema_version','model','instance','part_name','element_label','element_type','node_order','node_label','global_x','global_y','global_z','coordinate_system','unit_assumption','extraction_method']; no_h=['schema_version','model','instance','part_name','element_label','element_type','centroid_x','centroid_y','centroid_z','normal_x','normal_y','normal_z','normal_dominant_axis','coordinate_system','unit_assumption','extraction_method']
    files=[csv_open(os.path.join(gdir,'part_nodes_local.csv.gz'),pn_h,True),csv_open(os.path.join(gdir,'part_elements_connectivity.csv.gz'),pe_h,True),csv_open(os.path.join(gdir,'part_element_node_coordinates.csv.gz'),pen_h,True),csv_open(os.path.join(gdir,'instance_nodes_global.csv.gz'),ip_h,True),csv_open(os.path.join(gdir,'instance_elements_connectivity.csv.gz'),ie_h,True),csv_open(os.path.join(gdir,'instance_element_node_coordinates.csv.gz'),ien_h,True),csv_open(os.path.join(gdir,'shell_element_normals.csv.gz'),no_h,True)]
    counts={'part_nodes':0,'part_elements':0,'part_element_nodes':0,'instance_nodes':0,'instance_elements':0,'instance_element_nodes':0,'shell_normals':0}; sm=sect_material(model)
    try:
        for part_name in sorted(keys(model.parts)):
            progress('  part mesh %s / %s'%(model_name,part_name)); part=model.parts[part_name]; lookup=node_lookup(part.nodes); nm,em=membership(part.sets); es=elem_section(part)
            for n in part.nodes:
                p=point_of(n); lab=ga(n,'label',None); r={'schema_version':SCHEMA_VERSION,'model':model_name,'part':part_name,'node_label':lab,'local_x':p[0] if p else None,'local_y':p[1] if p else None,'local_z':p[2] if p else None,'set_names':nm.get(('',lab),[]),'coordinate_hash_key':'%s|%s|%s'%(ff(p[0]),ff(p[1]),ff(p[2])) if p else None,'coordinate_system':'PART_LOCAL_XYZ','unit_assumption':'NO_UNIT_CONVERSION_APPLIED','extraction_method':'DIRECT_CAE_MESH_NODE'}; files[0][1].writerow([cv(r.get(h)) for h in pn_h]); counts['part_nodes']+=1
            for e in part.elements:
                ns,pts,c,b=elem_data(e,lookup); lab=ga(e,'label',None); et=s(ga(e,'type','UNKNOWN')); sec=es.get(lab); r={'schema_version':SCHEMA_VERSION,'model':model_name,'part':part_name,'element_label':lab,'element_type':et,'connectivity':list(ga(e,'connectivity',[])),'node_labels':[ga(n,'label',None) for n in ns],'centroid_x':c[0] if c else None,'centroid_y':c[1] if c else None,'centroid_z':c[2] if c else None,'xmin':b['xmin'] if b else None,'xmax':b['xmax'] if b else None,'ymin':b['ymin'] if b else None,'ymax':b['ymax'] if b else None,'zmin':b['zmin'] if b else None,'zmax':b['zmax'] if b else None,'set_names':em.get(('',lab),[]),'section_name':sec,'material_name':sm.get(sec),'coordinate_system':'PART_LOCAL_XYZ','unit_assumption':'NO_UNIT_CONVERSION_APPLIED','extraction_method':'DIRECT_CAE_MESH_ELEMENT'}; files[1][1].writerow([cv(r.get(h)) for h in pe_h]); counts['part_elements']+=1
                for i,n in enumerate(ns):
                    p=point_of(n); q={'schema_version':SCHEMA_VERSION,'model':model_name,'part':part_name,'element_label':lab,'element_type':et,'node_order':i+1,'node_label':ga(n,'label',None),'local_x':p[0] if p else None,'local_y':p[1] if p else None,'local_z':p[2] if p else None,'coordinate_system':'PART_LOCAL_XYZ','unit_assumption':'NO_UNIT_CONVERSION_APPLIED','extraction_method':'DIRECT_CAE_ELEMENT_NODE_COORDINATES'}; files[2][1].writerow([cv(q.get(h)) for h in pen_h]); counts['part_element_nodes']+=1
        anm,aem=membership(model.rootAssembly.sets)
        for name in sorted(keys(model.rootAssembly.instances)):
            progress('  instance mesh %s / %s'%(model_name,name)); o=model.rootAssembly.instances[name]; lookup=node_lookup(o.nodes); part_name=s(ga(o,'partName',None))
            for n in o.nodes:
                p=point_of(n); lab=ga(n,'label',None); q={'schema_version':SCHEMA_VERSION,'model':model_name,'instance':name,'part_name':part_name,'node_label':lab,'global_x':p[0] if p else None,'global_y':p[1] if p else None,'global_z':p[2] if p else None,'assembly_set_names':anm.get((name,lab),[]),'coordinate_hash_key':'%s|%s|%s'%(ff(p[0]),ff(p[1]),ff(p[2])) if p else None,'coordinate_system':'ASSEMBLY_GLOBAL_XYZ','unit_assumption':'NO_UNIT_CONVERSION_APPLIED','extraction_method':'DIRECT_CAE_INSTANCE_NODE'}; files[3][1].writerow([cv(q.get(h)) for h in ip_h]); counts['instance_nodes']+=1
            for e in o.elements:
                ns,pts,c,b=elem_data(e,lookup); lab=ga(e,'label',None); et=s(ga(e,'type','UNKNOWN')); q={'schema_version':SCHEMA_VERSION,'model':model_name,'instance':name,'part_name':part_name,'element_label':lab,'element_type':et,'connectivity':list(ga(e,'connectivity',[])),'node_labels':[ga(n,'label',None) for n in ns],'centroid_x':c[0] if c else None,'centroid_y':c[1] if c else None,'centroid_z':c[2] if c else None,'xmin':b['xmin'] if b else None,'xmax':b['xmax'] if b else None,'ymin':b['ymin'] if b else None,'ymax':b['ymax'] if b else None,'zmin':b['zmin'] if b else None,'zmax':b['zmax'] if b else None,'assembly_set_names':aem.get((name,lab),[]),'coordinate_system':'ASSEMBLY_GLOBAL_XYZ','unit_assumption':'NO_UNIT_CONVERSION_APPLIED','extraction_method':'DIRECT_CAE_INSTANCE_ELEMENT'}; files[4][1].writerow([cv(q.get(h)) for h in ie_h]); counts['instance_elements']+=1
                for i,n in enumerate(ns):
                    p=point_of(n); z={'schema_version':SCHEMA_VERSION,'model':model_name,'instance':name,'part_name':part_name,'element_label':lab,'element_type':et,'node_order':i+1,'node_label':ga(n,'label',None),'global_x':p[0] if p else None,'global_y':p[1] if p else None,'global_z':p[2] if p else None,'coordinate_system':'ASSEMBLY_GLOBAL_XYZ','unit_assumption':'NO_UNIT_CONVERSION_APPLIED','extraction_method':'DIRECT_CAE_ELEMENT_NODE_COORDINATES'}; files[5][1].writerow([cv(z.get(h)) for h in ien_h]); counts['instance_element_nodes']+=1
                if shell_type(et):
                    norm=elem_normal(e,lookup); axis=None
                    if norm: a=[abs(x) for x in norm]; axis=('X','Y','Z')[a.index(max(a))]
                    z={'schema_version':SCHEMA_VERSION,'model':model_name,'instance':name,'part_name':part_name,'element_label':lab,'element_type':et,'centroid_x':c[0] if c else None,'centroid_y':c[1] if c else None,'centroid_z':c[2] if c else None,'normal_x':norm[0] if norm else None,'normal_y':norm[1] if norm else None,'normal_z':norm[2] if norm else None,'normal_dominant_axis':axis,'coordinate_system':'ASSEMBLY_GLOBAL_XYZ','unit_assumption':'NO_UNIT_CONVERSION_APPLIED','extraction_method':'MESH_DERIVED_SHELL_NORMAL'}; files[6][1].writerow([cv(z.get(h)) for h in no_h]); counts['shell_normals']+=1
                if counts['instance_elements']%PROGRESS_EVERY==0: progress('  instance elements: %d'%counts['instance_elements'])
    finally:
        for f,w in files: f.close()
    return counts

def components(elements,lookup,scope,secmap=None,smat=None):
    secmap=secmap or {}; smat=smat or {}; by={}; enodes={}; n2e={}
    for idx,e in enumerate(elements):
        lab=ga(e,'label',idx); by[lab]=e; labs=[]
        for n in element_nodes(e,lookup):
            nl=ga(n,'label',None)
            if nl is None: continue
            labs.append(nl); n2e.setdefault(nl,[]).append(lab)
        enodes[lab]=labs
    visited=set(); out=[]; cid=0
    for start in by:
        if start in visited: continue
        cid+=1; q=deque([start]); visited.add(start); els=[]; nset=set()
        while q:
            cur=q.popleft(); els.append(cur)
            for nl in enodes.get(cur,[]):
                nset.add(nl)
                for nb in n2e.get(nl,[]):
                    if nb not in visited: visited.add(nb); q.append(nb)
        pts=[]; et={}; secs=set(); mats=set()
        for lab in els:
            e=by[lab]; typ=s(ga(e,'type','UNKNOWN')); et[typ]=et.get(typ,0)+1; sec=secmap.get(lab)
            if sec: secs.add(sec); mat=smat.get(sec); mats.add(mat) if mat else None
        for nl in nset:
            n=lookup.get(nl); p=point_of(n) if n else None
            if p: pts.append(p)
        b=bbox(pts); c=bc(b); out.append({'scope_name':scope,'component_id':cid,'node_count':len(nset),'element_count':len(els),'element_types':et,'section_names':sorted(secs),'material_names':sorted(mats),'xmin':b['xmin'] if b else None,'xmax':b['xmax'] if b else None,'ymin':b['ymin'] if b else None,'ymax':b['ymax'] if b else None,'zmin':b['zmin'] if b else None,'zmax':b['zmax'] if b else None,'centroid_x':c[0] if c else None,'centroid_y':c[1] if c else None,'centroid_z':c[2] if c else None,'element_labels':sorted(els),'node_labels':sorted(nset)})
    return out
def comp_identity(name):
    if has_token(name,['GS']): return 'GS_COMPONENT_CANDIDATE'
    if has_token(name,['KJ','JIAO','HINGE','KNIFE','DB-JIAO']): return 'KNIFE_HINGE_OR_END_DEVICE_CANDIDATE'
    if has_token(name,['PBL']): return 'PBL_CANDIDATE'
    if has_token(name,['PIN','PART-25','PART-27']): return 'PIN_OR_HOLE_COMPONENT_CANDIDATE'
    return 'UNRESOLVED'
def export_components(model_name,model,gdir):
    path=os.path.join(gdir,'connected_components.csv'); h=['schema_version','model','scope_type','scope_name','part_name','component_id','node_count','element_count','element_types','section_names','material_names','xmin','xmax','ymin','ymax','zmin','zmax','centroid_x','centroid_y','centroid_z','possible_physical_object','EVIDENCE_CLASS','CONFIDENCE','coordinate_system','unit_assumption','extraction_method']; f,w=csv_open(path,h); out=[]; sm=sect_material(model)
    try:
        for pn in sorted(keys(model.parts)):
            p=model.parts[pn]
            for r in components(p.elements,node_lookup(p.nodes),pn,elem_section(p),sm):
                r.update({'schema_version':SCHEMA_VERSION,'model':model_name,'scope_type':'PART','part_name':pn,'possible_physical_object':comp_identity(pn),'EVIDENCE_CLASS':'DIRECT_ELEMENT_CONNECTIVITY','CONFIDENCE':'MEDIUM','coordinate_system':'PART_LOCAL_XYZ','unit_assumption':'NO_UNIT_CONVERSION_APPLIED','extraction_method':'SHARED_NODE_CONNECTED_COMPONENT'}); w.writerow([cv(r.get(x)) for x in h]); out.append(r)
        for name in sorted(keys(model.rootAssembly.instances)):
            o=model.rootAssembly.instances[name]; pn=s(ga(o,'partName',None)); sec=elem_section(model.parts[pn]) if pn in keys(model.parts) else {}
            for r in components(o.elements,node_lookup(o.nodes),name,sec,sm):
                r.update({'schema_version':SCHEMA_VERSION,'model':model_name,'scope_type':'INSTANCE','part_name':pn,'possible_physical_object':comp_identity(name+' '+pn),'EVIDENCE_CLASS':'DIRECT_ELEMENT_CONNECTIVITY','CONFIDENCE':'MEDIUM','coordinate_system':'ASSEMBLY_GLOBAL_XYZ','unit_assumption':'NO_UNIT_CONVERSION_APPLIED','extraction_method':'SHARED_NODE_CONNECTED_COMPONENT'}); w.writerow([cv(r.get(x)) for x in h]); out.append(r)
    finally: f.close()
    return out

def infer_region(name):
    if has_token(name,['RP']): return ('REFERENCE_POINT_REGION_CANDIDATE','NAME_BASED','MEDIUM')
    if has_token(name,PBL_TOKENS): return ('PBL_PIN_HOLE_REGION_CANDIDATE','NAME_BASED','MEDIUM')
    if has_token(name,['GS']): return ('GS_REGION_CANDIDATE','NAME_BASED','MEDIUM')
    if has_token(name,['KJ','JIAO','HINGE','KNIFE','DB-JIAO']): return ('KNIFE_HINGE_REGION_CANDIDATE','NAME_BASED','MEDIUM')
    return ('UNRESOLVED','DIRECT_CAE_OBJECT','UNRESOLVED')
def export_regions(model_name,model,rdir):
    sh=['schema_version','model','region_scope','owner_name','region_kind','region_name','member_counts','instance_names','point_count','xmin','xmax','ymin','ymax','zmin','zmax','centroid_x','centroid_y','centroid_z','physical_identity_candidate','EVIDENCE_CLASS','CONFIDENCE','coordinate_system','unit_assumption','extraction_method','repr']; mh=['schema_version','model','region_scope','owner_name','region_kind','region_name','member_attribute','instance_name','member_label','x','y','z','coordinate_system','unit_assumption','extraction_method']; sf,sw=csv_open(os.path.join(rdir,'region_coordinate_summary.csv'),sh); mf,mw=csv_open(os.path.join(rdir,'region_membership.csv.gz'),mh,True)
    cats={}
    for fn in ['part_sets','part_surfaces','assembly_sets','assembly_surfaces']: cats[fn]=csv_open(os.path.join(rdir,fn+'.csv.gz'),sh,True)
    count=0; mcount=0; manifest=[]
    def emit(cat,scope,owner,kind,name,reg,cs):
        nonlocal_dummy = None
        q=region_summary(reg); ident,ev,conf=infer_region(name); r={'schema_version':SCHEMA_VERSION,'model':model_name,'region_scope':scope,'owner_name':owner,'region_kind':kind,'region_name':name,'member_counts':q['member_counts'],'instance_names':q['instance_names'],'point_count':q['point_count'],'xmin':q['xmin'],'xmax':q['xmax'],'ymin':q['ymin'],'ymax':q['ymax'],'zmin':q['zmin'],'zmax':q['zmax'],'centroid_x':q['centroid_x'],'centroid_y':q['centroid_y'],'centroid_z':q['centroid_z'],'physical_identity_candidate':ident,'EVIDENCE_CLASS':ev,'CONFIDENCE':conf,'coordinate_system':cs,'unit_assumption':'NO_UNIT_CONVERSION_APPLIED','extraction_method':'DIRECT_CAE_REGION_GEOMETRY','repr':q['repr']}
        sw.writerow([cv(r.get(x)) for x in sh]); cats[cat][1].writerow([cv(r.get(x)) for x in sh]); manifest.append(r)
        local=0
        for a,x in region_members(reg):
            pts=item_points(x) or [None]
            for p in pts:
                z={'schema_version':SCHEMA_VERSION,'model':model_name,'region_scope':scope,'owner_name':owner,'region_kind':kind,'region_name':name,'member_attribute':a,'instance_name':s(ga(x,'instanceName','')),'member_label':ga(x,'label',ga(x,'index',None)),'x':p[0] if p else None,'y':p[1] if p else None,'z':p[2] if p else None,'coordinate_system':cs,'unit_assumption':'NO_UNIT_CONVERSION_APPLIED','extraction_method':'DIRECT_CAE_REGION_MEMBERSHIP'}; mw.writerow([cv(z.get(h)) for h in mh]); local+=1
        return local
    try:
        for pn in sorted(keys(model.parts)):
            p=model.parts[pn]
            for name in sorted(keys(p.sets)): mcount+=emit('part_sets','PART',pn,'SET',name,p.sets[name],'PART_LOCAL_XYZ'); count+=1
            for name in sorted(keys(p.surfaces)): mcount+=emit('part_surfaces','PART',pn,'SURFACE',name,p.surfaces[name],'PART_LOCAL_XYZ'); count+=1
        a=model.rootAssembly
        for name in sorted(keys(a.sets)): mcount+=emit('assembly_sets','ASSEMBLY','ROOT_ASSEMBLY','SET',name,a.sets[name],'ASSEMBLY_GLOBAL_XYZ'); count+=1
        for name in sorted(keys(a.surfaces)): mcount+=emit('assembly_surfaces','ASSEMBLY','ROOT_ASSEMBLY','SURFACE',name,a.surfaces[name],'ASSEMBLY_GLOBAL_XYZ'); count+=1
    finally:
        sf.close(); mf.close()
        for f,w in cats.values(): f.close()
    return {'region_count':count,'membership_rows':mcount},manifest

def property_record(name,o):
    ch=OrderedDict()
    for cn in ['normalBehavior','tangentialBehavior','cohesiveBehavior','damage','thermalConductance','heatGeneration']:
        q=ga(o,cn,None)
        if q is not None: ch[cn]={'object_type':q.__class__.__name__,'attributes':attrs(q,['pressureOverclosure','allowSeparation','constraintEnforcementMethod','contactStiffness','stiffnessBehavior','formulation','directionality','table','fraction','maximumElasticSlip','elasticSlipStiffness','slipRateDependency','pressureDependency','temperatureDependency','dependencies']),'repr':s(q)}
    return {'name':name,'object_type':o.__class__.__name__,'children':ch,'repr':s(o)}
def step_record(name,o): return {'name':name,'object_type':o.__class__.__name__,'attributes':attrs(o,['procedureType','explicit','nlgeom','previous','description','timePeriod','maxNumInc','initialInc','minInc','maxInc','initialArcInc','minArcInc','maxArcInc','totalArcLength','maxLPF','nodeOn','region','dof','maximumDisplacement','matrixStorage','eigensolver','numEigen','vectors','maxIterations','improvedDtMethod']),'repr':s(o)}
def output_record(name,o): return {'name':name,'object_type':o.__class__.__name__,'attributes':attrs(o,['createStepName','variables','frequency','numIntervals','timeInterval','region','sectionPoints','position','rebar','exteriorOnly','directions','interactions']),'repr':s(o)}
def export_relations(model_name,model,rdir):
    cats=OrderedDict([('boundary_conditions',OrderedDict()),('loads',OrderedDict()),('constraints',OrderedDict()),('interactions',OrderedDict())])
    for cat,repo in [('boundary_conditions',model.boundaryConditions),('loads',model.loads),('constraints',model.constraints),('interactions',model.interactions)]:
        for name in sorted(keys(repo)): cats[cat][name]=relation_record(name,repo[name],model)
        write_json(os.path.join(rdir,cat+'.json'),cats[cat])
    props=OrderedDict((name,property_record(name,model.interactionProperties[name])) for name in sorted(keys(model.interactionProperties))); write_json(os.path.join(rdir,'interaction_properties.json'),props)
    amps=OrderedDict((name,{'name':name,'object_type':model.amplitudes[name].__class__.__name__,'attributes':attrs(model.amplitudes[name],['data','timeSpan','smooth','definition','fixedInterval','begin']),'repr':s(model.amplitudes[name])}) for name in sorted(keys(model.amplitudes))); write_json(os.path.join(rdir,'amplitudes.json'),amps)
    steps=OrderedDict((name,step_record(name,model.steps[name])) for name in sorted(keys(model.steps))); write_json(os.path.join(rdir,'steps.json'),steps)
    outputs={'field':OrderedDict((name,output_record(name,model.fieldOutputRequests[name])) for name in sorted(keys(model.fieldOutputRequests))),'history':OrderedDict((name,output_record(name,model.historyOutputRequests[name])) for name in sorted(keys(model.historyOutputRequests)))}; write_json(os.path.join(rdir,'output_requests.json'),outputs)
    mats=OrderedDict(); secs=OrderedDict(); assigns=OrderedDict()
    for name in sorted(keys(model.materials)):
        o=model.materials[name]; child={}
        for cn in ['density','elastic','plastic','concreteDamagedPlasticity','concreteCompressionHardening','concreteTensionStiffening','concreteCompressionDamage','concreteTensionDamage','expansion','damping']:
            q=ga(o,cn,None)
            if q is not None: child[cn]={'attributes':attrs(q,['table','type','temperatureDependency','dependencies','moduli','tensionRecovery','compressionRecovery']),'repr':s(q)}
        mats[name]={'name':name,'children':child,'repr':s(o)}
    for name in sorted(keys(model.sections)):
        o=model.sections[name]; secs[name]={'name':name,'object_type':o.__class__.__name__,'attributes':attrs(o,['material','thickness','integrationRule','numIntPts','idealization','poissonDefinition','temperature','useDensity']),'repr':s(o)}
    for pn in sorted(keys(model.parts)):
        arr=[]
        try:
            for a in model.parts[pn].sectionAssignments: arr.append({'section_name':s(ga(a,'sectionName',None)),'region':region_summary(ga(a,'region',None)),'repr':s(a)})
        except Exception as e: arr.append({'error':s(e)})
        assigns[pn]=arr
    write_json(os.path.join(rdir,'material_section_assignments.json'),{'materials':mats,'sections':secs,'assignments':assigns})
    h=['schema_version','model','category','object_name','object_type','region_attribute','member_counts','instance_names','point_count','xmin','xmax','ymin','ymax','zmin','zmax','centroid_x','centroid_y','centroid_z','coordinate_system','unit_assumption','extraction_method','EVIDENCE_CLASS','CONFIDENCE','repr']; rows=[]
    for cat,rec in cats.items():
        for name,r in rec.items():
            if not r['regions']: rows.append({'schema_version':SCHEMA_VERSION,'model':model_name,'category':cat,'object_name':name,'object_type':r['object_type'],'region_attribute':'NOT_PRESENT','coordinate_system':'ASSEMBLY_GLOBAL_XYZ','unit_assumption':'NO_UNIT_CONVERSION_APPLIED','extraction_method':'DIRECT_CAE_RELATION_OBJECT','EVIDENCE_CLASS':'DIRECT_CAE_OBJECT','CONFIDENCE':'UNRESOLVED','repr':r['repr']})
            for a,q in r['regions'].items(): rows.append({'schema_version':SCHEMA_VERSION,'model':model_name,'category':cat,'object_name':name,'object_type':r['object_type'],'region_attribute':a,'member_counts':q['member_counts'],'instance_names':q['instance_names'],'point_count':q['point_count'],'xmin':q['xmin'],'xmax':q['xmax'],'ymin':q['ymin'],'ymax':q['ymax'],'zmin':q['zmin'],'zmax':q['zmax'],'centroid_x':q['centroid_x'],'centroid_y':q['centroid_y'],'centroid_z':q['centroid_z'],'coordinate_system':'ASSEMBLY_GLOBAL_XYZ','unit_assumption':'NO_UNIT_CONVERSION_APPLIED','extraction_method':'DIRECT_CAE_RELATION_REGION_GEOMETRY','EVIDENCE_CLASS':'DIRECT_CAE_OBJECT','CONFIDENCE':'HIGH' if q['point_count'] else 'LOW','repr':q['repr']})
    csv_write(os.path.join(rdir,'relation_region_geometry.csv'),h,rows); return {'categories':cats,'interaction_properties':props,'amplitudes':amps,'steps':steps,'output_requests':outputs,'materials':mats,'sections':secs,'assignments':assigns,'relation_geometry_rows':len(rows)}

# -----------------------------------------------------------------------------
# Geometry inference: shell planes, stiffeners, PBL and end devices
# -----------------------------------------------------------------------------
def planar_groups(model_name,model):
    mb=model_bbox(model); dax,lens=dominant(mb); tol=max(1.0e-4,max(lens)*1.0e-7); groups={}
    for name in sorted(keys(model.rootAssembly.instances)):
        o=model.rootAssembly.instances[name]; lookup=node_lookup(o.nodes); pn=s(ga(o,'partName',None))
        for e in o.elements:
            et=s(ga(e,'type','UNKNOWN'))
            if not shell_type(et): continue
            ns,pts,c,b=elem_data(e,lookup); norm=elem_normal(e,lookup)
            if c is None or norm is None: continue
            av=[abs(x) for x in norm]; axis=('X','Y','Z')[av.index(max(av))]; ai={'X':0,'Y':1,'Z':2}[axis]; coord=c[ai]; key=(name,axis,int(round(coord/tol)))
            g=groups.setdefault(key,{'model':model_name,'instance':name,'part_name':pn,'normal_axis':axis,'coords':[],'element_labels':[],'node_labels':set(),'points':[],'normal_sum':[0.,0.,0.],'element_types':{}}); g['coords'].append(coord); g['element_labels'].append(ga(e,'label',None)); g['normal_sum'][0]+=norm[0]; g['normal_sum'][1]+=norm[1]; g['normal_sum'][2]+=norm[2]; g['element_types'][et]=g['element_types'].get(et,0)+1
            for n in ns:
                if ga(n,'label',None) is not None: g['node_labels'].add(ga(n,'label',None))
                p=point_of(n)
                if p: g['points'].append(p)
    out=[]; di={'X':0,'Y':1,'Z':2}[dax]; mmins=[mb['xmin'],mb['ymin'],mb['zmin']]; mmaxs=[mb['xmax'],mb['ymax'],mb['zmax']]
    for key in sorted(groups):
        g=groups[key]; b=bbox(g['points']); c=bc(b); coord=sum(g['coords'])/float(len(g['coords'])); ai={'X':0,'Y':1,'Z':2}[g['normal_axis']]; internal=coord>mmins[ai]+5*tol and coord<mmaxs[ai]-5*tol; near_end=(ai==di and (abs(coord-mmins[di])<=5*tol or abs(coord-mmaxs[di])<=5*tol)); span=bl(b)[di] if b else 0.; mspan=lens[di]
        if ai==di: ident='END_PLATE_OR_END_DEVICE_PLANE_CANDIDATE' if near_end else ('TRANSVERSE_INTERNAL_PLATE_OR_PBL_CANDIDATE' if internal else 'AXIAL_BOUNDARY_PLANE_CANDIDATE')
        else: ident='LONGITUDINAL_INTERNAL_STIFFENER_CANDIDATE' if internal and span>=0.2*mspan else ('OUTER_SHELL_PLATE_CANDIDATE' if not internal else 'INTERNAL_PLANE_CANDIDATE')
        norm=unit(tuple(g['normal_sum'])); out.append({'model':model_name,'instance':g['instance'],'part_name':g['part_name'],'normal_axis':g['normal_axis'],'plane_coordinate':coord,'normal_x':norm[0] if norm else None,'normal_y':norm[1] if norm else None,'normal_z':norm[2] if norm else None,'element_count':len(g['element_labels']),'node_count':len(g['node_labels']),'element_types':g['element_types'],'element_labels':sorted(g['element_labels']),'node_labels':sorted(g['node_labels']),'xmin':b['xmin'] if b else None,'xmax':b['xmax'] if b else None,'ymin':b['ymin'] if b else None,'ymax':b['ymax'] if b else None,'zmin':b['zmin'] if b else None,'zmax':b['zmax'] if b else None,'centroid_x':c[0] if c else None,'centroid_y':c[1] if c else None,'centroid_z':c[2] if c else None,'identity':ident,'internal_to_model_envelope':internal,'near_axial_end':near_end,'dominant_axis_candidate':dax,'coordinate_tolerance':tol,'EVIDENCE_CLASS':'GEOMETRY_INFERRED','CONFIDENCE':'MEDIUM'})
    return {'model_bbox':mb,'dominant_axis':dax,'model_lengths':lens,'tolerance':tol,'groups':out}
def spacing(vals):
    vals=sorted(set(vals)); ds=[vals[i]-vals[i-1] for i in range(1,len(vals))]
    if not ds: return {'station_count':len(vals),'stations':vals,'spacing_values':[],'spacing_average':None,'spacing_minimum':None,'spacing_maximum':None,'spacing_standard_deviation':None}
    av=sum(ds)/float(len(ds)); sd=math.sqrt(sum((x-av)*(x-av) for x in ds)/float(len(ds))); return {'station_count':len(vals),'stations':vals,'spacing_values':ds,'spacing_average':av,'spacing_minimum':min(ds),'spacing_maximum':max(ds),'spacing_standard_deviation':sd}
def export_candidates(model_name,model,gdir,radii):
    pd=planar_groups(model_name,model); groups=pd['groups']; ch=['schema_version','model','candidate_id','instance','part_name','normal_axis','plane_coordinate','normal_x','normal_y','normal_z','element_count','node_count','element_types','xmin','xmax','ymin','ymax','zmin','zmax','centroid_x','centroid_y','centroid_z','identity','internal_to_model_envelope','near_axial_end','dominant_axis_candidate','coordinate_tolerance','EVIDENCE_CLASS','CONFIDENCE','coordinate_system','unit_assumption','extraction_method']; nh=['schema_version','model','candidate_id','instance','part_name','node_label','global_x','global_y','global_z','coordinate_system','unit_assumption','extraction_method']; eh=['schema_version','model','candidate_id','instance','part_name','element_label','element_type','centroid_x','centroid_y','centroid_z','coordinate_system','unit_assumption','extraction_method']
    cf,cw=csv_open(os.path.join(gdir,'stiffener_candidates.csv'),ch); nf,nw=csv_open(os.path.join(gdir,'stiffener_candidate_nodes.csv.gz'),nh,True); ef,ew=csv_open(os.path.join(gdir,'stiffener_candidate_elements.csv.gz'),eh,True); pbl=[]
    try:
        for i,g in enumerate(groups):
            cid='PLANE_%05d'%(i+1); g.update({'schema_version':SCHEMA_VERSION,'candidate_id':cid,'coordinate_system':'ASSEMBLY_GLOBAL_XYZ','unit_assumption':'NO_UNIT_CONVERSION_APPLIED','extraction_method':'SHELL_NORMAL_AND_COORDINATE_STATION_CLUSTER'}); cw.writerow([cv(g.get(h)) for h in ch])
            if g['identity']=='TRANSVERSE_INTERNAL_PLATE_OR_PBL_CANDIDATE': pbl.append(g)
            o=model.rootAssembly.instances.get(g['instance']); lookup=node_lookup(o.nodes) if o else {}; emap=dict((ga(e,'label',None),e) for e in o.elements) if o else {}
            for lab in g['node_labels']:
                n=lookup.get(lab); p=point_of(n) if n else None; r={'schema_version':SCHEMA_VERSION,'model':model_name,'candidate_id':cid,'instance':g['instance'],'part_name':g['part_name'],'node_label':lab,'global_x':p[0] if p else None,'global_y':p[1] if p else None,'global_z':p[2] if p else None,'coordinate_system':'ASSEMBLY_GLOBAL_XYZ','unit_assumption':'NO_UNIT_CONVERSION_APPLIED','extraction_method':'DIRECT_CAE_INSTANCE_NODE'}; nw.writerow([cv(r.get(h)) for h in nh])
            for lab in g['element_labels']:
                e=emap.get(lab); c=elem_data(e,lookup)[2] if e else None; r={'schema_version':SCHEMA_VERSION,'model':model_name,'candidate_id':cid,'instance':g['instance'],'part_name':g['part_name'],'element_label':lab,'element_type':s(ga(e,'type',None)) if e else None,'centroid_x':c[0] if c else None,'centroid_y':c[1] if c else None,'centroid_z':c[2] if c else None,'coordinate_system':'ASSEMBLY_GLOBAL_XYZ','unit_assumption':'NO_UNIT_CONVERSION_APPLIED','extraction_method':'DIRECT_CAE_INSTANCE_ELEMENT'}; ew.writerow([cv(r.get(h)) for h in eh])
    finally: cf.close(); nf.close(); ef.close()
    csv_write(os.path.join(gdir,'pbl_candidates.csv'),ch,pbl)
    stations={}
    for axis in ['X','Y','Z']:
        st=spacing([g['plane_coordinate'] for g in groups if g['normal_axis']==axis]); stations[axis]=st; rows=[]
        for i,x in enumerate(st['stations']): rows.append({'schema_version':SCHEMA_VERSION,'model':model_name,'axis':axis,'station_index':i+1,'station_coordinate':x,'spacing_to_previous':st['spacing_values'][i-1] if i>0 else None,'station_count':st['station_count'],'spacing_average':st['spacing_average'],'spacing_minimum':st['spacing_minimum'],'spacing_maximum':st['spacing_maximum'],'spacing_standard_deviation':st['spacing_standard_deviation'],'coordinate_tolerance':pd['tolerance'],'coordinate_system':'ASSEMBLY_GLOBAL_XYZ','unit_assumption':'NO_UNIT_CONVERSION_APPLIED','extraction_method':'SHELL_PLANE_COORDINATE_CLUSTER'})
        csv_write(os.path.join(gdir,'coordinate_stations_%s.csv'%axis.lower()),['schema_version','model','axis','station_index','station_coordinate','spacing_to_previous','station_count','spacing_average','spacing_minimum','spacing_maximum','spacing_standard_deviation','coordinate_tolerance','coordinate_system','unit_assumption','extraction_method'],rows)
    mb=pd['model_bbox']; dax=pd['dominant_axis']; di={'X':0,'Y':1,'Z':2}[dax]; mins=[mb['xmin'],mb['ymin'],mb['zmin']]; maxs=[mb['xmax'],mb['ymax'],mb['zmax']]; length=max(bl(mb)); end=[]; knife=[]; gs=[]; holes=[]
    gh=['schema_version','model','instance','part_name','node_count','element_count','xmin','xmax','ymin','ymax','zmin','zmax','centroid_x','centroid_y','centroid_z','dominant_axis_candidate','near_model_end','identity','EVIDENCE_CLASS','CONFIDENCE','coordinate_system','unit_assumption','extraction_method','radius','entity_kind','entity_index']
    for name in sorted(keys(model.rootAssembly.instances)):
        o=model.rootAssembly.instances[name]; pn=s(ga(o,'partName',None)); b=obj_bbox(o); c=bc(b); near=bool(c and (abs(c[di]-mins[di])<=0.15*length or abs(c[di]-maxs[di])<=0.15*length)); base={'schema_version':SCHEMA_VERSION,'model':model_name,'instance':name,'part_name':pn,'node_count':nlen(o.nodes),'element_count':nlen(o.elements),'xmin':b['xmin'] if b else None,'xmax':b['xmax'] if b else None,'ymin':b['ymin'] if b else None,'ymax':b['ymax'] if b else None,'zmin':b['zmin'] if b else None,'zmax':b['zmax'] if b else None,'centroid_x':c[0] if c else None,'centroid_y':c[1] if c else None,'centroid_z':c[2] if c else None,'dominant_axis_candidate':dax,'near_model_end':near,'coordinate_system':'ASSEMBLY_GLOBAL_XYZ','unit_assumption':'NO_UNIT_CONVERSION_APPLIED','extraction_method':'INSTANCE_NAME_AND_GLOBAL_GEOMETRY_INFERENCE'}
        if near: r=dict(base); r.update({'identity':'END_DEVICE_CANDIDATE','EVIDENCE_CLASS':'GEOMETRY_INFERRED','CONFIDENCE':'LOW'}); end.append(r)
        if has_token(name+' '+pn,['GS']): r=dict(base); r.update({'identity':'GS_END_DEVICE_CANDIDATE','EVIDENCE_CLASS':'NAME_BASED','CONFIDENCE':'HIGH' if near else 'MEDIUM'}); gs.append(r)
        if has_token(name+' '+pn,['KJ','JIAO','DAOJIAO','HINGE','KNIFE','DB-JIAO']): r=dict(base); r.update({'identity':'NAME_BASED_KJ_OR_KNIFE_HINGE_CANDIDATE','EVIDENCE_CLASS':'NAME_BASED','CONFIDENCE':'HIGH' if near else 'MEDIUM'}); knife.append(r)
        elif near and has_token(name+' '+pn,['DB','END']): r=dict(base); r.update({'identity':'GEOMETRY_BASED_END_HINGE_CANDIDATE','EVIDENCE_CLASS':'GEOMETRY_INFERRED','CONFIDENCE':'LOW'}); knife.append(r)
        if has_token(name+' '+pn,PBL_TOKENS): r=dict(base); r.update({'identity':'PBL_PIN_HOLE_INSTANCE_CANDIDATE','EVIDENCE_CLASS':'NAME_BASED','CONFIDENCE':'MEDIUM'}); holes.append(r)
    for x in radii: holes.append({'schema_version':SCHEMA_VERSION,'model':model_name,'instance':'','part_name':x['part'],'centroid_x':x['center_x'],'centroid_y':x['center_y'],'centroid_z':x['center_z'],'dominant_axis_candidate':dax,'identity':'NATIVE_CIRCULAR_OR_CYLINDRICAL_ENTITY_CANDIDATE','EVIDENCE_CLASS':'DIRECT_CAE_OBJECT','CONFIDENCE':'HIGH','coordinate_system':'PART_LOCAL_XYZ','unit_assumption':'NO_UNIT_CONVERSION_APPLIED','extraction_method':'DIRECT_CAE_NATIVE_RADIUS','radius':x['radius'],'entity_kind':x['entity_kind'],'entity_index':x['entity_index']})
    csv_write(os.path.join(gdir,'end_device_candidates.csv'),gh,end); csv_write(os.path.join(gdir,'knife_hinge_candidates.csv'),gh,knife); csv_write(os.path.join(gdir,'gs_candidates.csv'),gh,gs); csv_write(os.path.join(gdir,'hole_and_pin_region_candidates.csv'),gh,holes)
    return {'model_bbox':mb,'dominant_axis_candidate':dax,'model_lengths':pd['model_lengths'],'coordinate_tolerance':pd['tolerance'],'plane_candidate_count':len(groups),'pbl_candidate_count':len(pbl),'knife_hinge_candidate_count':len(knife),'gs_candidate_count':len(gs),'end_device_candidate_count':len(end),'hole_pin_candidate_count':len(holes),'coordinate_station_summary':stations,'candidates':groups}

# -----------------------------------------------------------------------------
# Hashes and model manifest
# -----------------------------------------------------------------------------
def dh(h,v): h.update(u(v).encode('utf-8')); h.update(b'\n')
def coord_hash(nodes,tol):
    rows=[]
    for n in nodes:
        p=point_of(n)
        if p: rows.append((s(ga(n,'label',None)),p))
    rows.sort(); a=hashlib.sha256(); b=hashlib.sha256()
    for lab,p in rows:
        dh(a,'%s|%.17g|%.17g|%.17g'%(lab,p[0],p[1],p[2])); q=tuple(round(x/tol)*tol for x in p) if tol>0 else p; dh(b,'%s|%.17g|%.17g|%.17g'%(lab,q[0],q[1],q[2]))
    return {'raw_coordinate_sha256':a.hexdigest().upper(),'normalized_coordinate_sha256':b.hexdigest().upper(),'coordinate_tolerance':tol,'node_count_hashed':len(rows)}
def conn_hash(elements):
    rows=[]
    for e in elements: rows.append((s(ga(e,'label',None)),s(ga(e,'type','UNKNOWN')),list(ga(e,'connectivity',[]))))
    rows.sort(key=lambda x:x[0]); h=hashlib.sha256()
    for lab,t,c in rows: dh(h,'%s|%s|%s'%(lab,t,','.join(s(x) for x in c)))
    return {'mesh_connectivity_sha256':h.hexdigest().upper(),'element_count_hashed':len(rows)}
def repo_hash(repo):
    h=hashlib.sha256(); count=0; members=0
    for name in sorted(keys(repo)):
        vals=[]
        for a,x in region_members(repo[name]): vals.append((a,s(ga(x,'instanceName','')),s(ga(x,'label',ga(x,'index',None))),s(point_of(x))))
        vals.sort()
        for v in vals: dh(h,'%s|%s|%s|%s|%s'%(name,v[0],v[1],v[2],v[3])); members+=1
        count+=1
    return {'sha256':h.hexdigest().upper(),'object_count':count,'member_count':members}
def geometry_hashes(model_name,model,length):
    tol=max(1e-8,length*1e-9); parts=OrderedDict(); ins=OrderedDict()
    for pn in sorted(keys(model.parts)):
        p=model.parts[pn]; r={}; r.update(coord_hash(p.nodes,tol)); r.update(conn_hash(p.elements)); r['set_membership']=repo_hash(p.sets); r['surface_membership']=repo_hash(p.surfaces); parts[pn]=r
    for name in sorted(keys(model.rootAssembly.instances)):
        o=model.rootAssembly.instances[name]; r={}; r.update(coord_hash(o.nodes,tol)); r.update(conn_hash(o.elements)); r['part_name']=s(ga(o,'partName',None)); r['dependent']=s(ga(o,'dependent',None)); ins[name]=r
    return {'model':model_name,'coordinate_tolerance':tol,'parts':parts,'instances':ins,'assembly_sets':repo_hash(model.rootAssembly.sets),'assembly_surfaces':repo_hash(model.rootAssembly.surfaces)}
def classify_model(name,model,fs):
    st=' '.join([s(model.steps[x].__class__.__name__)+' '+s(ga(model.steps[x],'procedureType','')) for x in keys(model.steps)]).upper(); q=OrderedDict()
    for group,toks in [('T120_CANDIDATE',['T120']),('T360_CANDIDATE',['T360','360']),('GS_CANDIDATE',['GS']),('KJ_CANDIDATE',['KJ','JIAO','HINGE','KNIFE']),('BUCKLE_CANDIDATE',['BUCKLE']),('EXPLICIT_CANDIDATE',['EXPLICIT']),('RIKS_CANDIDATE',['RIKS']),('STATIC_GENERAL_CANDIDATE',['STATIC'])]:
        ne=has_token(name,toks); se=has_token(st,toks); q[group]={'NAME_EVIDENCE':ne,'STEP_EVIDENCE':se,'GEOMETRY_EVIDENCE':fs.get('coordinate_station_summary'),'CONTACT_EVIDENCE':'UNRESOLVED','JOB_EVIDENCE':'UNRESOLVED','EVIDENCE_CLASS':'DIRECT_CAE_OBJECT' if se else ('NAME_BASED' if ne else 'UNRESOLVED'),'CONFIDENCE':'HIGH' if se else ('MEDIUM' if ne else 'UNRESOLVED')}
    return q
def model_manifest(name,model,parts,ins,native,mesh,comps,regions,rels,fs,gh):
    return OrderedDict([('schema_version',SCHEMA_VERSION),('model_name',name),('model_object_type',model.__class__.__name__),('description',s(ga(model,'description',None))),('global_bbox',fs['model_bbox']),('dominant_axis_candidate',fs['dominant_axis_candidate']),('model_lengths',fs['model_lengths']),('parts',parts),('instances',ins),('materials',sorted(keys(model.materials))),('sections',sorted(keys(model.sections))),('assembly_sets',sorted(keys(model.rootAssembly.sets))),('assembly_surfaces',sorted(keys(model.rootAssembly.surfaces))),('steps',rels['steps']),('interaction_properties',rels['interaction_properties']),('interactions',rels['categories']['interactions']),('constraints',rels['categories']['constraints']),('boundary_conditions',rels['categories']['boundary_conditions']),('loads',rels['categories']['loads']),('amplitudes',rels['amplitudes']),('output_requests',rels['output_requests']),('native_geometry_summary',native),('mesh_export_counts',mesh),('connected_component_count',len(comps)),('region_export_counts',regions),('forensic_geometry_summary',fs),('geometry_hashes',gh),('classification',classify_model(name,model,fs))])
def manifest_text(m):
    lines=['='*110,'MODEL FORENSIC MANIFEST: '+m['model_name'],'='*110]
    for k in ['global_bbox','dominant_axis_candidate','model_lengths','parts','instances','materials','sections','assembly_sets','assembly_surfaces','steps','interaction_properties','interactions','constraints','boundary_conditions','loads','output_requests','native_geometry_summary','mesh_export_counts','connected_component_count','region_export_counts','forensic_geometry_summary','classification']:
        lines.extend(['',k.upper(),'-'*110,s(m.get(k))])
    return '\n'.join(lines)+'\n'

# -----------------------------------------------------------------------------
# Export every current model to INP and parse it
# -----------------------------------------------------------------------------
def kwline(line):
    q=line.lstrip(); return q.startswith('*') and not q.startswith('**')
def kwhead(line): return line.strip().split(',',1)[0].strip().upper() if kwline(line) else ''
def kwparse(line):
    p=line.strip().split(','); d=OrderedDict(); fl=[]
    for x in p[1:]:
        x=x.strip()
        if not x: continue
        if '=' in x:
            a,b=x.split('=',1); d[a.strip().upper()]=b.strip().strip('\'"')
        else: fl.append(x.upper())
    return p[0].strip().upper(),d,fl
def inp_blocks(lines):
    out=[]; cur=None
    for no,line in enumerate(lines,1):
        if kwline(line):
            if cur: out.append(cur)
            h,p,f=kwparse(line); cur={'head':h,'params':p,'flags':f,'header':line.strip(),'line':no,'data':[]}
        elif cur: cur['data'].append({'line':no,'text':line.rstrip('\r\n')})
    if cur: out.append(cur)
    return out
def active_data(b): return [x['text'].strip() for x in b['data'] if x['text'].strip() and not x['text'].strip().startswith('**')]
def numeric_count(b):
    n=0
    for x in active_data(b):
        try: int(float(x.split(',',1)[0].strip())); n+=1
        except Exception: pass
    return n
def parse_inp(path):
    data=open(path,'rb').read(); text=data.decode('latin-1','ignore'); blocks=inp_blocks(text.splitlines(True)); kc=OrderedDict(); parts=OrderedDict(); inst=OrderedDict(); mats=[]; secs=[]; sets=[]; surfs=[]; procs=[]; cps=[]; ties=[]; emb=[]; coups=[]; bcs=[]; loads=[]; outputs=[]; imps=[]; conflicts=[]; cp=None; step=None
    for b in blocks:
        h=b['head']; kc[h]=kc.get(h,0)+1
        if h=='*PART': cp=b['params'].get('NAME'); parts[cp]={'node_records':0,'element_records':0,'element_types':OrderedDict(),'line':b['line']}
        elif h=='*END PART': cp=None
        elif h=='*INSTANCE': inst[b['params'].get('NAME')]={'part':b['params'].get('PART'),'line':b['line']}
        elif h=='*STEP': step=b['params'].get('NAME') or 'UNNAMED_STEP'
        elif h=='*END STEP': step=None
        elif h=='*NODE' and cp in parts: parts[cp]['node_records']+=numeric_count(b)
        elif h=='*ELEMENT' and cp in parts:
            n=numeric_count(b); t=b['params'].get('TYPE','UNKNOWN'); parts[cp]['element_records']+=n; parts[cp]['element_types'][t]=parts[cp]['element_types'].get(t,0)+n
        elif h=='*MATERIAL': mats.append({'name':b['params'].get('NAME'),'line':b['line']})
        elif h.endswith('SECTION'): secs.append({'keyword':h,'params':b['params'],'line':b['line']})
        elif h in ['*NSET','*ELSET']: sets.append({'keyword':h,'params':b['params'],'line':b['line']})
        elif h=='*SURFACE': surfs.append({'params':b['params'],'data':active_data(b),'line':b['line']})
        elif h in ['*BUCKLE','*DYNAMIC','*STATIC','*FREQUENCY','*HEAT TRANSFER']: procs.append({'keyword':h,'header':b['header'],'step':step,'data':active_data(b),'line':b['line']})
        elif h=='*CONTACT PAIR':
            txt=b['header']+'\n'+'\n'.join(active_data(b)); ids=sorted(set(int(x) for x in re.findall(r'\bCP-(\d+)-',txt,re.I))); cps.append({'header':b['header'],'interaction':b['params'].get('INTERACTION'),'data':active_data(b),'cp_ids':ids,'step':step,'line':b['line']})
        elif h=='*TIE': ties.append({'header':b['header'],'params':b['params'],'data':active_data(b),'line':b['line']})
        elif h=='*EMBEDDED ELEMENT': emb.append({'header':b['header'],'params':b['params'],'data':active_data(b),'line':b['line']})
        elif h=='*COUPLING': coups.append({'header':b['header'],'params':b['params'],'data':active_data(b),'line':b['line']})
        elif h=='*BOUNDARY': bcs.append({'header':b['header'],'step':step,'data':active_data(b),'line':b['line']})
        elif h in ['*CLOAD','*DLOAD','*DSLOAD','*GRAVITY','*TEMPERATURE','*PRESSURE PENETRATION']: loads.append({'keyword':h,'header':b['header'],'step':step,'data':active_data(b),'line':b['line']})
        elif 'OUTPUT' in h or h in ['*NODE FILE','*EL FILE','*NODE PRINT','*EL PRINT']: outputs.append({'keyword':h,'header':b['header'],'step':step,'data':active_data(b),'line':b['line']})
        elif h=='*IMPERFECTION': imps.append({'header':b['header'],'params':b['params'],'data':active_data(b),'line':b['line']})
        elif h=='*CONFLICTS': conflicts.append({'header':b['header'],'data':active_data(b),'line':b['line']})
    ids=sorted(set(x for r in cps for x in r['cp_ids']))
    return OrderedDict([('schema_version',SCHEMA_VERSION),('path',path),('size_bytes',len(data)),('sha256',sha_file(path)),('keyword_counts',kc),('parts',parts),('instances',inst),('materials',mats),('sections',secs),('sets',sets),('surfaces',surfs),('procedures',procs),('contact_pairs',cps),('contact_pair_count',len(cps)),('contact_pair_ids',ids),('ties',ties),('embedded_elements',emb),('couplings',coups),('boundaries',bcs),('loads',loads),('outputs',outputs),('imperfections',imps),('conflicts',conflicts),('explicit_only_keyword_present','*DYNAMIC' in kc and 'EXPLICIT' in text.upper()),('standard_procedure_present',any(x['keyword'] in ['*BUCKLE','*STATIC'] for x in procs))])
def inp_text(m):
    lines=['='*110,'EXPORTED INPUT MANIFEST: '+m['path'],'='*110]
    for k in ['size_bytes','sha256','keyword_counts','parts','instances','materials','sections','procedures','contact_pair_count','contact_pair_ids','ties','embedded_elements','couplings','boundaries','loads','outputs','imperfections','conflicts','explicit_only_keyword_present','standard_procedure_present']: lines.extend(['',k.upper(),'-'*110,s(m.get(k))])
    return '\n'.join(lines)+'\n'
def export_inp(model_name,p,stamp,tempjobs):
    sm=safe_name(model_name); base='__FORENSIC_EXPORT__%s__%s'%(sm[:80],stamp); job=base; i=2
    while job in keys(mdb.jobs): job=base+'_v%d'%i; i+=1
    old=os.getcwd(); r=OrderedDict([('model_name',model_name),('temporary_job_name',job),('attempted',True),('success',False),('inp_path',None),('sha256',None),('manifest_json',None),('manifest_txt',None),('error',None),('temporary_job_deleted',False)])
    try:
        os.chdir(p['inp']); mdb.Job(name=job,model=model_name,description='Temporary forensic writeInput Job. Never submitted.',type=ANALYSIS,memory=90,memoryUnits=PERCENTAGE,getMemoryFromAnalysis=True,numCpus=1,numDomains=1,multiprocessingMode=DEFAULT,resultsFormat=ODB,echoPrint=OFF,modelPrint=OFF,contactPrint=OFF,historyPrint=OFF); tempjobs.add(job); mdb.jobs[job].writeInput(consistencyChecking=OFF)
        src=os.path.join(p['inp'],job+'.inp'); dst=os.path.join(p['inp'],sm+'.inp')
        if not os.path.isfile(src): raise RuntimeError('writeInput returned but file missing: '+src)
        if os.path.exists(dst): raise RuntimeError('refusing to overwrite: '+dst)
        os.rename(src,dst); man=parse_inp(dst); jp=os.path.join(p['inp'],sm+'_inp_manifest.json'); tp=os.path.join(p['inp'],sm+'_inp_manifest.txt'); write_json(jp,man); write_text(tp,inp_text(man)); r.update({'success':True,'inp_path':dst,'sha256':man['sha256'],'manifest_json':jp,'manifest_txt':tp})
    except Exception as e: r['error']=s(e)
    finally:
        if job in keys(mdb.jobs):
            try: del mdb.jobs[job]; r['temporary_job_deleted']=True; tempjobs.discard(job)
            except Exception as e: r['cleanup_error']=s(e)
        os.chdir(old)
    return r

# -----------------------------------------------------------------------------
# Current CAE summary and model comparisons
# -----------------------------------------------------------------------------
def job_record(name,o): return OrderedDict([('name',name),('object_type',o.__class__.__name__),('attributes',attrs(o,['model','analysis','type','status','description','memory','memoryUnits','getMemoryFromAnalysis','scratch','numCpus','numDomains','numGPUs','multiprocessingMode','parallelizationMethodExplicit','parallelizationMethodStandard','explicitPrecision','nodalOutputPrecision','resultsFormat'])),('repr',s(o))])
def cae_summary(st):
    models=OrderedDict()
    for name in st['model_keys']:
        m=mdb.models[name]; b=model_bbox(m); ax,lens=dominant(b); models[name]=OrderedDict([('repository_counts',model_counts(m)),('part_names',sorted(keys(m.parts))),('instance_names',sorted(keys(m.rootAssembly.instances))),('material_names',sorted(keys(m.materials))),('section_names',sorted(keys(m.sections))),('step_names',sorted(keys(m.steps))),('interaction_property_names',sorted(keys(m.interactionProperties))),('interaction_names',sorted(keys(m.interactions))),('constraint_names',sorted(keys(m.constraints))),('bc_names',sorted(keys(m.boundaryConditions))),('load_names',sorted(keys(m.loads))),('global_bbox',b),('dominant_axis_candidate',ax),('model_lengths',lens)])
    jobs=OrderedDict((name,job_record(name,mdb.jobs[name])) for name in st['job_keys']); return OrderedDict([('schema_version',SCHEMA_VERSION),('cae_path',st['cae_path']),('cae_path_matches_expected',same(st['cae_path'],EXPECTED_CAE_PATH)),('model_names',st['model_keys']),('job_names',st['job_keys']),('models',models),('jobs',jobs)])
def cae_text(q):
    lines=['='*110,'CURRENT OPEN CAE SUMMARY','='*110,'CAE path: '+q['cae_path'],'Path matches expected: '+s(q['cae_path_matches_expected']),'Models: '+s(q['model_names']),'Jobs: '+s(q['job_names'])]
    for n,r in q['models'].items(): lines.extend(['','MODEL: '+n,'-'*110,s(r)])
    for n,r in q['jobs'].items(): lines.extend(['','JOB: '+n,'-'*110,s(r)])
    return '\n'.join(lines)+'\n'
def pair_record(a,ma,b,mb):
    ah=ma['geometry_hashes']; bh=mb['geometry_hashes']; cp=sorted(set(ah['parts'])&set(bh['parts'])); ci=sorted(set(ah['instances'])&set(bh['instances'])); ep=[x for x in cp if ah['parts'][x]['normalized_coordinate_sha256']==bh['parts'][x]['normalized_coordinate_sha256']]; ec=[x for x in cp if ah['parts'][x]['mesh_connectivity_sha256']==bh['parts'][x]['mesh_connectivity_sha256']]; ei=[x for x in ci if ah['instances'][x]['normalized_coordinate_sha256']==bh['instances'][x]['normalized_coordinate_sha256']]
    return OrderedDict([('left_model',a),('right_model',b),('left_classification',ma['classification']),('right_classification',mb['classification']),('common_parts',cp),('left_only_parts',sorted(set(ah['parts'])-set(bh['parts']))),('right_only_parts',sorted(set(bh['parts'])-set(ah['parts']))),('equal_part_coordinate_hashes',ep),('equal_part_connectivity_hashes',ec),('common_instances',ci),('equal_instance_coordinate_hashes',ei),('assembly_set_hash_equal',ah['assembly_sets']['sha256']==bh['assembly_sets']['sha256']),('assembly_surface_hash_equal',ah['assembly_surfaces']['sha256']==bh['assembly_surfaces']['sha256']),('EVIDENCE_CLASS','DIRECT_CAE_OBJECT_AND_GEOMETRY_HASH'),('CONFIDENCE','HIGH')])
def comparisons(p,man):
    progress('Building model comparisons...'); names=sorted(man); pairs=[]
    for i in range(len(names)):
        for k in range(i+1,len(names)): pairs.append(pair_record(names[i],man[names[i]],names[k],man[names[k]]))
    csv_write(os.path.join(p['compare'],'model_pair_inventory.csv'),['left_model','right_model','common_parts','left_only_parts','right_only_parts','equal_part_coordinate_hashes','equal_part_connectivity_hashes','common_instances','equal_instance_coordinate_hashes','assembly_set_hash_equal','assembly_surface_hash_equal','EVIDENCE_CLASS','CONFIDENCE'],pairs)
    prows=[]; irows=[]; srows=[]; surows=[]; mrows=[]
    for mn,m in man.items():
        h=m['geometry_hashes']
        srows.append({'model':mn,'scope':'ASSEMBLY','name':'ALL_ASSEMBLY_SETS','sha256':h['assembly_sets']['sha256'],'object_count':h['assembly_sets']['object_count'],'member_count':h['assembly_sets']['member_count']}); surows.append({'model':mn,'scope':'ASSEMBLY','name':'ALL_ASSEMBLY_SURFACES','sha256':h['assembly_surfaces']['sha256'],'object_count':h['assembly_surfaces']['object_count'],'member_count':h['assembly_surfaces']['member_count']})
        for pn,r in h['parts'].items(): z={'model':mn,'part':pn}; z.update(r); prows.append(z); srows.append({'model':mn,'scope':'PART','name':pn,'sha256':r['set_membership']['sha256'],'object_count':r['set_membership']['object_count'],'member_count':r['set_membership']['member_count']}); surows.append({'model':mn,'scope':'PART','name':pn,'sha256':r['surface_membership']['sha256'],'object_count':r['surface_membership']['object_count'],'member_count':r['surface_membership']['member_count']}); mrows.append({'model':mn,'scope':'PART','name':pn,'mesh_connectivity_sha256':r['mesh_connectivity_sha256'],'element_count_hashed':r['element_count_hashed']})
        for name,r in h['instances'].items(): z={'model':mn,'instance':name}; z.update(r); irows.append(z); mrows.append({'model':mn,'scope':'INSTANCE','name':name,'mesh_connectivity_sha256':r['mesh_connectivity_sha256'],'element_count_hashed':r['element_count_hashed']})
    csv_write(os.path.join(p['compare'],'part_coordinate_hash_comparison.csv'),['model','part','raw_coordinate_sha256','normalized_coordinate_sha256','coordinate_tolerance','node_count_hashed','mesh_connectivity_sha256','element_count_hashed','set_membership','surface_membership'],prows); csv_write(os.path.join(p['compare'],'instance_coordinate_hash_comparison.csv'),['model','instance','part_name','dependent','raw_coordinate_sha256','normalized_coordinate_sha256','coordinate_tolerance','node_count_hashed','mesh_connectivity_sha256','element_count_hashed'],irows); csv_write(os.path.join(p['compare'],'set_membership_hash_comparison.csv'),['model','scope','name','sha256','object_count','member_count'],srows); csv_write(os.path.join(p['compare'],'surface_membership_hash_comparison.csv'),['model','scope','name','sha256','object_count','member_count'],surows); csv_write(os.path.join(p['compare'],'mesh_connectivity_hash_comparison.csv'),['model','scope','name','mesh_connectivity_sha256','element_count_hashed'],mrows)
    t120=[x for x in names if 'T120' in x.upper()]; t360=[x for x in names if 'T360' in x.upper() or re.search(r'(^|[^0-9])360([^0-9]|$)',x)]; gs=[x for x in names if 'GS' in x.upper()]; kj=[x for x in names if has_token(x,['KJ','JIAO','HINGE','KNIFE'])]
    def sel(a,b): return [r for r in pairs if (r['left_model'] in a and r['right_model'] in b) or (r['right_model'] in a and r['left_model'] in b)]
    buck=[x for x in names if man[x]['classification']['BUCKLE_CANDIDATE']['NAME_EVIDENCE'] or man[x]['classification']['BUCKLE_CANDIDATE']['STEP_EVIDENCE']]; exp=[x for x in names if man[x]['classification']['EXPLICIT_CANDIDATE']['NAME_EVIDENCE'] or man[x]['classification']['EXPLICIT_CANDIDATE']['STEP_EVIDENCE']]; riks=[x for x in names if man[x]['classification']['RIKS_CANDIDATE']['NAME_EVIDENCE'] or man[x]['classification']['RIKS_CANDIDATE']['STEP_EVIDENCE']]
    write_json(os.path.join(p['compare'],'T120_vs_T360_geometry_comparison.json'),{'T120_candidates':t120,'T360_candidates':t360,'pairs':sel(t120,t360),'classification_boundary':'Names create candidate groups; geometry hashes are direct evidence.'}); write_json(os.path.join(p['compare'],'GS_vs_KJ_end_device_comparison.json'),{'GS_candidates':gs,'KJ_candidates':kj,'pairs':sel(gs,kj),'classification_boundary':'Names create candidate groups only.'}); write_json(os.path.join(p['compare'],'Buckle_vs_Explicit_vs_Riks_comparison.json'),{'Buckle_candidates':buck,'Explicit_candidates':exp,'Riks_candidates':riks,'all_pair_records':pairs,'classification_boundary':'Step and name evidence are separate; no model is declared correct.'})
    return {'pair_count':len(pairs),'T120_candidates':t120,'T360_candidates':t360,'GS_candidates':gs,'KJ_candidates':kj,'Buckle_candidates':buck,'Explicit_candidates':exp,'Riks_candidates':riks}

# -----------------------------------------------------------------------------
# Per-model scan and final reports
# -----------------------------------------------------------------------------
def scan_model(name,model,p,errors):
    progress('Deep scan model: '+name); sm=safe_name(name); gd=os.path.join(p['geometry'],sm); rd=os.path.join(p['regions'],sm); ld=os.path.join(p['relations'],sm); mkdir(gd); mkdir(rd); mkdir(ld)
    parts,ins=export_basic_tables(name,model,gd); native,radii=export_native(name,model,gd); mesh=export_mesh(name,model,gd); comps=export_components(name,model,gd); regcounts,regman=export_regions(name,model,rd); rel=export_relations(name,model,ld); fs=export_candidates(name,model,gd,radii); length=max(fs['model_lengths']); gh=geometry_hashes(name,model,length); man=model_manifest(name,model,parts,ins,native,mesh,comps,regcounts,rel,fs,gh)
    write_json(os.path.join(p['manifest'],sm+'_model_manifest.json'),man); write_text(os.path.join(p['manifest'],sm+'_model_manifest.txt'),manifest_text(man)); progress('Completed model: '+name); return man
def provenance_text(records):
    lines=['='*110,'PYTHON SCRIPT PROVENANCE','='*110]
    for r in records: lines.extend(['','SCRIPT: '+r['path'],'-'*110,'SHA-256: '+s(r['sha256']),'Normalized SHA-256: '+s(r['normalized_sha256']),'Role: '+s(r['SCRIPT_ROLE']),'Confidence: '+s(r['PROVENANCE_CONFIDENCE']),'Functions: '+s(r['function_names']),'Constants: '+s(r['uppercase_constants']),'API flags: '+s(r['api_flags']),'Referenced models: '+s(r['model_references']),'Referenced INP: '+s(r['inp_references']),'Equivalent group: '+s(r['normalized_equivalent_group']),'Read error: '+s(r['read_error'])])
    return '\n'.join(lines)+'\n'
def run_summary_text(q):
    lines=['='*110,'UCFT ABAQUS CURRENT STATE FORENSIC SCAN','='*110]
    for k,v in q.items(): lines.extend(['',k.upper(),'-'*110,s(v)])
    return '\n'.join(lines)+'\n'
def gate_text(q):
    lines=['='*110,'FORENSIC SCAN REVIEW GATE','='*110]
    for k,v in q.items(): lines.append('%-52s = %s'%(k,s(v)))
    lines.append('='*110); return '\n'.join(lines)+'\n'
def generated_hashes(scan):
    out=[]
    for root,dirs,files in os.walk(scan):
        for fn in files:
            if fn=='generated_files_sha256.csv': continue
            path=os.path.join(root,fn); out.append({'relative_path':os.path.relpath(path,scan),'absolute_path':path,'size_bytes':os.path.getsize(path),'sha256':sha_file(path)})
    out.sort(key=lambda x:x['relative_path']); return out
def make_zip(scan,zpath):
    progress('Creating ZIP package...'); z=zipfile.ZipFile(zpath,'w',zipfile.ZIP_DEFLATED,allowZip64=True); c=0
    try:
        for root,dirs,files in os.walk(scan):
            for fn in files:
                path=os.path.join(root,fn); z.write(path,os.path.relpath(path,os.path.dirname(scan))); c+=1
                if c%100==0: progress('  ZIP files: %d'%c)
    finally: z.close()
    return {'path':zpath,'size_bytes':os.path.getsize(zpath),'sha256':sha_file(zpath)}

def main():
    start=time.time(); scan_name=None; scan=None; zpath=None; p=None; tempjobs=set(); errors=[]; warnings=[]; before=state(); after=None; safety=None; files=[]; scripts=[]; cs=None; mans=OrderedDict(); exports=OrderedDict(); comp={}; ziprec=None; cwd=os.getcwd()
    try:
        if not os.path.isdir(ROOT_DIR): raise RuntimeError('ROOT_DIR does not exist: '+ROOT_DIR)
        if not os.path.isdir(OUTPUT_ROOT): raise RuntimeError('OUTPUT_ROOT does not exist; parent will not be created: '+OUTPUT_ROOT)
        scan_name,scan,zpath=unique_paths(); p=make_dirs(scan); progress('Output directory: '+scan)
        files=scan_files(scan); write_json(os.path.join(scan,'01_FILE_INVENTORY.json'),files); csv_write(os.path.join(scan,'01_FILE_INVENTORY.csv'),['absolute_path','relative_path','filename','extension','size_bytes','created_time','modified_time','sha256','inside_new_temp','inside_temp','empty_file','readable','file_class','tracked_extension','same_basename_count','same_basename_hashes_identical','result_family_extensions','orphan_result_file','orphan_script','error'],files)
        csv_write(os.path.join(p['hash'],'source_files_sha256.csv'),['relative_path','absolute_path','size_bytes','sha256'],[{'relative_path':x['relative_path'],'absolute_path':x['absolute_path'],'size_bytes':x['size_bytes'],'sha256':x['sha256']} for x in files])
        scripts=scan_scripts(files); write_json(os.path.join(scan,'01_SCRIPT_PROVENANCE.json'),scripts); write_text(os.path.join(scan,'01_SCRIPT_PROVENANCE.txt'),provenance_text(scripts))
        cs=cae_summary(before); write_json(os.path.join(scan,'02_CURRENT_CAE_SUMMARY.json'),cs); write_text(os.path.join(scan,'02_CURRENT_CAE_SUMMARY.txt'),cae_text(cs)); csv_write(os.path.join(scan,'02_CURRENT_CAE_MODELS.csv'),['model_name','repository_counts','part_names','instance_names','step_names','global_bbox','dominant_axis_candidate','model_lengths'],[{'model_name':n,'repository_counts':r['repository_counts'],'part_names':r['part_names'],'instance_names':r['instance_names'],'step_names':r['step_names'],'global_bbox':r['global_bbox'],'dominant_axis_candidate':r['dominant_axis_candidate'],'model_lengths':r['model_lengths']} for n,r in cs['models'].items()]); csv_write(os.path.join(scan,'02_CURRENT_CAE_JOBS.csv'),['job_name','object_type','attributes','repr'],[{'job_name':n,'object_type':r['object_type'],'attributes':r['attributes'],'repr':r['repr']} for n,r in cs['jobs'].items()])
        if not same(before['cae_path'],EXPECTED_CAE_PATH): raise RuntimeError('Current CAE mismatch. Disk inventory completed. Expected %s, actual %s'%(EXPECTED_CAE_PATH,before['cae_path']))
        for name in before['model_keys']:
            try: mans[name]=scan_model(name,mdb.models[name],p,errors)
            except Exception as e: errlog(errors,'model_scan:'+name,e); warnings.append('Model scan failed but others continued: '+name)
        progress('Exporting INP for every current Model...')
        stamp=scan_name.replace('UCFT_FORENSIC_SCAN_','')
        for name in before['model_keys']:
            progress('  writeInput: '+name); exports[name]=export_inp(name,p,stamp,tempjobs)
            if not exports[name]['success']: warnings.append('writeInput failed for %s: %s'%(name,exports[name]['error']))
        comp=comparisons(p,mans)
    except Exception as e: errlog(errors,'TOP_LEVEL',e)
    finally:
        progress('Cleaning temporary Jobs...')
        for name in list(tempjobs):
            if name in keys(mdb.jobs):
                try: del mdb.jobs[name]; tempjobs.discard(name)
                except Exception as e: errlog(errors,'temporary_job_cleanup:'+name,e)
        try: os.chdir(cwd)
        except Exception as e: errlog(errors,'restore_working_directory',e)
        after=state(); safety=state_compare(before,after)
        if scan and p:
            all_models=(cs is not None and set(cs['model_names'])==set(before['model_keys'])); all_jobs=(cs is not None and set(cs['job_names'])==set(before['job_keys'])); all_exports=set(exports)==set(before['model_keys']); successful=[x for x in exports.values() if x.get('success')]; all_hash=(len(successful)==len(before['model_keys']) and all(bool(x.get('sha256')) for x in successful)); all_scanned=set(mans)==set(before['model_keys'])
            gate=OrderedDict([('CURRENT_CAE_PATH_MATCH',same(before['cae_path'],EXPECTED_CAE_PATH)),('FILE_INVENTORY_COMPLETE',bool(files)),('SCRIPT_PROVENANCE_COMPLETE',len(scripts)==len([x for x in files if x['extension']=='.py'])),('ALL_CURRENT_MODELS_ENUMERATED',all_models),('ALL_CURRENT_JOBS_ENUMERATED',all_jobs),('ALL_MODEL_INP_EXPORTS_ATTEMPTED',all_exports),('ALL_SUCCESSFUL_INP_EXPORTS_HASHED',all_hash),('PART_NODE_EXPORT_COMPLETE',all_scanned),('PART_ELEMENT_EXPORT_COMPLETE',all_scanned),('INSTANCE_GLOBAL_NODE_EXPORT_COMPLETE',all_scanned),('INSTANCE_ELEMENT_EXPORT_COMPLETE',all_scanned),('SET_GEOMETRY_MAPPING_COMPLETE',all_scanned),('SURFACE_GEOMETRY_MAPPING_COMPLETE',all_scanned),('BC_GEOMETRY_MAPPING_COMPLETE',all_scanned),('LOAD_GEOMETRY_MAPPING_COMPLETE',all_scanned),('CONSTRAINT_GEOMETRY_MAPPING_COMPLETE',all_scanned),('INTERACTION_GEOMETRY_MAPPING_COMPLETE',all_scanned),('STIFFENER_FORENSIC_SCAN_COMPLETE',all_scanned),('PBL_PIN_HOLE_FORENSIC_SCAN_COMPLETE',all_scanned),('KNIFE_HINGE_FORENSIC_SCAN_COMPLETE',all_scanned),('GS_END_DEVICE_FORENSIC_SCAN_COMPLETE',all_scanned),('MODEL_COMPARISONS_COMPLETE',bool(comp) or len(before['model_keys'])<2),('GENERATED_FILES_HASHED',False),('TEMP_JOBS_CLEANED',len(tempjobs)==0),('MODEL_KEYS_UNCHANGED',safety['MODEL_KEYS_UNCHANGED']),('PERMANENT_JOB_KEYS_UNCHANGED',safety['PERMANENT_JOB_KEYS_UNCHANGED']),('MODEL_REPOSITORY_COUNTS_UNCHANGED',safety['MODEL_REPOSITORY_COUNTS_UNCHANGED']),('CAE_SAVED',False),('ANALYSIS_SUBMITTED',False),('FORENSIC_SCAN_PASS',False),('MANUAL_REVIEW_REQUIRED',True),('MODEL_BUILD_AUTHORIZED',False)])
            summary=OrderedDict([('scanner','UCFT_ABAQUS_CURRENT_STATE_FORENSIC_SCANNER_v1'),('schema_version',SCHEMA_VERSION),('start_state',before),('end_state',after),('safety_comparison',safety),('scan_directory',scan),('zip_path',zpath),('file_inventory_count',len(files)),('script_provenance_count',len(scripts)),('model_manifest_names',list(mans.keys())),('inp_exports',exports),('comparison_summary',comp),('warnings',warnings),('errors',errors),('elapsed_seconds_before_zip',time.time()-start),('fixed_boundaries',{'CAE_SAVED':False,'ANALYSIS_SUBMITTED':False,'MANUAL_REVIEW_REQUIRED':True,'MODEL_BUILD_AUTHORIZED':False})])
            write_text(os.path.join(scan,'00_RUN_SUMMARY.txt'),run_summary_text(summary))
            gate['GENERATED_FILES_HASHED']=True
            required=[k for k in gate if k not in ['CAE_SAVED','ANALYSIS_SUBMITTED','FORENSIC_SCAN_PASS','MANUAL_REVIEW_REQUIRED','MODEL_BUILD_AUTHORIZED']]
            gate['FORENSIC_SCAN_PASS']=all(bool(gate[k]) for k in required) and not errors and not gate['CAE_SAVED'] and not gate['ANALYSIS_SUBMITTED']
            write_json(os.path.join(scan,'00_REVIEW_GATE.json'),gate)
            write_text(os.path.join(scan,'00_REVIEW_GATE.txt'),gate_text(gate))
            gh=generated_hashes(scan)
            csv_write(os.path.join(p['hash'],'generated_files_sha256.csv'),['relative_path','absolute_path','size_bytes','sha256'],gh)
            try:
                ziprec=make_zip(scan,zpath); write_text(zpath+'.sha256.txt','path=%s\nsize_bytes=%s\nsha256=%s\n'%(ziprec['path'],ziprec['size_bytes'],ziprec['sha256']))
            except Exception as e: errlog(errors,'zip_creation',e)
            progress('='*90); progress('FORENSIC SCAN FINISHED'); progress('Output: '+scan); progress('ZIP: '+s(ziprec)); progress('FORENSIC_SCAN_PASS = '+s(gate['FORENSIC_SCAN_PASS'])); progress('MANUAL_REVIEW_REQUIRED = TRUE'); progress('MODEL_BUILD_AUTHORIZED = FALSE'); progress('CAE_SAVED = FALSE'); progress('ANALYSIS_SUBMITTED = FALSE'); progress('='*90)

try:
    main()
except Exception as fatal:
    print('='*110); print('FORENSIC SCANNER FATAL ERROR'); print(s(fatal)); print(traceback.format_exc()); print('No CAE save/saveAs was called.'); print('No Data Check or analysis was submitted.'); print('MODEL_BUILD_AUTHORIZED = FALSE'); print('='*110)
