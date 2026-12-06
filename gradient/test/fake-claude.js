// In-memory stand-in for the artifact runtime: db (doc/collection/query/onSnapshot) + sample.
(function(){
  const store = new Map(); const listeners = new Set(); const log = [];
  const clone = v => JSON.parse(JSON.stringify(v));
  const isObj = v => v && typeof v === 'object' && !Array.isArray(v);
  function merge(a,b){ const o = Object.assign({}, a); for(const [k,v] of Object.entries(b)){ o[k] = (isObj(v) && isObj(a[k])) ? merge(a[k], v) : clone(v); } return o; }
  function snapDoc(path){ const d = store.get(path); return {id:path.split('/').pop(), exists:!!d, data:()=> d?clone(d):undefined, metadata:{fromCache:false,hasPendingWrites:false}}; }
  function runQuery(q){
    let docs = [...store.keys()].filter(p=>{ const segs=p.split('/'); return segs.length===q.path.split('/').length+1 && p.startsWith(q.path+'/'); }).map(snapDoc);
    for(const [f,op,v] of q.wheres){ docs = docs.filter(d=>{ const x=d.data()[f]; return op==='=='?x===v:op==='>='?x>=v:op==='<='?x<=v:op==='>'?x>v:op==='<'?x<v:true; }); }
    if(q.order){ const [f,dir]=q.order; docs.sort((a,b)=>{ const x=a.data()[f], y=b.data()[f]; if(x===y) return 0; if(x===undefined) return 1; if(y===undefined) return -1; return (x<y?-1:1)*(dir==='desc'?-1:1); }); }
    else docs.sort((a,b)=>a.id.localeCompare(b.id));
    if(q.lim) docs = docs.slice(0,q.lim);
    return {docs, size:docs.length, empty:!docs.length, docChanges:()=>[], metadata:{fromCache:false,hasPendingWrites:false}};
  }
  function notify(){ for(const l of listeners) setTimeout(()=>l(),0); }
  function docRef(path){
    if(path.split('/').length%2) throw new TypeError('doc path needs even segments: '+path);
    return { id:path.split('/').pop(), path,
      get: async()=>snapDoc(path),
      set: async(data)=>{ if(!isObj(data)) throw {code:'invalid_argument'}; store.set(path, clone(data)); log.push(['set',path]); notify(); },
      update: async(data)=>{ if(!store.has(path)) throw {code:'invalid_argument', message:'missing'}; store.set(path, merge(store.get(path), data)); log.push(['update',path]); notify(); },
      delete: async()=>{ store.delete(path); notify(); },
      onSnapshot:(next, err)=>{ const l=()=>next(snapDoc(path)); listeners.add(l); setTimeout(l,5); return ()=>listeners.delete(l); },
      collection:(p)=>collRef(path+'/'+p) };
  }
  function query(path, wheres=[], order=null, lim=null){
    const q={path,wheres,order,lim};
    return { where:(f,op,v)=>query(path,[...wheres,[f,op,v]],order,lim), orderBy:(f,d='asc')=>query(path,wheres,[f,d],lim), limit:(n)=>query(path,wheres,order,n),
      get: async()=>runQuery(q), onSnapshot:(next)=>{ const l=()=>next(runQuery(q)); listeners.add(l); setTimeout(l,5); return ()=>listeners.delete(l); } };
  }
  function collRef(path){ if(path.split('/').length%2===0) throw new TypeError('collection path needs odd segments: '+path); return Object.assign(query(path), {path, doc:(id)=>docRef(path+'/'+(id||Math.random().toString(36).slice(2))), add: async(d)=>{ const r=docRef(path+'/'+Math.random().toString(36).slice(2)); await r.set(d); return r; }}); }
  const db = { doc:docRef, collection:collRef };
  const sampleCalls = [];
  async function sample(input, opts={}){ sampleCalls.push({input, opts}); const text = window.__sampleReply ? window.__sampleReply(input) : 'Score 7/10. Stronger: Dr. Ahmed, I recommend X. Shall I enter it?'; if(opts.onText) setTimeout(()=>opts.onText({text, delta:text}),5); await new Promise(r=>setTimeout(r,20)); return {text, truncated:false, modelTierApplied:'default'}; }
  sample.json = async(input, opts={})=>{ sampleCalls.push({input, opts, json:true}); if(window.__sampleJsonFail) throw {code:window.__sampleJsonFail}; const r = window.__sampleJson ? window.__sampleJson(input) : {}; if(opts.onText) setTimeout(()=>opts.onText({text:JSON.stringify(r), delta:''}),5); await new Promise(res=>setTimeout(res, window.__sampleDelay||20)); return r; };
  sample.limits = async()=>({maxPromptBytes:262144});
  window.__fake = {store, log, sampleCalls, seed:(path, data)=>store.set(path, clone(data))};
  window.claude = { use: async(name)=> window.__noClaude ? null : name==='db'?db : name==='sample'?sample : null };
})();
