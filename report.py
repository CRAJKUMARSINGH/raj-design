import argparse, csv, json, math, re
from pathlib import Path
from collections import Counter
from xml.sax.saxutils import escape
from openpyxl.formula.tokenizer import Tokenizer
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, PageBreak, KeepTogether
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib import colors
from engine import calculate
from workbook import load_source_workbook

def fmt(x):
 if x is None: return 'not available'
 if isinstance(x,float): return f'{x:.9g}'
 return str(x)
def numeric(x):
 try: return float(x)
 except (ValueError,TypeError): return None

def build(path,out,overrides,baseline=None,*,replayed=None):
 w=load_source_workbook(path); cached=load_source_workbook(path,data_only=True)
 replayed = replayed or {}
 raw=baseline if baseline is not None else calculate(path,overrides)
 prefix="'["+path.name+"]"
 vals={k[len(prefix):].upper():str(v) for k,v in raw.items() if k.upper().startswith(prefix.upper())}
 def lookup(sheet,ref):
  if '!' in ref:
   sheet,ref=ref.rsplit('!',1);sheet=sheet.strip("'").replace("''", "'")
  ref=ref.replace('$','').upper()
  return vals.get(sheet.upper()+"'!"+ref)
 def substitute(s,formula):
  try: tokens=Tokenizer(formula).items
  except Exception: return 'Substitution unavailable (unsupported formula syntax).'
  result=[]
  for t in tokens:
   v=t.value
   if t.type=='OPERAND' and t.subtype=='RANGE':
    a=lookup(s,v); n=numeric(a)
    if n is not None and math.isfinite(n): v='('+fmt(n)+')'
    elif a is not None: v='['+v+': '+a+']'
    else: v='['+v+': unresolved/range]'
   result.append(v)
  return ''.join(result)
 styles=getSampleStyleSheet(); styles.add(ParagraphStyle(name='Calc',fontName='Helvetica',fontSize=9,leading=12,textColor=colors.HexColor('#243746'),spaceAfter=2));styles.add(ParagraphStyle(name='Step',fontName='Helvetica-Bold',fontSize=10,leading=13,textColor=colors.HexColor('#12666d'),spaceBefore=5,spaceAfter=3));styles['Calc'].leading=11;styles['Heading1'].textColor=colors.HexColor('#18374c');styles['Heading2'].textColor=colors.HexColor('#18374c')
 def p(t,style='Calc'):return Paragraph(escape(str(t)),styles[style])
 story=[]; counts=Counter(); rows=[]; sections=[]
 for s in w:
  blocks=[]; local=Counter(); context='';
  for row in s.iter_rows():
   labels=[str(c.value).strip() for c in row if c.data_type!='f' and isinstance(c.value,str) and len(c.value.strip())>2 and not c.value.startswith('=')]
   fs=[(c,c.value if isinstance(c.value,str) else getattr(c.value,'text',None))
       for c in row if c.data_type=='f' or (s.title,c.coordinate) in replayed]
   fs=[(c,formula) for c,formula in fs if formula]
   if labels: context=' | '.join(dict.fromkeys(labels))
   if not fs:
    if labels and any(len(x)>12 for x in labels): blocks.append(p(context))
    continue
   for c,formula in fs:
    a=lookup(s.title,c.coordinate); b=cached[s.title][c.coordinate].value; an=numeric(a);bn=numeric(b)
    if a is None or a.startswith('#') or a=='empty': status='UNRESOLVED'
    elif an is not None and bn is not None: status='MATCH' if math.isclose(an,bn,rel_tol=1e-7,abs_tol=1e-7) else 'DIFFERS'
    elif str(a)==str(b): status='MATCH'
    else: status='REVIEW'
    counts[status]+=1;local[status]+=1
    label=' | '.join(labels) if labels else ('Continuation: '+context if context else 'Unlabelled calculation')
    replacement = replayed.get((s.title,c.coordinate))
    sub=substitute(s.title,replacement or formula)
    rows.append([s.title,c.coordinate,label,formula,sub,fmt(b),fmt(a),status,replacement])
    equations = [p('Equation: '+formula)]
    if replacement:
     equations.append(p('Equation used for replay: '+replacement))
    blocks.append(KeepTogether([p(f'{c.coordinate}  |  {label[:350]}','Step'),*equations,p('Numerical substitution: '+sub),p('Computed: '+fmt(a)+'   |   Original stored: '+fmt(b)+'   |   '+status),Spacer(1,3)]))
  if local: sections.append((s.title,local,blocks))
 story.extend([p('RAJ-DESIGN','Title'),p('Legacy engineering computation record','Heading1'),p('Source: '+path.name),p('Experimental legacy calculation engine. Original worksheet wording is retained as historical context.'),p('Computed cells are compared with original workbook caches. Missing dependencies are marked unresolved.'),p('Baseline comparison: '+str(dict(counts)),'Heading2'),p('DIFFERS can also result from intentional input overrides. Range substitutions are not expanded. Worksheet text may contain stale conclusions.'),p('Calculation chapters','Heading2')])
 for name,local,_ in sections:story.append(p(name+' — '+str(sum(local.values()))+' calculations; '+', '.join(f'{k}: {v}' for k,v in local.items())))
 for i,(name,local,blocks) in enumerate(sections,1):story.extend([PageBreak(),p(f'{i:02d} / {name}','Heading1'),p('Original worksheet sequence | '+str(dict(local))),Spacer(1,8),*blocks])
 def footer(c,d):
  W,H=landscape(A4);c.setStrokeColor(colors.HexColor('#12666d'));c.line(30,H-27,W-30,H-27);c.setFont('Helvetica',8);c.setFillColor(colors.HexColor('#243746'));c.drawString(30,H-19,'RAJ-DESIGN  /  LEGACY COMPUTATION RECORD');c.drawString(30,17,'UNVERIFIED ENGINEERING OUTPUT  |  NOT FOR CONSTRUCTION');c.drawRightString(W-30,17,str(d.page))
 SimpleDocTemplate(str(out),pagesize=landscape(A4),leftMargin=32,rightMargin=32,topMargin=36,bottomMargin=30).build(story,onFirstPage=footer,onLaterPages=footer)
 with out.with_suffix('.csv').open('w',newline='',encoding='utf-8-sig') as f:
  cw=csv.writer(f);cw.writerow(['sheet','cell','source_context','formula','substitution','cached','computed','status','replayed_formula']);cw.writerows(rows)
 print(dict(counts))
 return dict(counts)
if __name__=='__main__':
 a=argparse.ArgumentParser();a.add_argument('workbook',type=Path);a.add_argument('--output',type=Path,default=Path('design.pdf'));a.add_argument('--inputs',type=Path);x=a.parse_args();build(x.workbook,x.output,json.loads(x.inputs.read_text()) if x.inputs else {})
