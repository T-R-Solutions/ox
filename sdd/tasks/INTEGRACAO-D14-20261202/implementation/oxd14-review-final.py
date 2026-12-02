from pathlib import Path
import json,hashlib,tomllib,runpy,collections
R=Path('/home/rodrigo/Projetos/ox');O=R/'sdd/tasks/INTEGRACAO-D14-20261202/implementation';P=O.parent/'preflight';OLD=R/'sdd/tasks/FECHAMENTO-F0-20261201/r2/dependencies'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
review=runpy.run_path(str(OLD/'review.py'),run_name='import_only')
selection=json.loads((O/'dependencies-advisory-selection.json').read_text());tree=json.loads((OLD/'sources/tree.json').read_text());entries={v['path']:v for v in tree['tree']};new=json.loads((P/'rustsec-new-bindings.json').read_text());newmap={v['upstream_path']:v for v in new['entries']}
advisories=[]
for v in selection['selected']:
 path=v['path'];f=R/newmap[path]['path'] if path in newmap else OLD/'sources'/path
 assert all(not x.is_symlink() for x in [f,*f.parents]);data=f.read_bytes();assert hashlib.sha1(b'blob '+str(len(data)).encode()+b'\0'+data).hexdigest()==entries[path]['sha']
 text=data.decode();a=tomllib.loads(text.split('```toml\n',1)[1].split('```',1)[0]);advisories.append((path,f,a))
actual=json.loads((O/'dependencies-actual-build.json').read_text())['compiled_packages'];rows=[]
for p in json.loads((O/'dependencies-identities-notices.json').read_text()):
 name,version=p['identity'].split('@');matches=[]
 for path,f,a in advisories:
  if a['advisory']['package']!=name:continue
  status=review['disposition'](version,a);disposition=status
  if status=='affected':
   if name=='ttf-parser' and version=='0.25.1':disposition='Existing F0-controlled unmaintained exception; maintainer owner; monthly/pre-release and dependency/toolchain/host/workload/advisory trigger review. No broader or production risk acceptance.'
   elif name=='rustybuzz' and version=='0.20.1':
    assert p['identity'] not in actual;disposition='Inactive optional iced_wgpu SVG closure in Cargo.lock/metadata only. Absent effective normal/build tree and frozen normal+instrumental compiler units. Activation forbidden without reopening ADR/Q10; no active-dependency exception granted.'
   else:raise AssertionError((name,version,a['advisory']['id']))
  matches.append({'id':a['advisory']['id'],'source':str(f),'source_sha256':sha(f),'tree_path':path,'blob_sha1':entries[path]['sha'],'status':status,'informational':a['advisory'].get('informational'),'versions':a['versions'],'disposition':disposition})
  
 rows.append({'identity':p['identity'],'compiled':p['identity'] in actual,'advisories':matches,'scope':'All239 metadata nodes conservatively, including dev/build/inactive optional.'})
counter=collections.Counter(a['status'] for p in rows for a in p['advisories'])
(O/'dependencies-advisory-review.json').write_text(json.dumps({'snapshot_commit':tree['sha'],'snapshot_date':selection['commit_date'],'tree_sha256':sha(OLD/'sources/tree.json'),'packages':len(rows),'selected_advisory_bodies':len(advisories),'package_advisory_comparisons':sum(counter.values()),'statuses':dict(counter),'packages_reviewed':rows,'limit':'Offline snapshot completeness for239 package names; not a current-online security scan or safety proof. No outstanding applicable advisory without named disposition in this snapshot.'},indent=2)+'\n')
identities=json.loads((O/'dependencies-identities-notices.json').read_text());zune=json.loads((P/'zune-notices.json').read_text())
for row in identities:
 for z in zune['entries']:
  if row['identity']!=z['package'].rsplit('-',1)[0]+'@'+z['package'].rsplit('-',1)[1]:continue
  notice=R/z['notice_path'];assert sha(notice)==z['sha256'];source=Path(row['manifest_path']).parent/'src/lib.rs';header=source.read_text().split('*/',1)[0]+'*/'
  row['selected_license_alternative']='Zlib';row['notices'].append({'path':str(notice),'sha256':sha(notice),'bytes':notice.stat().st_size,'exact_upstream_commit':z['commit'],'source_url':z['raw_url'],'blob_sha1':z['git_blob_sha1']});row['upstream_copyright_header']={'source':str(source),'source_sha256':sha(source),'verbatim_header':header};row['publication_notice_absence']='Published archive omits full license text; exact repository-root Zlib text recovered from publication VCS commit, verified raw/API/blob. Copyright/header preserved.'
(O/'dependencies-identities-notices.json').write_text(json.dumps(identities,indent=2)+'\n')
print('advisories',len(advisories),'comparisons',sum(counter.values()),dict(counter),'zune license alternatives selected')
