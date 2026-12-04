import fitz, zipfile, pathlib, re, math, collections, shutil, json, os
import sys, tempfile
ROOT=pathlib.Path(sys.argv[1]).resolve()
DEST=ROOT/'XJTU_exam_tex'
BASE=pathlib.Path(tempfile.mkdtemp(prefix='tex-recovery-'))
expected=json.loads(pathlib.Path(sys.argv[2]).read_text(encoding='utf8'))
paths=['XJTU_exam_paper_remake-main/'+x['file'] for x in expected]
# Use original names, but ASCII identifiers for build paths.
TEMPLATE=r'''\usepackage{fontspec,xeCJK,amsmath,amssymb,graphicx,xcolor,tikz}
\usetikzlibrary{arrows.meta}
\setmainfont{STIXGeneral}
\setCJKmainfont{Noto Serif CJK SC}
\newfontfamily\ExamSTIX{STIXGeneral}
\newfontfamily\ExamLatin{lmroman10-regular.otf}
\newfontfamily\ExamSans{DejaVu Sans}
\newfontfamily\ExamBracket{STIXSizeOneSym}
\newfontfamily\ExamSerif{DejaVu Serif}
\newfontfamily\ExamSC{Noto Serif CJK SC}
\newCJKfontfamily\ExamCJKSC{Noto Serif CJK SC}
\newfontfamily\ExamJP{Noto Serif CJK JP}
\newCJKfontfamily\ExamCJKJP{Noto Serif CJK JP}
\newfontfamily\ExamSong{FandolSong-Regular.otf}[BoldFont=FandolSong-Bold.otf]
\newCJKfontfamily\ExamCJKS o ng{FandolSong-Regular.otf}
\newfontfamily\ExamFang{FandolFang-Regular.otf}
\newCJKfontfamily\ExamCJKFang{FandolFang-Regular.otf}
\newcommand{\FontSC}{\ExamSC\ExamCJKSC}
\newcommand{\FontJP}{\ExamJP\ExamCJKJP}
\newcommand{\FontSong}{\ExamSong\ExamCJKSong}
\newcommand{\FontFang}{\ExamFang\ExamCJKFang}
\newcommand{\FontSTIX}{\ExamSTIX}
\newcommand{\FontLatin}{\ExamLatin}
\newcommand{\FontSans}{\ExamSans}
\newcommand{\FontSerif}{\ExamSerif}
\newcommand{\Span}[8]{\put(#1,#2){\makebox(0,0)[lb]{\raisebox{0pt}[0pt][0pt]{\rotatebox{#3}{\resizebox{#4bp}{\height}{\mbox{\csname Font#5\endcsname\fontsize{#6bp}{#6bp}\selectfont#7#8}}}}}}}
\newcommand{\Canvas}[3]{\begingroup\setlength{\unitlength}{1bp}\begin{picture}(#1,#2)(0,0)#3\end{picture}\endgroup}
\newcommand{\VectorLayer}[3]{\put(0,0){\begin{tikzpicture}[x=1bp,y=1bp,baseline=(current bounding box.south)]\path[use as bounding box](0,0) rectangle (#1,#2);#3\end{tikzpicture}}}
\newcommand{\ExamParagraph}[1]{\par\noindent #1\par\smallskip}
\newcommand{\ExamHeading}[1]{\par\medskip\noindent\textbf{#1}\par\smallskip}
\newcommand{\ExamBlock}[1]{\par\noindent\makebox[\linewidth][c]{#1}\par\smallskip}
\newcommand{\SourcePage}[1]{\par\smallskip}
'''.replace('ExamCJKS o ng','ExamCJKSong')
(BASE/'exam-common.tex').write_text(TEMPLATE,encoding='utf8')
# Use codepoint text (no font extraction); special private use pieces map to STIX/Unicode brackets.
PUA={'\uf8ee':'⎛','\uf8f0':'⎝','\uf8eb':'⎞','\uf8ed':'⎠','\uf8f6':'⎜','\uf8f8':'⎟','\uf8f9':'⎜','\uf8fb':'⎟'}
ESC={'\\':r'\textbackslash{}','{':r'\{','}':r'\}','#':r'\#','$':r'\$','%':r'\%','&':r'\&','_':r'\_','^':r'\textasciicircum{}','~':r'\textasciitilde{}','\u00ad':'-','\u00a0':r'\nobreakspace{}','\u200b':''}
MATH={'\\':r'\backslash ','{':r'\{','}':r'\}','#':r'\#','$':r'\$','%':r'\%','&':r'\&','_':r'\_','^':r'\hat{}','~':r'\sim ','−':'-','–':'-','×':r'\times ','÷':r'\div ','·':r'\cdot ','⋅':r'\cdot ','∗':r'\ast ','∩':r'\cap ','∪':r'\cup ','∈':r'\in ','∉':r'\notin ','∅':r'\varnothing ','⊂':r'\subset ','⊆':r'\subseteq ','⊃':r'\supset ','⊇':r'\supseteq ','⊕':r'\oplus ','⊗':r'\otimes ','∘':r'\circ ','∖':r'\setminus ','≠':r'\ne ','≤':r'\le ','≥':r'\ge ','≼':r'\preceq ','≽':r'\succeq ','⇒':r'\Rightarrow ','⇔':r'\Leftrightarrow ','→':r'\to ','←':r'\leftarrow ','↦':r'\mapsto ','∀':r'\forall ','∃':r'\exists ','∧':r'\land ','∨':r'\lor ','¬':r'\neg ','∞':r'\infty ','ℕ':r'\mathbb{N}','ℤ':r'\mathbb{Z}','ℚ':r'\mathbb{Q}','ℝ':r'\mathbb{R}','ℂ':r'\mathbb{C}','ℵ':r'\aleph ','ℜ':r'\Re ','ℑ':r'\Im ','⟨':r'\langle ','⟩':r'\rangle ','∣':r'\mid ','∥':r'\parallel ','√':r'\surd ','′':r'\prime ','″':r'\prime\prime ','…':r'\ldots ','⋯':r'\cdots ','∑':r'\sum ','∏':r'\prod ','∫':r'\int ','∠':r'\angle ','≈':r'\approx ','≡':r'\equiv ','±':r'\pm ','°':r'{}^\circ ','Ω':r'\Omega ','Ω':r'\Omega ','µ':r'\mu ','∂':r'\partial ','∇':r'\nabla '}
for c,n in zip('αβγδεζηθικλμνξοπρστυφχψω','alpha beta gamma delta epsilon zeta eta theta iota kappa lambda mu nu xi o pi rho sigma tau upsilon phi chi psi omega'.split()):MATH[c]=c if n=='o' else '\\'+n+' '
for c,n in zip('ΓΔΘΛΞΠΣΦΨΩ','Gamma Delta Theta Lambda Xi Pi Sigma Phi Psi Omega'.split()):MATH[c]='\\'+n+' '
def esc(s):return ''.join(ESC.get(c,PUA.get(c,c)) for c in s)
def fmt(x):return ('%.3f'%x).rstrip('0').rstrip('.') or '0'
def color(c):
 if c is None: return None
 if isinstance(c,int):c=((c>>16&255)/255,(c>>8&255)/255,(c&255)/255)
 if len(c)==1:c=c*3
 if len(c)==4:c=tuple((1-c[i])*(1-c[3]) for i in range(3))
 return '{rgb,1:red,%s;green,%s;blue,%s}'%tuple(fmt(i) for i in c[:3])
def font(s):
 f=s['font']; typ='SC' if 'CJKsc' in f else 'JP' if 'CJKjp' in f else 'Song' if 'FandolSong' in f else 'Fang' if 'FandolFang' in f else 'Sans' if 'Sans' in f or 'Helvetica' in f else 'Serif' if 'DejaVuSerif' in f else 'STIX'
 # STIX contains the Unicode mathematics repertoire, unlike TeX's legacy encodings.
 style=(r'\bfseries ' if s['flags']&16 or 'Bold' in f else '')+(r'\itshape ' if s['flags']&2 or 'Italic' in f or 'Oblique' in f or 'CMMI' in f else '')
 return typ,style

def lines(p):
 out=[]
 for b in p.get_text('rawdict',flags=fitz.TEXTFLAGS_RAWDICT & ~fitz.TEXT_PRESERVE_IMAGES)['blocks']:
  if b['type']!=0:continue
  for l in b['lines']:
   ss=[];vx,vy=l['dir'];
   for s in l['spans']:
    groups=[]
    for c in s['chars']:
     if not groups:groups.append([c]);continue
     prev=groups[-1][-1];delta=(c['origin'][0]-prev['origin'][0])*(-vy)+(c['origin'][1]-prev['origin'][1])*vx
     if abs(delta)>.35:groups.append([c])
     else:groups[-1].append(c)
    for g in groups:
     t=''.join(c['c'] for c in g)
     if not t.strip():continue
     r=fitz.Rect(g[0]['bbox'])
     for c in g[1:]:r|=fitz.Rect(c['bbox'])
     ns={k:v for k,v in s.items() if k!='chars'};ns.update(text=t,bbox=tuple(r),origin=g[0]['origin']);ss.append(ns)
   if ss:out.append({'spans':ss,'bbox':fitz.Rect(l['bbox']),'dir':l['dir'],'text':''.join(c['c'] for s in l['spans'] for c in s['chars'])})
 def baseline(l):
  return max(l['spans'],key=lambda s:s['size'])['origin'][1]
 out.sort(key=lambda l:(baseline(l),l['bbox'].x0));merged=[]
 for l in out:
  if merged:
   r=merged[-1];gap=l['bbox'].x0-r['bbox'].x1
   if abs(l['dir'][1])<.01 and abs(r['dir'][1])<.01 and abs(baseline(l)-baseline(r))<.45 and -1<=gap<=5.5:
    r['spans']+=l['spans'];r['bbox']|=l['bbox'];r['text']+=l['text'];continue
  merged.append(l)
 return sorted(merged,key=lambda l:(l['bbox'].y0,l['bbox'].x0))

def drawpath(d,ox,oy,h):
 def xy(p):return '('+fmt(p.x-ox)+','+fmt(h-(p.y-oy))+')'
 opts=[]
 if 's' in d['type']:
  opts+=['draw='+color(d['color'] or (0,0,0)),'line width='+fmt(d['width'] or .25)+'bp']
  if d.get('stroke_opacity',1)!=1:opts+=['draw opacity='+fmt(d['stroke_opacity'])]
  cap=max(d.get('lineCap') or [0]); opts+=['line cap='+['butt','round','rect'][min(cap,2)]]
  opts+=['line join='+['miter','round','bevel'][min(int(d.get('lineJoin') or 0),2)]]
  ds=d.get('dashes') or ''; m=re.match(r'\[([^\]]*)\]\s*(.*)',ds)
  if m and m[1].strip():
   nums=[float(n) for n in m[1].split()];opts+=['dash pattern='+' '.join(('on ' if i%2==0 else 'off ')+fmt(v)+'bp' for i,v in enumerate(nums))]
   if m[2].strip():opts+=['dash phase='+fmt(float(m[2]))+'bp']
 else:opts+=['draw=none']
 if 'f' in d['type'] and d.get('fill') is not None:
  opts+=['fill='+color(d['fill'])]
  if d.get('fill_opacity',1)!=1:opts+=['fill opacity='+fmt(d['fill_opacity'])]
  if d.get('even_odd'):opts+=['even odd rule']
 else:opts+=['fill=none']
 parts=[];last=None
 for it in d['items']:
  typ=it[0]
  if typ=='l':
   a,b=it[1:];
   if last is None or abs(a-last)>.01:parts.append(xy(a))
   parts+=['--',xy(b)];last=b
  elif typ=='c':
   a,b,c,e=it[1:];
   if last is None or abs(a-last)>.01:parts.append(xy(a))
   parts+=['.. controls',xy(b),'and',xy(c),'..',xy(e)];last=e
  elif typ=='re':
   r=it[1];parts += [xy(r.tl),'rectangle',xy(r.br)];last=None
  elif typ=='qu':
   q=it[1];parts += [xy(q.ul),'--',xy(q.ur),'--',xy(q.lr),'--',xy(q.ll),'-- cycle'];last=None
 if not parts:return ''
 if d.get('closePath') and last is not None:parts+=['-- cycle']
 return '\\path['+','.join(opts)+'] '+' '.join(parts)+';'

STIX_ITALIC=set('°±µ·×˙ΔΠΩαβγδεημπστφω–—“”…ℕℚℝℤ−①②③')
def positioned(l,ox,oy,h):
 ss=l['spans'];deg=-math.degrees(math.atan2(l['dir'][1],l['dir'][0]));out=[]
 for s in ss:
  x,y=s['origin'];typ,style=font(s);text=s['text'];
  # trim leading/trailing whitespace? keep because x origin and target width refer to it.
  width=s['bbox'][2]-s['bbox'][0] if abs(deg)<1 else s['bbox'][3]-s['bbox'][1]
  if width<.05:continue
  # STIX symbols like checkmark may be absent; use amssymb.
  tx=esc(text).replace('✓',r'\ensuremath{\checkmark}')
  if typ=='STIX' and r'\itshape' in style:
   tx=''.join(('{\\upshape '+esc(c)+'}') if ord(c)>127 and c not in STIX_ITALIC else esc(c) for c in text).replace('✓',r'\ensuremath{\checkmark}')
  tx=re.sub(r'[⎛⎜⎝⎞⎟⎠]',lambda m:r'{\ExamBracket\upshape '+m[0]+'}',tx)
  tx=re.sub(r'[⁺⁻]',lambda m:r'{\ExamSans\upshape '+m[0]+'}',tx)
  if s['color']!=0:style+='\\color'+color(s['color'])+' '
  out.append('\\Span{%s}{%s}{%s}{%s}{%s}{%s}{%s}{%s}'%(fmt(x-ox),fmt(h-(y-oy)),fmt(deg),fmt(width),typ,fmt(s['size']),style,tx))
 return '\n'.join(out)

def canvas(ls,ds,rect):
 ox,oy,w,h=rect.x0,rect.y0,rect.width,rect.height
 v='\n'.join(drawpath(d,ox,oy,h) for d in ds)
 t='\n'.join('% '+l['text'].replace('\n',' ')+'\n'+positioned(l,ox,oy,h) for l in ls)
 return '\\Canvas{%s}{%s}{%%\n\\VectorLayer{%s}{%s}{%%\n%s\n}%%\n%s\n}'%(fmt(w),fmt(h),fmt(w),fmt(h),v,t)

def ismath(s):return s['font'].startswith(('STIX','CM','MSAM','MSBM'))
def mathtex(s):
 t=s['text'];italic=(s['flags']&2 or 'Italic' in s['font'] or 'CMMI' in s['font'])
 out=[]
 for x in re.findall(r'[A-Za-z]+|[^A-Za-z]',t):
  if x.isascii() and x.isalpha() and not italic:out.append(r'\mathrm{'+x+'}')
  else:out.extend(MATH.get(c,c if c.isascii() else ('\\text{'+esc(c)+'}')) for c in x)
 return ''.join(out).strip()

def mathrun(ss,base):
 # Group consecutive raised/lowered fragments into a single script. For nested scripts,
 # recurse on baseline clusters. The coordinate source retains exact positioning.
 out=[];i=0
 while i<len(ss):
  s=ss[i];dy=s['origin'][1]-base;small=abs(dy)>1.15 and (s['size']<max(t['size'] for t in ss)*.93 or s['flags']&1)
  if small:
   sign=1 if dy>0 else -1; script=[];j=i
   while j<len(ss):
    t=ss[j];diff=t['origin'][1]-base
    if diff*sign<=1.15:break
    script.append(t);j+=1
   bb=min(script,key=lambda q:abs(q['origin'][1]-base))['origin'][1]
   inner=mathrun(script,bb) if len(script)>1 else mathtex(script[0]);out.append(('_' if sign>0 else '^')+'{'+inner+'}');i=j
  else:out.append(mathtex(s));i+=1
 return ' '.join(out)

def inline(l):
 ss=l['spans'];out=[];i=0
 while i<len(ss):
  s=ss[i]
  if ismath(s):
   j=i+1
   while j<len(ss) and ismath(ss[j]):j+=1
   group=ss[i:j];base=max(group,key=lambda t:t['size'])['origin'][1]; m=mathrun(group,base)
   # A leading script has no base; source fallback handles it visually.
   if m.startswith(('^','_')):m='{}'+m
   out.append('\\('+m+'\\)');i=j
  else:
   tx=re.sub(r' {4,}',lambda m:r'\hspace{'+str(len(m[0])*.33)+'em}',esc(s['text']));out.append('\\textbf{'+tx+'}' if s['flags']&16 else tx);i+=1
 return ''.join(out)

def merge_rect(rects):
 r=fitz.Rect(rects[0]);
 for q in rects[1:]:r|=q
 return r

def group_flow(ls,ds,p):
 # Remove page frame and page-wide header rules; footer is rebuilt in main.
 ds=[d for d in ds if not (d['rect'].height>p.rect.height*.75 and d['rect'].width>p.rect.width*.65) and not (d['rect'].width>p.rect.width*.7 and d['rect'].height<.7)]
 ls=[l for l in ls if not (l['bbox'].y0>p.rect.height-70 and re.search(r'(第\s*\d+\s*页|共\s*\d+\s*页)',l['text']))]
 # Create local blocks by vertical overlap. Exact geometry in each block preserves figures,
 # complex fractions, tables and side-by-side choices without reinterpreting them.
 items=[]
 for l in ls:items.append((l['bbox'].y0,l['bbox'].y1,'l',l))
 for d in ds:
  r=d['rect'];items.append((r.y0-.5,r.y1+.5,'d',d))
 items.sort(key=lambda v:v[0]);bands=[]
 for a,b,k,v in items:
  if not bands or a>bands[-1][1]+1.25:bands.append([a,b,[],[]])
  else:bands[-1][1]=max(bands[-1][1],b)
  bands[-1][2 if k=='l' else 3].append(v)
 # Preserve the exam's fill-in header as a single editable component.
 if any('西安交通大学考试题' in l['text'] for l in ls):
  starts=[l['bbox'].y0 for l in ls if re.match(r'^\s*(一、|注意[:：]|（请将)',l['text'])]
  if starts:
   cutoff=min(starts)-1
   before=[b for b in bands if b[1]<cutoff];after=[b for b in bands if b[1]>=cutoff]
   if before:
    bands=[[before[0][0],before[-1][1],sum((b[2] for b in before),[]),sum((b[3] for b in before),[])]]+after
 return bands

def safe_text(ls,ds):
 if ds or not ls:return False
 if any(abs(l['dir'][1])>.01 for l in ls):return False
 # Single ordinary line or closely aligned text rows, no fraction/diagram labels.
 for l in ls:
  ss=l['spans'];t=l['text'];
  if not re.search(r'[\u3400-\u9fff]',t) and len(t.strip())<12 and l['bbox'].x0>120:return False
  if max(s['size'] for s in ss)<9:return False
  if any(c in t for c in PUA):return False
  if '√' in t and any(s['font'].startswith('CMEX') for s in ss):return False
 # Side-by-side rows (options, tables) should remain local positioned blocks.
 for i,l in enumerate(ls):
  for r in ls[i+1:]:
   if abs(max(l['spans'],key=lambda s:s['size'])['origin'][1]-max(r['spans'],key=lambda s:s['size'])['origin'][1])<2 and l['bbox'].x1<r['bbox'].x0+2:return False
 return True

def mainfile(n,name,mode,pc):
 isflow=mode=='flow';s=r'''\documentclass[11pt,a4paper]{article}
\usepackage[a4paper,margin=20mm]{geometry}
\input{../exam-common.tex}
\setlength{\parindent}{0pt}
\setlength{\parskip}{0pt}
'''
 if not isflow:s+=r'''\geometry{left=0pt,right=0pt,top=0pt,bottom=0pt,noheadfoot}
\pagestyle{empty}
\setlength{\topskip}{0pt}
'''
 s+='\n% '+name+' — PDF 逆向重建稿，非原始源码。\n\\begin{document}\n'
 for i in range(1,pc+1):
  if i>1 and not isflow:s+='\\newpage\n'
  s+=('\\SourcePage{%d}\n'%i if isflow else '')+'\\input{%s/p%02d.tex}\n'%(mode,i)
 s+='\\end{document}\n';return s

manifest=[]
for n,name in enumerate(paths,1):
 d=fitz.open(ROOT/name.split('/',1)[1]);sub=BASE/f'{n:02d}';sub.mkdir(exist_ok=True)
 for mode in ['layout','flow']:
  if (sub/mode).exists():shutil.rmtree(sub/mode)
  (sub/mode).mkdir(exist_ok=True)
 (sub/'原文件名.txt').write_text(name,encoding='utf8')
 for i,p in enumerate(d,1):
  ls=lines(p);ds=p.get_drawings();s='%% 原 PDF 第 %d 页。下列文字与图形均为可编辑 TeX。\n'%i+'\\noindent'+canvas(ls,ds,p.rect)+'\\par\n'
  (sub/'layout'/f'p{i:02d}.tex').write_text(s,encoding='utf8')
  out=['%% 原 PDF 第 %d 页；复杂图、表和分式用局部可编辑坐标块保留。'%i];nb=0;nl=0;pending=[];last_line=None
  def flush():
   global pending,last_line
   if pending:
    a=''
    for t in pending:
     if a.endswith(r'\)') and t.startswith(r'\('):a=a[:-2]+' '+t[2:]
     else:a+=(' ' if a and a[-1].isascii() and t and t[0].isascii() else '')+t
    head=bool(re.match(r'^\\textbf\{[一二三四五六七八九十]+、',a))
    out.append(('\\ExamHeading{' if head else '\\ExamParagraph{')+a.strip()+'}')
   pending=[];last_line=None
  for a,b,ll,dd in group_flow(ls,ds,p):
   ll=sorted(ll,key=lambda l:(max(l['spans'],key=lambda s:s['size'])['origin'][1],l['bbox'].x0))
   if safe_text(ll,dd):
    for l in ll:
     if last_line:
      dy=l['bbox'].y0-last_line['bbox'].y1
      nt=bool(re.match(r'^\s*(?:[一二三四五六七八九十]+、|\d+[、.]|[（(]\d+[）)]|考点[:：]|图\s*\d)',l['text']))
      # Continuation lines usually fill the previous line's available width, or end a split punctuation/formula.
      continuation=dy<10 and dy>-8 and not nt and (last_line['bbox'].x1>p.rect.width-100 or l['text'].lstrip().startswith(('，','。','；','、','）','}',')')))
      if not continuation:flush()
     pending.append(inline(l));last_line=l;nl+=1
   else:
    flush()
    if not ll and not dd:continue
    rect=merge_rect([l['bbox'] for l in ll]+[d['rect'] for d in dd]);rect+=(-1.5,-2,1.5,2)
    if rect.width<1 or rect.height<1:continue
    nb+=1;asset=f'block-{i:02d}-{nb:02d}.tex';(sub/'flow'/asset).write_text(canvas(ll,dd,rect),encoding='utf8')
    out.append('\\ExamBlock{\\resizebox{\\ifdim '+fmt(rect.width)+'bp>\\linewidth\\linewidth\\else '+fmt(rect.width)+'bp\\fi}{!}{\\input{flow/'+asset+'}}}')
  flush()
  (sub/'flow'/f'p{i:02d}.tex').write_text('\n'.join(out)+'\n',encoding='utf8')
 for mode in ['layout','flow']:(sub/(mode+'.tex')).write_text(mainfile(n,name,mode,len(d)),encoding='utf8')
 manifest.append({'id':f'{n:02d}','file':name.split('/',1)[1],'pages':len(d),'text_spans':sum(len(l['spans']) for p in d for l in lines(p)),'paths':sum(len(p.get_drawings()) for p in d)})
 print(n,len(d),name,flush=True)
(BASE/'manifest.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2),encoding='utf8')

# Relocate the independently editable documents, leaving existing original PDFs intact.
for x in expected:
    old=BASE/x['id']; dst=DEST/x['source_directory']; dst.mkdir(parents=True,exist_ok=True)
    for mode in ('flow','layout'):
        shutil.copytree(old/mode,dst/mode,dirs_exist_ok=True)
        (dst/(mode+'.tex')).write_text((old/(mode+'.tex')).read_text(encoding='utf8').replace('../exam-common.tex','../../exam-common.tex'),encoding='utf8')
shutil.copyfile(BASE/'exam-common.tex',DEST/'exam-common.tex')
shutil.copyfile(sys.argv[2],DEST/'manifest.json')
# Restore the six post-generation superscript corrections from the validated source pack.
for x in expected:
    if not x['file'].startswith('电路/'):
        continue
    for f in (DEST/x['source_directory']/'flow').glob('p*.tex'):
        t=f.read_text(encoding='utf8')
        t=t.replace(r'0\)⁺\(',r'0^{+}').replace(r'0\)⁻\(',r'0^{-}')
        t=t.replace(r'| _{0}\)⁺\(',r'| _{0}^{+}').replace(r'| _{0}\)⁺',r'| _{0}^{+}\)')
        f.write_text(t,encoding='utf8')
shutil.rmtree(BASE)
