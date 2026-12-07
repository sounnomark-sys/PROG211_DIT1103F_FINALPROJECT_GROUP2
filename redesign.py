from PyQt6.QtWidgets import *
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QFont, QSyntaxHighlighter, QTextCharFormat, QColor
import re

STYLE='''QWidget{background:#f7f8f4;color:#10251e;font-family:Segoe UI;font-size:15px} QLabel{background:transparent} QPushButton{background:#153f32;color:white;border:0;border-radius:7px;padding:12px 20px;font-weight:600} QPushButton:hover{background:#286047} QPushButton#lime{background:#b8f45a;color:#10251e} QPushButton#outline{background:white;color:#153f32;border:1px solid #153f32} QLineEdit,QComboBox,QSpinBox,QPlainTextEdit,QTableWidget{background:white;border:1px solid #dce3d9;border-radius:7px;padding:9px} QFrame#side,QFrame#brand{background:#073b2b;border-radius:0} QFrame#side QLabel,QFrame#brand QLabel{color:white} QFrame#side QPushButton{background:transparent;text-align:left;color:white} QFrame#side QPushButton:hover{background:#62951c} QFrame#card{background:white;border:1px solid #e1e8dd;border-radius:12px} QPlainTextEdit#editor{background:#14191d;color:#e4efe6;font-family:Consolas;font-size:16px;border:0} QHeaderView::section{background:#edf1e9;padding:10px;border:0;font-weight:bold}'''
class Highlight(QSyntaxHighlighter):
    def highlightBlock(self,text):
        for pattern,color in [(r'\b(class|def|return|import|from|if|else|for|in|while|print)\b','#ffb76b'),(r'"[^"\n]*"|\'[^\'\n]*\'','#b8f45a'),(r'\b\d+\b','#8ad9ff'),(r'#.*','#84998e')]:
            fmt=QTextCharFormat();fmt.setForeground(QColor(color))
            for m in re.finditer(pattern,text):self.setFormat(m.start(),len(m.group()),fmt)
class Design:
    def heading(self,l,t,size=28):
        w=QLabel(t);w.setWordWrap(True);w.setStyleSheet(f'font-size:{size}px;font-weight:700;');l.addWidget(w);return w
    def label(self,l,t,size=14):
        w=QLabel(t);w.setWordWrap(True);w.setStyleSheet(f'font-size:{size}px;');l.addWidget(w);return w
    def logo(self,l):
        self.heading(l,'CC   CodeCampus',24)
    def home(self):
        l=self.page(); nav=QHBoxLayout();l.addLayout(nav);self.logo(nav);nav.addStretch();self.button(nav,'Home',self.home).setObjectName('outline');self.button(nav,'Login',lambda:self.auth(False)).setObjectName('outline');self.button(nav,'Register',lambda:self.auth(True));l.addStretch();body=QHBoxLayout();body.setSpacing(40);l.addLayout(body);left=QVBoxLayout();body.addLayout(left,1);self.heading(left,'BUILT FOR UNIVERSITY LEARNING',15);self.heading(left,'Learn code.\nSolve real problems.',46);self.heading(left,'Get better feedback.',44).setStyleSheet('font-size:44px;font-weight:700;color:#62951c');self.label(left,'A focused coding classroom for university students.',20);self.button(left,'Start learning today  →',lambda:self.auth(True));right=QFrame();right.setObjectName('card');body.addWidget(right,1);r=QVBoxLayout(right);self.heading(r,'●  ●  ●     student_solution.py',18);e=QPlainTextEdit('def calculate_average(scores):\n    return sum(scores) / len(scores)\n\nresults = [72, 88, 91]\nprint(calculate_average(results))');e.setObjectName('editor');e.setReadOnly(True);e.setMinimumHeight(230);e.highlighter=Highlight(e.document());r.addWidget(e);self.button(r,'Submit solution',lambda:self.auth(False)).setObjectName('lime');l.addStretch()
    def auth(self,register):
        from models import User,Student,Lecturer
        l=self.page();body=QHBoxLayout();l.addLayout(body,1);brand=QFrame();brand.setObjectName('brand');body.addWidget(brand,1);b=QVBoxLayout(brand);b.setContentsMargins(40,40,40,40);self.logo(b);b.addStretch();x=self.heading(b,'</>',100);x.setAlignment(Qt.AlignmentFlag.AlignCenter);x.setStyleSheet('color:#b8f45a;font-size:100px;font-weight:bold');self.heading(b,'Code. Learn. Submit. Improve.',27);b.addStretch();right=QVBoxLayout();body.addLayout(right,1);right.addStretch();form=QFrame();form.setMaximumWidth(460);f=QVBoxLayout(form);f.setSpacing(12);right.addWidget(form,0,Qt.AlignmentFlag.AlignHCenter);self.heading(f,'Create your account' if register else 'Welcome back',32);self.label(f,'Join CodeCampus' if register else 'Login to your CodeCampus account');role=QComboBox();role.addItems(['student','lecturer']);f.addWidget(role);fields={}
        for key in (['name','university','email','password'] if register else ['email','password']):
            self.label(f,key.title());e=QLineEdit();fields[key]=e;f.addWidget(e)
            if key=='password':e.setEchoMode(QLineEdit.EchoMode.Password)
        def submit():
            try:
                d={k:v.text().strip() for k,v in fields.items()};email=d['email'].lower()
                if register:
                    if not all(d.values()) or '@' not in email or len(d['password'])<8:raise ValueError('Complete all fields; password needs 8 characters.')
                    self.db.query('INSERT INTO users(name,email,password,role,university) VALUES(%s,%s,%s,%s,%s)',(d['name'],email,User.hash_password(d['password']),role.currentText(),d['university']));self.auth(False);return
                rows=self.db.query('SELECT * FROM users WHERE email=%s AND role=%s',(email,role.currentText()))
                if not rows or not User.verify(d['password'],rows[0]['password']):raise ValueError('Invalid credentials')
                r=rows[0];self.user=(Student if r['role']=='student' else Lecturer).from_row(r);self.dashboard()
            except Exception as e:self.error(e)
        self.button(f,'Create account' if register else 'Login',submit);self.button(f,'Already registered? Login' if register else 'Register here',lambda:self.auth(not register)).setObjectName('outline');self.button(f,'Back to home',self.home).setObjectName('outline');right.addStretch()
    def shell(self):
        from models import Student
        l=self.page();l.setContentsMargins(0,0,0,0);body=QHBoxLayout();body.setSpacing(0);l.addLayout(body,1);side=QFrame();side.setObjectName('side');side.setFixedWidth(220);body.addWidget(side);s=QVBoxLayout(side);s.setContentsMargins(16,24,16,24);self.logo(s);s.addSpacing(25);self.button(s,'⌂   Dashboard',self.dashboard);self.button(s,'▤   Assignments',self.dashboard)
        if isinstance(self.user,Student):self.button(s,'</>   Code editor',lambda:self.editor(None))
        else:self.button(s,'＋   Create assignment',lambda:self.assignment_form(None))
        self.button(s,'▣   Submissions / Grades',self.reviews);s.addStretch();self.label(s,self.user.name);self.button(s,'←   Logout',self.home);main=QVBoxLayout();main.setContentsMargins(26,24,26,24);body.addLayout(main,1);return main
    def dashboard(self):
        from models import Lecturer
        lecturer=isinstance(self.user,Lecturer);l=self.shell();self.heading(l,'Lecturer Dashboard' if lecturer else 'Student Dashboard',32);self.label(l,'Welcome, '+self.user.name,17);rows=self.db.query('SELECT * FROM assignments WHERE '+('owner=%s' if lecturer else 'university=%s')+' ORDER BY id DESC',(self.user.id if lecturer else self.user.university,));stats=self.db.query('SELECT count(*) AS total,avg(100.0*s.grade/a.points) AS average FROM submissions s JOIN assignments a ON a.id=s.assignment WHERE '+('a.owner=%s' if lecturer else 's.student=%s'),(self.user.id,))[0];bar=QHBoxLayout();l.addLayout(bar)
        for title,value,color in [('Assignments',len(rows),'#eaf4df'),('Submissions',stats['total'],'#f0eafa'),('Average grade',f"{stats['average']:.0f}%" if stats['average'] is not None else '—','#e1f3ed')]:
            c=QFrame();c.setStyleSheet(f'QFrame{{background:{color};border-radius:12px}}');v=QVBoxLayout(c);self.heading(v,str(value),32);self.label(v,title);bar.addWidget(c)
        self.heading(l,'Recent assignments',23);scroll=QScrollArea();scroll.setWidgetResizable(True);content=QWidget();cards=QVBoxLayout(content);scroll.setWidget(content);l.addWidget(scroll,1)
        for r in rows:
            c=QFrame();c.setObjectName('card');v=QVBoxLayout(c);cards.addWidget(c);self.heading(v,r['title'],20);self.label(v,r['instructions']);self.label(v,str(r['points'])+' points');actions=QHBoxLayout();v.addLayout(actions)
            if lecturer:self.button(actions,'Edit',lambda _,r=r:self.assignment_form(r));self.button(actions,'Delete',lambda _,r=r:self.delete(r)).setObjectName('outline')
            else:self.button(actions,'Open',lambda _,r=r:self.editor(r)).setObjectName('lime')
        if not rows:self.label(cards,'No assignments yet.')
        cards.addStretch();self.button(l,'Create assignment' if lecturer else 'Open practice editor',lambda:self.assignment_form(None) if lecturer else self.editor(None)).setObjectName('lime')
