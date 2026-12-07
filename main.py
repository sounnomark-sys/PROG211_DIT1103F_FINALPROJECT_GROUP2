import sys
from PyQt6.QtWidgets import *
from PyQt6.QtCore import Qt, QProcess, QTimer
from PyQt6.QtGui import QFont
from database import Database
from models import User, Student, Lecturer, Assignment, Catalog
STYLE='''QWidget{background:#f4f6f1;color:#17231d;font-family:Arial;font-size:14px} QLabel{background:transparent} QPushButton{background:#153f32;color:white;border:0;border-radius:8px;padding:11px;font-weight:bold} QPushButton:hover{background:#285747} QLineEdit,QComboBox,QSpinBox,QPlainTextEdit,QTableWidget{background:white;border:1px solid #dce3d9;border-radius:8px;padding:8px} QFrame#side{background:#edf1e9} QFrame#card{background:white;border:1px solid #dce3d9;border-radius:12px} QPlainTextEdit#editor{background:#10251e;color:#e4efe6;font-family:monospace;font-size:15px}'''
from redesign import Design, Highlight, STYLE
from upgrade import ReferenceDesign, CodeEditor
STYLE += "QPushButton#roleTab{background:#e7ebe6;color:#153f32} QPushButton#roleTab:checked{background:#073b2b;color:white}"
class Window(ReferenceDesign, QMainWindow):
    def __init__(self,db):
        super().__init__(); self.db=db; self.resize(1280,760); self.setMinimumSize(1000,650); self.setWindowTitle('CodeCampus'); self.home()
    def page(self):
        w=QWidget(); self.setCentralWidget(w); l=QVBoxLayout(w); l.setContentsMargins(30,20,30,20); return l
    def button(self,l,t,f):
        b=QPushButton(t); b.clicked.connect(f); l.addWidget(b); return b
    def error(self,e): QMessageBox.warning(self,'CodeCampus',str(e))
    def delete(self,r):
        if QMessageBox.question(self,'Delete','Delete assignment and its submissions?')==QMessageBox.StandardButton.Yes:
            self.db.query('DELETE FROM assignments WHERE id=%s AND owner=%s',(r['id'],self.user.id)); self.dashboard()
    def assignment_form(self,r):
        from PyQt6.QtCore import QDate
        self.active_page='Assignments'; l=self.shell(); self.heading(l,'Edit Assignment' if r else 'Create New Assignment',32)
        grid=QGridLayout(); grid.setHorizontalSpacing(28); l.addLayout(grid)
        course=QLineEdit(r['course'] if r else 'OOP1 – Object-Oriented Programming'); title=QLineEdit(r['title'] if r else ''); instructions=QPlainTextEdit(r['instructions'] if r else ''); points=QSpinBox(); points.setRange(1,1000); points.setValue(r['points'] if r else 100); due=QDateEdit(); due.setCalendarPopup(True); due.setDate(QDate.fromString(str(r['due_date']),'yyyy-MM-dd') if r and r['due_date'] else QDate.currentDate().addDays(7)); instructions.setMinimumHeight(180)
        for row,col,t,w in [(0,0,'Course',course),(0,1,'Due Date',due),(2,0,'Title',title),(2,1,'Total Marks',points),(4,0,'Description',instructions)]:
            grid.addWidget(QLabel(t),row,col); grid.addWidget(w,row+1,col)
        grid.setColumnStretch(0,2); grid.setColumnStretch(1,1); l.addStretch(); actions=QHBoxLayout(); l.addLayout(actions); actions.addStretch()
        def save():
            try:
                if not all([title.text().strip(),course.text().strip(),instructions.toPlainText().strip()]):raise ValueError('Course, title and description are required')
                args=(title.text(),instructions.toPlainText(),points.value(),course.text(),due.date().toString('yyyy-MM-dd'))
                if r:self.db.query('UPDATE assignments SET title=%s,instructions=%s,points=%s,course=%s,due_date=%s WHERE id=%s AND owner=%s',args+(r['id'],self.user.id))
                else:self.db.query('INSERT INTO assignments(title,instructions,points,course,due_date,owner,university) VALUES(%s,%s,%s,%s,%s,%s,%s)',args+(self.user.id,self.user.university))
                self.dashboard()
            except Exception as e:self.error(e)
        self.button(actions,'Cancel',self.dashboard).setObjectName('outline'); self.button(actions,'Save Assignment' if r else 'Create Assignment',save)
    def editor(self,r):
        self.active_page="Code Editor"; l=self.shell(); self.heading(l,r['title'] if r else 'Python practice workspace',24); self.label(l,r['instructions'] if r else 'Write and run your own trusted Python code.'); code=CodeEditor('print("Hello, CodeCampus!")'); code.setObjectName('editor');  l.addWidget(code,3); output=QPlainTextEdit(); output.setReadOnly(True); output.setObjectName('editor'); l.addWidget(output,1)
        if r:
            old=self.db.query('SELECT code FROM submissions WHERE assignment=%s AND student=%s',(r['id'],self.user.id))
            if old: code.setPlainText(old[0]['code'])
        run=QPushButton('Run Python (trusted code only)'); toolbar=QHBoxLayout(); l.insertLayout(1,toolbar); toolbar.addStretch(); toolbar.addWidget(run)
        def execute():
            if QMessageBox.question(self,'Local execution','Python runs with your operating-system permissions. Run only code you trust. Continue?')!=QMessageBox.StandardButton.Yes:return
            output.clear(); run.setEnabled(False); p=QProcess(self); self.process=p; p.setProcessChannelMode(QProcess.ProcessChannelMode.MergedChannels); p.readyReadStandardOutput.connect(lambda:output.insertPlainText(bytes(p.readAllStandardOutput()).decode(errors='replace'))); p.finished.connect(lambda *_:run.setEnabled(True)); p.errorOccurred.connect(lambda *_:run.setEnabled(True)); p.start(sys.executable,['-I','-u','-c',code.toPlainText()]); QTimer.singleShot(5000,lambda:p.kill() if p.state()!=QProcess.ProcessState.NotRunning else None)
        run.clicked.connect(execute)
        def save_file():
            path,_=QFileDialog.getSaveFileName(self,'Save Python','solution.py','Python (*.py)');
            if path:
                from pathlib import Path
                Path(path).write_text(code.toPlainText(),encoding='utf-8')
        self.button(toolbar,'Save',save_file).setObjectName('outline')
        if r:
            def submit():
                self.db.query('INSERT INTO submissions(assignment,student,code) VALUES(%s,%s,%s) ON CONFLICT(assignment,student) DO UPDATE SET code=EXCLUDED.code,grade=NULL,feedback=\'\'',(r['id'],self.user.id,code.toPlainText())); self.dashboard()
            self.button(toolbar,'Submit',submit).setObjectName('lime')
        self.button(l,'Exit workspace',self.dashboard)
    def reviews(self):
        l=self.shell(); self.heading(l,'Feedback & results',26); lecturer=isinstance(self.user,Lecturer); rows=self.db.query('SELECT s.*,a.title,a.points,u.name FROM submissions s JOIN assignments a ON a.id=s.assignment JOIN users u ON u.id=s.student WHERE '+('a.owner=%s' if lecturer else 's.student=%s'),(self.user.id,)); table=QTableWidget(len(rows),4); table.setHorizontalHeaderLabels(['Assignment','Student','Grade','Feedback']); table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers); table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch); l.addWidget(table)
        for i,r in enumerate(rows):
            for j,v in enumerate([r['title'],r['name'],str(r['grade']) if r['grade'] is not None else 'Pending',r['feedback']]): table.setItem(i,j,QTableWidgetItem(v))
        if lecturer:
            def review():
                i=table.currentRow()
                if i<0:return
                r=rows[i]; dialog=QDialog(self); dialog.setWindowTitle('Review solution'); layout=QVBoxLayout(dialog); code=QPlainTextEdit(r['code']); code.setReadOnly(True); code.setObjectName('editor'); layout.addWidget(code); grade=QSpinBox(); grade.setRange(0,r['points']); grade.setValue(min(r['grade'] or 0,r['points'])); layout.addWidget(grade); feedback=QPlainTextEdit(r['feedback']); layout.addWidget(feedback); self.button(layout,'Save feedback',dialog.accept)
                if dialog.exec(): self.db.query('UPDATE submissions SET grade=%s,feedback=%s WHERE id=%s',(grade.value(),feedback.toPlainText(),r['id'])); self.reviews()
            self.button(l,'Review selected submission',review)
        self.button(l,'Back to workspace',self.dashboard)
if __name__=='__main__':
    from configuration import DatabaseConfiguration
    import os
    app=QApplication(sys.argv); app.setStyleSheet(STYLE)
    db = None
    if os.environ.get('CODECAMPUS_DSN'):
        try:
            db = Database()
        except Exception as e:
            QMessageBox.warning(None, 'Database connection failed', str(e))
    if db is None:
        setup = DatabaseConfiguration()
        if not setup.exec(): sys.exit(0)
        db = setup.database
    window = Window(db); window.show(); sys.exit(app.exec())
