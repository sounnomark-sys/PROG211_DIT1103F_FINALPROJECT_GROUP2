from PyQt6.QtWidgets import *
from PyQt6.QtCore import Qt, QRectF, QPropertyAnimation, QEasingCurve
import pyqtgraph as pg
from PyQt6.QtGui import QPainter, QColor, QPen, QFont

class Ring(QWidget):
    def __init__(self, values, colors, center):
        super().__init__(); self.values=values; self.colors=colors; self.center=center; self.setMinimumHeight(145)
    def paintEvent(self,event):
        p=QPainter(self); p.setRenderHint(QPainter.RenderHint.Antialiasing); d=min(self.width()-30,self.height()-24); r=QRectF((self.width()-d)/2,(self.height()-d)/2,d,d); p.setPen(QPen(QColor('#53616e'),12)); p.drawEllipse(r); total=sum(self.values); start=90*16
        if total:
            for v,c in zip(self.values,self.colors):
                span=round(v/total*5760); p.setPen(QPen(QColor(c),12)); p.drawArc(r,start,-span); start-=span
        p.setPen(QColor('#ffffff')); p.setFont(QFont('Segoe UI',22,QFont.Weight.Bold)); p.drawText(r,Qt.AlignmentFlag.AlignCenter,self.center)

def text(s,size=14,color='#ffffff',bold=False):
    w=QLabel(str(s)); w.setWordWrap(True); w.setStyleSheet(f'background:transparent;color:{color};font-size:{size}px;font-weight:{700 if bold else 400}'); return w

def panel(bg,border):
    w=QFrame(); w.setObjectName('analyticsPanel'); w.setStyleSheet(f'QFrame#analyticsPanel{{background:qlineargradient(x1:0,y1:0,x2:1,y2:1,stop:0 {bg},stop:1 #17232f);border:1px solid {border};border-radius:20px}}'); l=QVBoxLayout(w); l.setContentsMargins(18,16,18,16); l.setSpacing(10); return w,l

def trend(layout, items, color, title):
    layout.addWidget(text(title,18,bold=True))
    if not items:
        layout.addWidget(text('No data for this view.',14,'#aab8ca')); return
    plot=pg.PlotWidget(background='#17232f'); plot.setMinimumHeight(180); plot.showGrid(y=True,alpha=.18); plot.setMenuEnabled(False); plot.setMouseEnabled(x=False,y=False)
    axis=plot.getAxis('bottom'); axis.setTicks([[(i,str(k)[:18]) for i,(k,v) in enumerate(items)]]); axis.setTextPen('#c0c9da'); plot.getAxis('left').setTextPen('#c0c9da'); plot.setYRange(0,max(1,max(float(v) for k,v in items))*1.2,padding=0)
    xs=list(range(len(items))); ys=[float(v) for k,v in items]; plot.addItem(pg.BarGraphItem(x=xs,height=ys,width=.55,brush=pg.mkBrush(color),pen=pg.mkPen(None))); plot.setXRange(-.6,len(xs)-.4,padding=0)
    tip=QLabel('Hover over a bar to inspect its value'); tip.setStyleSheet('color:#b9c7d9;background:transparent;font-size:12px'); layout.addWidget(plot); layout.addWidget(tip)
    def hover(pos):
        if plot.sceneBoundingRect().contains(pos):
            x=plot.getPlotItem().vb.mapSceneToView(pos).x(); i=round(x)
            if 0<=i<len(items): tip.setText(f'{items[i][0]}: {items[i][1]}')
    plot.scene().sigMouseMoved.connect(hover)

def scroll_root(layout, color):
    scroll=QScrollArea(); scroll.setWidgetResizable(True); scroll.setFrameShape(QFrame.Shape.NoFrame); scroll.setStyleSheet(f'QScrollArea{{background:{color};border:0}}'); root=QWidget(); root.setStyleSheet(f'background:{color}'); scroll.setWidget(root); layout.addWidget(scroll,1); return root

def action(l,title,fn,color):
    b=QPushButton(title); b.setStyleSheet(f'background:{color};color:white;border:0;border-radius:9px;padding:11px;font-weight:600'); b.clicked.connect(fn); l.addWidget(b)

def metric(l,title,value,color):
    w,v=panel(color,color); v.addWidget(text(title,14)); v.addWidget(text(value,32,bold=True)); l.addWidget(w,1)

def bars(l,items,colors):
    maximum=max([v for _,v in items]+[1]);
    for i,(name,value) in enumerate(items):
        l.addWidget(text(f'{name}  |  {value}',13)); b=QProgressBar(); b.setRange(0,maximum); b.setValue(value); b.setTextVisible(False); b.setFixedHeight(9); b.setStyleSheet(f'QProgressBar{{background:#46515e;border:0;border-radius:4px}} QProgressBar::chunk{{background:{colors[i%len(colors)]};border-radius:4px}}'); l.addWidget(b)

def dashboard(self):
    from models import Lecturer
    lecturer=isinstance(self.user,Lecturer); self.active_page='Dashboard'; l=self.shell(); root=scroll_root(l,'#191a29'); outer=QVBoxLayout(root); outer.setContentsMargins(18,14,18,14); outer.addWidget(text('Hello, '+self.user.name,30,bold=True)); outer.addWidget(text('Your learning workspace  /  '+('Lecturer' if lecturer else 'Student'),14,'#b8b9d0')); row=QHBoxLayout(); outer.addLayout(row,1); left=QVBoxLayout(); right=QVBoxLayout(); row.addLayout(left,3); row.addLayout(right,2)
    rows=self.assignment_rows(); stats=self.db.query('SELECT count(*) AS total,avg(100.0*s.grade/a.points) AS average FROM submissions s JOIN assignments a ON a.id=s.assignment WHERE '+('a.owner=%s' if lecturer else 's.student=%s'),(self.user.id,))[0]; total=int(stats['total']); avg=stats['average']; courses=len({r['course'] for r in rows})
    w,v=panel('#37305e','#66589a'); v.addWidget(text('Build your next breakthrough.',23,bold=True)); v.addWidget(text('Explore assignments, practice code and track your progress.',14,'#e0d9ff')); action(v,'Create assignment' if lecturer else 'Open code editor',lambda:self.assignment_form(None) if lecturer else self.editor(None),'#7663c9'); left.addWidget(w)
    m=QHBoxLayout(); left.addLayout(m); metric(m,'Courses',courses,'#50468c'); metric(m,'Assignments',len(rows),'#245b83'); m=QHBoxLayout(); left.addLayout(m); metric(m,'Submissions',total,'#75477e'); metric(m,'Average grade',f'{avg:.0f}%' if avg is not None else 'N/A','#276d65')
    w,v=panel('#27293b','#41435a'); v.addWidget(text('Quick access',19,bold=True)); action(v,'Browse courses',self.courses,'#50468c'); action(v,'View assignments',self.assignments_page,'#50468c'); left.addWidget(w); w,v=panel('#27293b','#41435a'); v.addWidget(text('Latest assignments',19,bold=True));
    for r in rows[:5]: v.addWidget(text(str(r['title'])+'  |  '+str(r['due_date'] or 'No deadline'),13,'#d5d9ec'))
    if not rows: v.addWidget(text('No assignments yet.',13,'#b8b9d0'))
    left.addWidget(w); left.addStretch()
    w,v=panel('#27293b','#41435a'); v.addWidget(text('Assignment activity',19,bold=True)); counts={};
    for r in rows: counts[r['course']]=counts.get(r['course'],0)+1
    trend(v,list(counts.items())[:6],'#a996ff','Assignments by course');
    if not counts:v.addWidget(text('No assignments yet.',14,'#b8b9d0'))
    right.addWidget(w); w,v=panel('#27293b','#41435a'); v.addWidget(text('Average grade',19,bold=True)); score=max(0,min(100,float(avg))) if avg is not None else 0; v.addWidget(Ring([score,100-score] if avg is not None else [],['#a996ff','#46515e'],f'{avg:.0f}%' if avg is not None else 'N/A')); action(v,'View gradebook',self.reviews,'#50468c'); right.addWidget(w); right.addStretch()
