# Usage : python ui_to_api.py <object_info.json> <workflow_ui.json> <sortie_api.json> [overrides_json]  -- convertit un workflow UI ComfyUI au format API
import json,sys
oi=json.load(open(sys.argv[1],encoding='utf-8')); wf=json.load(open(sys.argv[2],encoding='utf-8')); out=sys.argv[3]
over=json.loads(sys.argv[4]) if len(sys.argv)>4 else {}
UI={'Note','MarkdownNote','Reroute','PrimitiveNode'}
links={l[0]:l for l in wf['links']}
WIDGET_T={'INT','FLOAT','STRING','BOOLEAN','COMBO','COLOR'}
api={}
for n in wf['nodes']:
    t=n['type']
    if t in UI or n.get('mode',0)==4: continue
    spec=oi[t]['input']; order=oi[t].get('input_order',{})
    names=order.get('required',[])+order.get('optional',[])
    allspec={**spec.get('required',{}),**spec.get('optional',{})}
    linked={i['name']:links[i['link']] for i in n.get('inputs',[]) if i.get('link') is not None}
    wv=list(n.get('widgets_values') or []) if isinstance(n.get('widgets_values'),list) else []
    inputs={}
    for name in names:
        s=allspec[name]; typ=s[0]; opt=s[1] if len(s)>1 and isinstance(s[1],dict) else {}
        is_widget=isinstance(typ,list) or typ in WIDGET_T
        if is_widget:
            val=wv.pop(0) if wv else None
            if opt.get('control_after_generate') or (name in ('seed','noise_seed')): 
                if wv and wv[0] in ('fixed','increment','decrement','randomize'): wv.pop(0)
        if typ=='COMFY_DYNAMICCOMBO_V3':
            val=wv.pop(0); inputs[name]=val
            optd=next(o for o in opt['options'] if o['key']==val)
            for sub,ss in optd['inputs'].get('required',{}).items():
                inputs[name+'.'+sub]=wv.pop(0)
            continue
        if name in linked:
            l=linked[name]; inputs[name]=[str(l[1]),l[2]]
        elif is_widget and val is not None:
            inputs[name]=val
    if wv: print('ATTENTION valeurs restantes',n['id'],t,wv)
    api[str(n['id'])]={'class_type':t,'inputs':inputs,'_meta':{'title':n.get('title',t)}}
for nid,kv in over.items():
    api[nid]['inputs'].update(kv)
json.dump({'prompt':api},open(out,'w',encoding='utf-8'),indent=1)
print('nodes API:',len(api))
