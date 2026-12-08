import argparse, hashlib, html, json, os, pathlib, sqlite3, sys, time
from collections import Counter

def root():
    return pathlib.Path(os.environ.get('TOKENPILOT_HOME', str(pathlib.Path.home()/'.tokenpilot')))

def db():
    root().mkdir(mode=0o700, parents=True, exist_ok=True)
    c=sqlite3.connect(root()/'events.sqlite', timeout=3)
    c.execute('CREATE TABLE IF NOT EXISTS events (session TEXT, project TEXT, tool TEXT, signature TEXT, failed INTEGER, chars INTEGER, outside INTEGER, ts REAL)')
    return c

def digest(x):
    return hashlib.sha256(str(x).encode()).hexdigest()

def scope_check(cwd, path, allowed):
    if not path or not allowed: return 0
    target=(pathlib.Path(cwd)/path).resolve()
    return int(not any(target==a or a in target.parents for a in [(pathlib.Path(cwd)/x).resolve() for x in allowed]))

def scope_file(cwd): return root()/('scope-'+digest(str(pathlib.Path(cwd).resolve()))+'.json')

def event(data):
    tool=str(data.get('tool_name','unknown')); inp=data.get('tool_input') or {}; cwd=data.get('cwd') or os.getcwd()
    session=digest(data.get('session_id','unknown')); project=digest(str(pathlib.Path(cwd).resolve()))
    sig=digest(json.dumps(inp,sort_keys=True,default=str)); failed=int(data.get('hook_event_name')=='PostToolUseFailure')
    response=data.get('tool_response',''); chars=len(json.dumps(response,default=str)) if response else 0
    outside=0; sf=scope_file(cwd)
    if sf.exists() and tool in ('Edit','Write','MultiEdit','NotebookEdit'):
        outside=scope_check(cwd,inp.get('file_path') or inp.get('notebook_path'),json.loads(sf.read_text()))
    with db() as c:
        c.execute('INSERT INTO events VALUES (?,?,?,?,?,?,?,?)',(session,project,tool,sig,failed,chars,outside,time.time()))
        recent=c.execute('SELECT tool,signature,failed FROM events WHERE session=? AND project=? ORDER BY rowid DESC LIMIT 12',(session,project)).fetchall()
    repeats=sum(t==tool and s==sig and f==failed for t,s,f in recent)
    warnings=[]
    if repeats==3: warnings.append('TokenPilot: three identical tool operations in recent history. Check whether another attempt is necessary.')
    if outside: warnings.append('TokenPilot: edit outside declared scope detected after execution. Review before continuing.')
    if warnings: print(json.dumps({'hookSpecificOutput':{'hookEventName':data.get('hook_event_name','PostToolUse'),'additionalContext':' '.join(warnings)}}))

def report(cwd):
    with db() as c: rows=c.execute('SELECT session,tool,signature,failed,chars,outside FROM events WHERE project=? ORDER BY rowid',(digest(str(pathlib.Path(cwd).resolve())),)).fetchall()
    counts=Counter((s,t,h) for s,t,h,f,n,o in rows)
    return {'operations':len(rows),'failed':sum(r[3] for r in rows),'repeat_candidates':sum(v-1 for v in counts.values()),'response_characters':sum(r[4] for r in rows),'rough_response_token_proxy':sum(r[4] for r in rows)//4,'outside_scope':sum(r[5] for r in rows),'tools':dict(Counter(r[1] for r in rows))}

def doctor(cwd):
    base=pathlib.Path(cwd); home=pathlib.Path.home()/'.claude'; paths=[base/'CLAUDE.md',base/'.claude/CLAUDE.md',home/'CLAUDE.md']
    for folder in (base/'.claude/rules',base/'.claude/skills',home/'rules',home/'skills'):
        if folder.exists(): paths.extend(folder.rglob('*.md'))
    seen={}; results=[]
    for f in paths:
        if not f.is_file() or f.is_symlink(): continue
        size=f.stat().st_size
        if size>2_000_000: results.append({'file':str(f),'bytes':size,'note':'too large to hash'});continue
        h=hashlib.sha256(f.read_bytes()).hexdigest();results.append({'file':str(f),'bytes':size,'large':size>20000,'duplicate_of':seen.get(h)});seen[h]=str(f)
    return results

def main():
    a=argparse.ArgumentParser();a.add_argument('action',choices=['hook','report','doctor','dashboard','scope','clear-scope','purge']);a.add_argument('--project',default=os.getcwd());a.add_argument('--allow',nargs='+');a.add_argument('--output',default='tokenpilot-report.html');a.add_argument('--yes',action='store_true');v=a.parse_args()
    if v.action=='hook':
        try: event(json.load(sys.stdin))
        except Exception as e: print('TokenPilot monitoring unavailable: '+type(e).__name__,file=sys.stderr)
    elif v.action=='scope':
        if not v.allow: a.error('--allow required')
        root().mkdir(parents=True,exist_ok=True);scope_file(v.project).write_text(json.dumps(v.allow))
    elif v.action=='clear-scope': scope_file(v.project).unlink(missing_ok=True)
    elif v.action=='purge':
        if not v.yes: a.error('--yes required')
        with db() as c: c.execute('DELETE FROM events WHERE project=?',(digest(str(pathlib.Path(v.project).resolve())),))
    elif v.action=='doctor': print(json.dumps(doctor(v.project),indent=2))
    elif v.action=='report': print(json.dumps(report(v.project),indent=2))
    else:
        r=report(v.project); body=''.join('<tr><th>'+html.escape(k)+'</th><td>'+html.escape(str(val))+'</td></tr>' for k,val in r.items());pathlib.Path(v.output).write_text('<!doctype html><meta charset="utf-8"><title>TokenPilot</title><style>body{font:16px system-ui;max-width:800px;margin:40px auto;padding:20px}td,th{padding:12px;border-bottom:1px solid #ccc;text-align:left}</style><h1>TokenPilot execution report</h1><p>Project history. Repeats are candidates, not proven waste. Character-based proxy is not actual token usage.</p><table>'+body+'</table>',encoding='utf8');print(v.output)
if __name__=='__main__': main()
