from PyQt6.QtWidgets import *
from PyQt6.QtCore import Qt, QRect, QSize
from PyQt6.QtGui import QPainter, QColor, QFont, QPen, QPolygonF, QPixmap, QIcon
from PyQt6.QtCore import QPointF
from redesign import Design, Highlight
from otp import verify_email

class Illustration(QWidget):
    def paintEvent(self,event):
        p=QPainter(self); p.setRenderHint(QPainter.RenderHint.Antialiasing); p.scale(self.width()/400,self.height()/250)
        p.setPen(Qt.PenStyle.NoPen); p.setBrush(QColor('#e7eee0')); p.drawRoundedRect(90,25,230,145,12,12); p.setBrush(QColor('#10251e')); p.drawRoundedRect(99,34,212,126,7,7)
        p.setPen(QColor('#b8f45a')); p.setFont(QFont('Consolas',38,QFont.Weight.Bold)); p.drawText(QRect(99,34,212,126),Qt.AlignmentFlag.AlignCenter,'</>'); p.setPen(Qt.PenStyle.NoPen); p.setBrush(QColor('#c6d5c6')); p.drawPolygon(QPolygonF([QPointF(90,170),QPointF(320,170),QPointF(360,193),QPointF(52,193)]));
        for y,c in [(195,'#b8f45a'),(176,'#f7f8f4'),(157,'#82b83c')]:
            p.setBrush(QColor(c)); p.drawRoundedRect(15,y,105,18,4,4)
        p.setBrush(QColor('#62951c')); p.drawRoundedRect(335,166,42,40,5,5); p.setPen(QPen(QColor('#b8f45a'),3)); p.drawLine(356,170,356,78); p.setPen(Qt.PenStyle.NoPen); p.setBrush(QColor('#b8f45a'))
        for x,y in [(332,90),(356,70),(331,125),(356,108)]: p.drawEllipse(x,y,26,17)

class Gutter(QWidget):
    def __init__(self,editor): super().__init__(editor); self.editor=editor
    def paintEvent(self,event):
        e=self.editor; p=QPainter(self); p.fillRect(event.rect(),QColor('#20262a')); p.setPen(QColor('#91a6a1')); p.setFont(e.font()); block=e.firstVisibleBlock(); n=block.blockNumber(); top=round(e.blockBoundingGeometry(block).translated(e.contentOffset()).top())
        while block.isValid() and top<self.height():
            h=round(e.blockBoundingRect(block).height()); p.drawText(0,top,42,h,Qt.AlignmentFlag.AlignRight,str(n+1)); top+=h; n+=1; block=block.next()
class CodeEditor(QPlainTextEdit):
    def __init__(self,text=''):
        super().__init__(text); self.setObjectName('editor'); self.gutter=Gutter(self); self.setViewportMargins(48,0,0,0); self.updateRequest.connect(lambda *_:self.gutter.update()); self.blockCountChanged.connect(lambda *_:self.gutter.update()); self.highlighter=Highlight(self.document()); self.setLineWrapMode(QPlainTextEdit.LineWrapMode.NoWrap)
    def resizeEvent(self,event):
        super().resizeEvent(event); r=self.contentsRect(); self.gutter.setGeometry(r.left(),r.top(),46,r.height())

class ReferenceDesign(Design):
    def logo(self,l):
        row=QHBoxLayout(); mark=QLabel('CC'); mark.setFixedSize(34,34); mark.setAlignment(Qt.AlignmentFlag.AlignCenter); mark.setStyleSheet('background:#b8f45a;color:#10251e;border-radius:9px;font-size:18px;font-weight:800'); row.addWidget(mark); self.heading(row,'CodeCampus',21); row.addStretch(); l.addLayout(row)
    def auth(self,register):
        from models import User,Student,Lecturer
        l=self.page(); l.setContentsMargins(0,0,0,0); body=QHBoxLayout(); body.setSpacing(0); l.addLayout(body); brand=QFrame(); brand.setObjectName('brand'); body.addWidget(brand,46); b=QVBoxLayout(brand); b.setContentsMargins(44,36,44,36); self.logo(b); b.addStretch(); art=Illustration(); art.setMinimumHeight(260); art.setStyleSheet('background:transparent'); b.addWidget(art); slogan=self.heading(b,'Code. Learn. Submit. Improve.',26); slogan.setAlignment(Qt.AlignmentFlag.AlignCenter); b.addStretch(); right=QVBoxLayout(); body.addLayout(right,54); right.addStretch(); form=QFrame(); form.setFixedWidth(440); f=QVBoxLayout(form); f.setSpacing(10); right.addWidget(form,0,Qt.AlignmentFlag.AlignHCenter); h=self.heading(f,'Create your account' if register else 'Welcome back',34); h.setAlignment(Qt.AlignmentFlag.AlignCenter); h=self.label(f,'Join CodeCampus' if register else 'Login to your CodeCampus account'); h.setAlignment(Qt.AlignmentFlag.AlignCenter); tabs=QHBoxLayout(); f.addLayout(tabs); group=QButtonGroup(form); group.setExclusive(True)
        for i,t in enumerate(['Student','Lecturer']):
            btn=QPushButton(t); btn.setCheckable(True); btn.setObjectName('roleTab'); group.addButton(btn,i); tabs.addWidget(btn); btn.setChecked(i==0)
        fields={}
        for key in (['name','university','email','password'] if register else ['email','password']):
            self.label(f,key.title()); e=QLineEdit(); e.setMinimumHeight(42); fields[key]=e; f.addWidget(e)
            if key=='password': e.setEchoMode(QLineEdit.EchoMode.Password)
        show=QCheckBox('Show password'); show.toggled.connect(lambda checked:fields['password'].setEchoMode(QLineEdit.EchoMode.Normal if checked else QLineEdit.EchoMode.Password)); f.addWidget(show)
        def submit():
            try:
                d={k:v.text() for k,v in fields.items()}; email=d['email'].strip().lower(); role=['student','lecturer'][group.checkedId()]
                if register:
                    if not all(v.strip() for v in d.values()) or '@' not in email or len(d['password'])<8: raise ValueError('Complete all fields; password needs 8 characters.')
                    if not verify_email(self,email): return
                    self.db.query('INSERT INTO users(name,email,password,role,university) VALUES(%s,%s,%s,%s,%s)',(d['name'].strip(),email,User.hash_password(d['password']),role,d['university'].strip())); self.auth(False); return
                rows=self.db.query('SELECT * FROM users WHERE email=%s AND role=%s',(email,role))
                if not rows or not User.verify(d['password'],rows[0]['password']): raise ValueError('Invalid credentials')
                if not verify_email(self,email): return
                self.user=(Student if role=='student' else Lecturer).from_row(rows[0]); self.dashboard()
            except Exception as e: self.error(e)
        self.button(f,'Create account' if register else 'Login',submit); self.button(f,'Already registered? Login' if register else 'Register here',lambda:self.auth(not register)).setObjectName('outline'); self.button(f,'Back to home',self.home).setObjectName('outline'); right.addStretch()

    def shell(self):
        from models import Student
        l=self.page(); l.setContentsMargins(0,0,0,0); body=QHBoxLayout(); body.setSpacing(0); l.addLayout(body,1)
        side=QFrame(); side.setObjectName('side'); side.setFixedWidth(210); side.setStyleSheet("QFrame#side{background:#202133} QFrame#side QLabel{color:white} QFrame#side QPushButton{background:transparent;color:#e2e0f4;text-align:left} QFrame#side QPushButton:hover{background:#50468c}"); body.addWidget(side); s=QVBoxLayout(side); s.setContentsMargins(14,18,14,18); s.setSpacing(4); self.logo(s); s.addSpacing(14)
        student=isinstance(self.user,Student)
        items=[('⌂   Dashboard',self.dashboard),('▤   My Courses' if student else '▤   Courses',self.courses),('▣   Assignments',self.assignments_page)]
        if student: items.append(('‹/›   Code Editor',lambda:self.editor(None)))
        items.extend([('▧   My Submissions' if student else '▧   Submissions',self.reviews),('▥   Grades' if student else '▥   Gradebook',self.reviews),('○   Profile',self.profile)])
        for name,fn in items:
            btn=self.button(s,name,fn); btn.setFixedHeight(40); btn.setIcon(nav_icon(name.split("   ")[0], "#ffffff")); btn.setText(name.split("   ")[-1]); btn.setIconSize(QSize(20,20))
            if getattr(self,'active_page','Dashboard')==name.split('   ')[-1]:btn.setStyleSheet('background:#6554ad;color:white;text-align:left')
        s.addStretch(); logout=self.button(s,'Logout',self.home); logout.setIcon(nav_icon('←','#ffffff')); logout.setFixedHeight(40); main=QVBoxLayout(); main.setContentsMargins(28,24,28,24); main.setSpacing(15); body.addLayout(main,1); return main

    def profile(self):
        self.active_page='Profile'; l=self.shell(); self.heading(l,'Profile',32); self.label(l,self.user.name,22); self.label(l,self.user.university); l.addStretch()

    def courses(self):
        self.active_page='Courses'; l=self.shell(); self.heading(l,'Courses',32); self.label(l,'Course groups available at your university'); self.course_list(l); l.addStretch()

    def course_list(self,l):
        rows=self.db.query('SELECT course,count(*) AS total FROM assignments WHERE university=%s GROUP BY course ORDER BY course',(self.user.university,))
        for r in rows:
            card=QFrame(); card.setObjectName('card'); h=QHBoxLayout(card); self.heading(h,'▤',22); v=QVBoxLayout(); h.addLayout(v,1); self.heading(v,r['course'],17); self.label(v,str(r['total'])+' assignments'); self.button(h,'Open',lambda _,c=r['course']:self.assignments_page(c)).setObjectName('lime'); l.addWidget(card)
        if not rows:self.empty_panel(l,'▤','No courses yet','Courses appear when your lecturer publishes an assignment.', 'Open practice editor' if hasattr(self.user,'id') and self.user.__class__.__name__=='Student' else None, lambda:self.editor(None))

    def empty_panel(self,l,icon,title,detail,action=None,callback=None):
        box=QFrame(); box.setStyleSheet('QFrame{background:#f7f8f4;border-radius:10px}'); v=QVBoxLayout(box); v.setContentsMargins(16,16,16,16); v.setSpacing(8)
        image=QLabel(); image.setPixmap(nav_icon(icon,'#62951c').pixmap(36,36)); image.setAlignment(Qt.AlignmentFlag.AlignCenter); v.addWidget(image)
        self.heading(v,title,17).setAlignment(Qt.AlignmentFlag.AlignCenter); label=self.label(v,detail,13); label.setWordWrap(True); label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        if action:self.button(v,action,callback).setObjectName('lime')
        l.addWidget(box)

    def assignment_rows(self):
        from models import Lecturer
        return self.db.query('SELECT * FROM assignments WHERE '+('owner=%s' if isinstance(self.user,Lecturer) else 'university=%s')+' ORDER BY id DESC',(self.user.id if isinstance(self.user,Lecturer) else self.user.university,))

    def assignment_list(self,l,rows):
        from models import Lecturer
        for r in rows:
            c=QFrame(); c.setObjectName('card'); h=QHBoxLayout(c); self.heading(h,'▧',22); v=QVBoxLayout(); h.addLayout(v,1); self.heading(v,r['title'],17); self.label(v,'Due: '+str(r['due_date'] or 'Not set')+' · '+str(r['points'])+' marks',13)
            if isinstance(self.user,Lecturer):
                self.button(h,'Edit',lambda _,r=r:self.assignment_form(r)).setObjectName('outline'); self.button(h,'Delete',lambda _,r=r:self.delete(r)).setObjectName('outline')
            else:self.button(h,'Open',lambda _,r=r:self.editor(r)).setObjectName('lime')
            l.addWidget(c)
        if not rows:self.empty_panel(l,'▣','No assignments yet','New assignments will appear here when published.')

    def assignments_page(self,course=None):
        from models import Lecturer
        self.active_page='Assignments'; l=self.shell(); self.heading(l,course or 'Assignments',32); rows=self.assignment_rows(); scroll=QScrollArea(); scroll.setWidgetResizable(True); w=QWidget(); v=QVBoxLayout(w); self.assignment_list(v,[r for r in rows if not course or r['course']==course]); v.addStretch(); scroll.setWidget(w); l.addWidget(scroll,1)
        if isinstance(self.user,Lecturer):self.button(l,'+  Create Assignment',lambda:self.assignment_form(None))

    def dashboard(self):
        from modern_dashboard import dashboard
        dashboard(self)

    def home(self):
        l=self.page(); l.setContentsMargins(32,18,32,24); l.setSpacing(18)
        nav=QHBoxLayout(); l.addLayout(nav); brand=QVBoxLayout(); nav.addLayout(brand); self.logo(brand); nav.addStretch()
        for text,fn in [('Home',self.home),('Courses',lambda:QMessageBox.information(self,'Courses','Sign in to view university courses.')),('About',lambda:QMessageBox.information(self,'CodeCampus','A focused coding classroom for university students.'))]:
            b=self.button(nav,text,fn); b.setStyleSheet('background:transparent;color:#153f32;padding:8px 12px')
        nav.addStretch(); self.button(nav,'Login',lambda:self.auth(False)).setObjectName('outline'); self.button(nav,'Register',lambda:self.auth(True))
        hero=Hero(); l.addWidget(hero,1); body=QHBoxLayout(hero); body.setContentsMargins(24,24,24,24); body.setSpacing(24)
        left=QVBoxLayout(); left.setSpacing(10); body.addLayout(left,1); left.addStretch(); self.heading(left,'BUILT FOR UNIVERSITY LEARNING',15); self.heading(left,'Learn code.\nSolve real problems.',40); self.heading(left,'Get better feedback.',40).setStyleSheet('font-size:40px;font-weight:700;color:#62951c'); self.label(left,'A focused coding classroom for\nuniversity students.',19); b=self.button(left,'Start learning today  →',lambda:self.auth(True)); b.setMaximumWidth(280); left.addStretch()
        right=QFrame(); right.setStyleSheet('QFrame{background:#14191d;border-radius:14px} QLabel{color:white;background:transparent}'); right.setMaximumHeight(360); body.addWidget(right,1,Qt.AlignmentFlag.AlignVCenter); r=QVBoxLayout(right); r.setContentsMargins(18,12,18,12); header=QHBoxLayout(); r.addLayout(header)
        for color in ['#ff786b','#ffd35a','#75d04a']:
            dot=QLabel(); dot.setFixedSize(10,10); dot.setStyleSheet(f'background:{color};border-radius:5px'); header.addWidget(dot)
        self.heading(header,'student_solution.py',15); header.addStretch(); e=CodeEditor('def calculate_average(scores):\n    return sum(scores) / len(scores)\n\nresults = [72, 88, 91]\nprint(calculate_average(results))'); e.setReadOnly(True); r.addWidget(e,1); footer=QHBoxLayout(); r.addLayout(footer); self.label(footer,'●  FOCUS MODE ACTIVE',12).setStyleSheet('color:#b8f45a'); footer.addStretch(); self.button(footer,'Submit solution',lambda:self.auth(False)).setObjectName('lime')

class Hero(QWidget):
    def paintEvent(self,event):
        p=QPainter(self); p.setRenderHint(QPainter.RenderHint.Antialiasing); p.fillRect(self.rect(),QColor('#f7f8f4')); p.setPen(Qt.PenStyle.NoPen); w=self.width(); h=self.height()
        for color,x,y in [('#62951c',.60,.12),('#8bc73b',.67,.27),('#d2f69a',.75,.42)]:
            p.setBrush(QColor(color)); p.drawEllipse(QRect(int(w*x),int(h*y),int(w*.85),int(h*1.5)))


def nav_icon(kind,color):
    pix=QPixmap(32,32); pix.fill(Qt.GlobalColor.transparent); p=QPainter(pix); p.setRenderHint(QPainter.RenderHint.Antialiasing); p.setPen(QPen(QColor(color),2.3,Qt.PenStyle.SolidLine,Qt.PenCapStyle.RoundCap,Qt.PenJoinStyle.RoundJoin))
    def line(*pts): p.drawPolyline(QPolygonF([QPointF(x,y) for x,y in pts]))
    if kind=='⌂': line((4,15),(16,4),(28,15)); line((8,13),(8,28),(14,28),(14,20),(20,20),(20,28),(25,28),(25,13))
    elif kind=='▤':
        p.drawRoundedRect(4,6,12,21,2,2); p.drawRoundedRect(16,6,12,21,2,2); line((8,11),(12,11)); line((20,11),(24,11))
    elif kind in ('▣','▧'):
        p.drawRoundedRect(7,5,18,24,3,3); p.drawRoundedRect(12,3,8,5,2,2); line((11,14),(21,14)); line((11,20),(21,20))
    elif kind=='↑': line((16,22),(16,4),(9,11)); line((16,4),(23,11)); line((5,20),(5,28),(27,28),(27,20))
    elif kind=='▥':
        line((4,4),(4,28),(29,28)); line((9,24),(9,19)); line((16,24),(16,14)); line((23,24),(23,9)); line((8,15),(15,8),(20,11),(28,4))
    elif kind=='‹/›': line((11,8),(4,16),(11,24)); line((21,8),(28,16),(21,24)); line((18,5),(14,27))
    elif kind=='←': line((14,5),(26,5),(26,27),(14,27)); line((18,16),(4,16),(10,10)); line((4,16),(10,22))
    else: p.drawEllipse(11,4,10,10); p.drawRoundedRect(6,18,20,11,5,5)
    p.end(); return QIcon(pix)
