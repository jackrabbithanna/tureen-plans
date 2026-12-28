
"""In the GNOME 50 runtime: does Mermaid 13 take each source? check.py mermaid.js IN.json OUT.json SVGDIR"""
import sys,json,os
import gi
gi.require_version('JavaScriptCore','6.0')
from gi.repository import JavaScriptCore as J
ctx=J.Context(); ctx.evaluate(open(sys.argv[1]).read(),-1); os.makedirs(sys.argv[4],exist_ok=True)
ctx.evaluate("mermaid.initialize({output:{cssVariables:false},securityLevel:'strict',fontFamily:'Adwaita Sans',themeVariables:{dropShadow:'none'}})",-1)
out=[]
for o in json.load(open(sys.argv[2])):
    s=(o.get('result') or (o.get('args') or {}).get('source'))
    if not s: out.append(dict(o,ok=None)); continue
    ctx.set_value('SRC',J.Value.new_string(ctx,s))
    ctx.evaluate("OUT=null; mermaid.render('d',SRC).then(async r=>{let p=null; try{p=(await mermaid.prepare(SRC)).parse.diagnostics}catch(e){} OUT=JSON.stringify({ok:true,svg:r.svg,type:r.diagramType,warnings:r.warnings,diagnostics:p})},e=>{OUT=JSON.stringify({ok:false,message:String(e.message),code:e.code})})",-1)
    x=ctx.get_exception()
    if x: r={'ok':False,'message':x.report()}; ctx.clear_exception()
    else: r=json.loads(ctx.evaluate('OUT',-1).to_string())
    svg=r.pop('svg',None)
    if svg: open(f"{sys.argv[4]}/{o['id']}.svg",'w').write(svg)
    out.append(dict(o,**r))
json.dump(out,open(sys.argv[3],'w'),indent=1,ensure_ascii=False)
