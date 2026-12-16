import native as n,json,copy
from pathlib import Path
n.jobs.clear()
d=json.loads((n.O/'native/full-bag/scenario.json').read_text());s=d['steps'];press=lambda k:{'press':k,'hold':0.12,'wait':0.8}
# R491 native field menu screenshots show item on first RIGHT, status on second. Correct real menu input.
new=s[:58]+[press('A'),{'shot':'item-member'},press('A'),{'shot':'item-list'},press('A'),{'shot':'item-action'},press('DOWN'),press('RIGHT'),press('RIGHT'),{'shot':'drop-action'},press('A'),{'shot':'drop-confirmation'},press('UP'),press('A'),{'shot':'herb-dropped'}]+s[76:]
n.add('full-bag-drop-menu',d['start'],new,d.get('requires_symbols'))
for name,x,y,direction in [('west-gate-corner',15,29,'SE'),('east-gate-corner',20,29,'SW'),('west-ledge-corner',5,14,'SW')]:
 if (x,y) not in n.seen: print('unreachable',name);continue
 out=n.O/'native'/name;out.mkdir(parents=True,exist_ok=True);p=out/'plan.json';p.write_text(json.dumps(dict(name='R491 Parish '+name,map='Field_EditorParishExterior',start=dict(n.base,xz=[x*16+8,y*16+8]),probes=[{'name':name,'from':[x,y],'dir':direction,'expect':'blocked'}],base_save=str(n.save),limits=dict(total_s=30,probe_s=20)),indent=2));n.jobs.append((name,['python','tools/qa/collision/ashcol.py','traverse','--plan',str(p),'--rom',str(n.rom),'--elf',str(n.elf),'--backend','headless','--out',str(out)],out))
# Avoid overwriting original scenario results: imports re-emit identical plans only.
if __name__=='__main__':
 with n.concurrent.futures.ThreadPoolExecutor(max_workers=4) as ex: results=list(ex.map(n.run,n.jobs))
 (n.O/'retry2-results.json').write_text(json.dumps(results,indent=2))
