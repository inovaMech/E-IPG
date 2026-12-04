import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, FancyArrowPatch
plt.rcParams['font.family']=['Liberation Sans','DejaVu Sans']
plt.rcParams['mathtext.fontset']='custom'; plt.rcParams['mathtext.rm']='Liberation Sans'; plt.rcParams['mathtext.it']='Liberation Sans:italic'
W,H=7.0,5.55
fig=plt.figure(figsize=(W,H),dpi=300); ax=fig.add_axes([0,0,1,1]); ax.set_xlim(0,100); ax.set_ylim(0.4,81.4); ax.axis('off')
def box(x,y,w,h,txt='',dashed=False,fc=None,lw=0.8,fs=7.2,bold=False,ls=None,ec='black',va='center'):
    fc=fc or ('#f2f2f2' if dashed else 'white')
    ax.add_patch(Rectangle((x,y),w,h,fc=fc,ec=ec,lw=lw,ls=('--' if dashed else '-') if ls is None else ls))
    if txt: ax.text(x+w/2,y+h/2,txt,ha='center',va='center',fontsize=fs,fontweight='bold' if bold else 'normal',linespacing=1.15)
def dbox(x,y,w,h,txt,**k):
    box(x,y,w,h,txt,lw=2.2,**k)
def arrow(x0,y0,x1,y1,both=False,lw=0.8):
    ax.add_patch(FancyArrowPatch((x0,y0),(x1,y1),arrowstyle='<|-|>' if both else '-|>',mutation_scale=6,lw=lw,color='black',shrinkA=0,shrinkB=0))
LH=14.4; GAP=3.9; X0=1; XW=78; BAND=13.5
top=80.4
layers=[('Governança',[('Decisões\n(DEC)',0),('Controle de\nmudanças\ncontratuais\n(CPN, Figura 5)',2),('Conformidade\ntemporal\n(CPN, Figura 5)',2),('Replanejamento',1)],'Referência: PMBOK 8 (domínios de desempenho)'),
        ('Modelo\ndigital (BIM)',[('Projeto\n(BIM)',1),('Cronograma\n(CPM em CPN)\n(Figura 4)',2),('Custo',1),('Entregas',0),('Necessidades,\nrequisitos e\ncritérios de\nverificação',2)],None),
        ('Inteligência\nde processos',[('$\\mathit{Log}$ de\neventos',0),('Descoberta\nda CPN\n(Figura 6)',2),('CPN\nhierárquica\n(3 módulos)',2),('Verificação\n(espaço de\nestados)',2),('Desvios',0)],None),
        ('Inteligência\npreditiva',[('Previsão\nde riscos',1),('Análise\npreditiva',1),('Padrões\n(aprendizado\nde máquina)',3),('Recomendações',1)],None)]
ys=[]
for i,(name,items,sub) in enumerate(layers):
    y=top-LH-i*(LH+GAP); ys.append(y)
    ax.add_patch(Rectangle((X0,y),XW,LH,fc='white',ec='black',lw=0.9))
    ax.add_patch(Rectangle((X0,y),BAND,LH,fc='#e9e9e9',ec='black',lw=0.9))
    ax.text(X0+BAND/2,y+LH/2,name,ha='center',va='center',fontsize=7.8,fontweight='bold',linespacing=1.2)
    n=len(items); ix0=X0+BAND+1.5; avail=XW-BAND-3; gp=2.2 if n>=5 else 3.2
    iw=(avail-gp*(n-1))/n; ih=8.8; iy=y+(LH-ih)/2-(1.0 if sub else 0)
    for k,(t,d) in enumerate(items):
        ix=ix0+k*(iw+gp)
        if d==3: box(ix,iy,iw,ih,t,ls=(0,(1,1.6)),fc='white',lw=1.0,fs=7.0)
        else: (dbox if d==2 else box)(ix,iy,iw,ih,t,dashed=(d==1),fs=7.0)
        if k<n-1 and i in (2,3):
            arrow(ix+iw,iy+ih/2,ix+iw+gp,iy+ih/2,lw=0.7)
        if i==1 and k==3:
            arrow(ix+iw,iy+ih/2,ix+iw+gp,iy+ih/2,both=True,lw=0.7)
    if sub: ax.text(X0+BAND+XW-BAND-1.5,y+LH-1.2,sub,ha='right',va='top',fontsize=6.2,style='italic')
# interlayer flows
fl=[('Informações consolidadas\ne análises','Diretrizes, decisões\ne controle'),
    ('Evidências de execução\ne conformidade','Dados do modelo, linhas\nde base e requisitos'),
    ('Recomendações preditivas','Dados de execução,\ndesempenho e desvios')]
for i,(up,dn) in enumerate(fl):
    ytop=ys[i]; ybot=ys[i+1]+LH
    xm1=X0+XW*0.42; xm2=X0+XW*0.50
    arrow(xm1,ybot+0.15,xm1,ytop-0.15); arrow(xm2,ytop-0.15,xm2,ybot+0.15)
    ax.text(xm1-1.2,(ytop+ybot)/2,up,ha='right',va='center',fontsize=6.4,linespacing=1.1)
    ax.text(xm2+1.2,(ytop+ybot)/2,dn,ha='left',va='center',fontsize=6.4,linespacing=1.1)
# SE/MBSE vertical
bx=81.5; bw=17.5; by=ys[3]; bh=ys[0]+LH-ys[3]
ax.add_patch(Rectangle((bx,by),bw,bh,fc='#f6f6f6',ec='black',lw=0.9))
ax.text(bx+bw/2,by+bh-2.0,'SE e MBSE',ha='center',va='top',fontsize=8.2,fontweight='bold')
ax.text(bx+bw/2,by+bh-5.6,'(transversais às\nquatro camadas)',ha='center',va='top',fontsize=6.4,style='italic',linespacing=1.15)
dbox(bx+1.2,by+bh*0.45,bw-2.4,bh*0.30,'Modelo de\nrastreabilidade\n(Figura 3):\nNEC, REQ, VER,\nETI, ATV, EV,\nEVD, DEC',fs=6.8)
dbox(bx+1.2,by+bh*0.10,bw-2.4,bh*0.30,'CPN hierárquica\n(Figura 2):\nesquemas de cor,\nguardas e tempo',fs=6.8)
for y in ys: arrow(X0+XW,y+LH/2,bx,y+LH/2,both=True,lw=0.9)
# legend (2 x 2)
ly=4.2
box(1,ly+0.6,3.2,2.3,lw=0.8); ax.text(5.2,ly+1.75,'Instanciado e analisado neste artigo',va='center',fontsize=6.6)
box(50,ly+0.6,3.2,2.3,dashed=True,lw=0.8); ax.text(54.2,ly+1.75,'Previsto na arquitetura; não instanciado neste artigo',va='center',fontsize=6.6)
box(1,0.9,3.2,2.3,ls=(0,(1,1.6)),fc='white',lw=1.0); ax.text(5.2,2.05,'Instanciado de forma limitada (árvore de decisão)',va='center',fontsize=6.6)
box(50,0.9,3.2,2.3,lw=2.2); ax.text(54.2,2.05,'Acréscimo do E-IPG ao IPG',va='center',fontsize=6.6)
fig.savefig('./eipg_arquitetura.png',dpi=300)
