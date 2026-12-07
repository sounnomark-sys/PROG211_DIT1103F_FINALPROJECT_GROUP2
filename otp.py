import os, ssl, smtplib, secrets, time, hmac
from email_template import verification_message
from PyQt6.QtCore import Qt, QTimer, QEvent
from PyQt6.QtGui import QPainter, QColor, QPen
from PyQt6.QtWidgets import (QInputDialog, QLineEdit, QMessageBox, QDialog,
    QVBoxLayout, QHBoxLayout, QLabel, QPushButton, QWidget, QApplication)

class MailIcon(QWidget):
    def __init__(self):
        super().__init__(); self.setFixedSize(64,64)
    def paintEvent(self,event):
        p=QPainter(self); p.setRenderHint(QPainter.RenderHint.Antialiasing)
        p.setPen(Qt.PenStyle.NoPen); p.setBrush(QColor('#b8f45a')); p.drawRoundedRect(0,0,64,64,16,16)
        p.setBrush(Qt.BrushStyle.NoBrush); p.setPen(QPen(QColor('#153f32'),2.5)); p.drawRoundedRect(13,19,38,26,4,4); p.drawLine(14,21,32,34); p.drawLine(32,34,50,21)

class VerificationDialog(QDialog):
    def __init__(self,parent,recipient,send):
        super().__init__(parent); self.send=send; self.code=None; self.expires=0; self.cooldown=0; self.attempts=0
        self.setWindowTitle('CodeCampus | Email verification'); self.setFixedWidth(460); self.setModal(True)
        self.setStyleSheet('''QDialog {background:#ffffff;} QLabel {background:transparent;color:#153f32;font-size:14px;} QLineEdit {background:#f7f8f4;color:#153f32;border:1px solid #cbd9ce;border-radius:8px;font-size:25px;font-weight:700;padding:0;} QLineEdit:focus {border:2px solid #62951c;} QPushButton {background:#153f32;color:white;border:0;border-radius:9px;padding:13px;font-size:15px;font-weight:600;} QPushButton:disabled {background:#dce5dc;color:#778579;} QPushButton#link {background:transparent;color:#397526;padding:5px;} QPushButton#link:disabled {color:#78867d;}''')
        l=QVBoxLayout(self); l.setContentsMargins(30,30,30,24); l.setSpacing(14)
        def label(text,style=''):
            w=QLabel(text); w.setTextFormat(Qt.TextFormat.PlainText); w.setAlignment(Qt.AlignmentFlag.AlignCenter); w.setWordWrap(True)
            if style:w.setStyleSheet(style)
            l.addWidget(w); return w
        l.addWidget(MailIcon(),0,Qt.AlignmentFlag.AlignHCenter)
        label('Verify your email','font-size:27px;font-weight:700;')
        label('Enter the six-digit verification code sent to your email address.','color:#627168;')
        label(recipient,'font-weight:600;')
        row=QHBoxLayout(); row.setSpacing(8); row.addStretch(); self.cells=[]
        for i in range(6):
            cell=QLineEdit(); cell.setFixedSize(48,58); cell.setAlignment(Qt.AlignmentFlag.AlignCenter); cell.setPlaceholderText('0'); cell.setMaxLength(6); cell.setAccessibleName(f'Verification digit {i+1}'); cell.installEventFilter(self); self.cells.append(cell); row.addWidget(cell); cell.textEdited.connect(lambda value,i=i:self.edited(i,value)); cell.returnPressed.connect(self.verify)
        row.addStretch(); l.addLayout(row)
        self.status=label('','color:#a12e2e;'); self.clock=label('','color:#627168;')
        self.submit=QPushButton('Verify and continue'); self.submit.clicked.connect(self.verify); l.addWidget(self.submit)
        self.resend=QPushButton('Resend code'); self.resend.setObjectName('link'); self.resend.clicked.connect(self.issue); l.addWidget(self.resend)
        cancel=QPushButton('Cancel'); cancel.setObjectName('link'); cancel.clicked.connect(self.reject); l.addWidget(cancel)
        self.timer=QTimer(self); self.timer.timeout.connect(self.refresh); self.timer.start(250); self.refresh(); QTimer.singleShot(0,self.issue)
    def edited(self,i,value):
        digits=''.join(c for c in value if c in '0123456789')
        if len(digits)==6:i=0
        self.cells[i].setText(digits[:1]);
        for j,d in enumerate(digits[1:],i+1):
            if j<6:self.cells[j].setText(d)
        if digits:self.cells[min(i+len(digits),5)].setFocus(); self.cells[min(i+len(digits),5)].selectAll()
        self.refresh()
    def eventFilter(self,obj,event):
        if obj in self.cells and event.type()==QEvent.Type.KeyPress:
            i=self.cells.index(obj)
            if event.key()==Qt.Key.Key_Backspace and not obj.text() and i:
                self.cells[i-1].clear(); self.cells[i-1].setFocus(); self.refresh(); return True
            if event.key()==Qt.Key.Key_Left and i:self.cells[i-1].setFocus(); return True
            if event.key()==Qt.Key.Key_Right and i<5:self.cells[i+1].setFocus(); return True
        return super().eventFilter(obj,event)
    def issue(self):
        if time.monotonic()<self.cooldown:return
        self.code=None; self.cooldown=time.monotonic()+60; self.status.setText('Sending verification code...'); self.refresh(); QApplication.processEvents()
        try:
            code=f'{secrets.randbelow(1000000):06d}'; self.send(code)
        except Exception as e:
            self.status.setText('Email could not be sent. Check SMTP settings and retry.'); self.refresh(); return
        self.code=code; self.expires=time.monotonic()+300; self.attempts=0
        for c in self.cells:c.clear()
        self.status.setText(''); self.cells[0].setFocus(); self.refresh()
    def refresh(self):
        now=time.monotonic(); remaining=max(0,int(self.expires-now+0.999)); wait=max(0,int(self.cooldown-now+0.999)); valid=self.code is not None and now<self.expires and self.attempts<5
        self.clock.setText(f'Code expires in {remaining//60}:{remaining%60:02d}' if valid else 'Request a new code if needed.')
        self.resend.setText(f"Didn't receive a code? Resend in {wait}s" if wait else 'Resend code'); self.resend.setEnabled(wait==0)
        self.submit.setEnabled(valid and all(len(c.text())==1 for c in self.cells))
    def verify(self):
        if self.code is None or time.monotonic()>=self.expires or self.attempts>=5:return
        entered=''.join(c.text() for c in self.cells)
        if len(entered)!=6:return
        self.attempts+=1
        if hmac.compare_digest(entered.encode(),self.code.encode()):self.code=None; self.accept(); return
        self.status.setText(f'Incorrect code. {5-self.attempts} attempts remaining.' if self.attempts<5 else 'Attempt limit reached. Request a new code.')
        for c in self.cells:c.clear()
        self.cells[0].setFocus(); self.refresh()

def verify_email(parent, recipient):
    host=os.getenv('CODECAMPUS_SMTP_HOST','smtp.gmail.com'); port=int(os.getenv('CODECAMPUS_SMTP_PORT','587'))
    sender=os.getenv('CODECAMPUS_SMTP_USER', 'pythonlogger4@gmail.com'); password=os.getenv('CODECAMPUS_SMTP_PASSWORD', 'hhep fdhj yrkg bvcs')
    if not sender:
        sender,ok=QInputDialog.getText(parent,'SMTP setup','Sender email:')
        if not ok:return False
    if not password:
        password,ok=QInputDialog.getText(parent,'SMTP setup','SMTP app password:',QLineEdit.EchoMode.Password)
        if not ok:return False
    def send(code):
        msg=verification_message(sender, recipient, code)
        with smtplib.SMTP(host,port,timeout=15) as smtp:
            smtp.ehlo(); smtp.starttls(context=ssl.create_default_context()); smtp.ehlo(); smtp.login(sender,password); smtp.send_message(msg)
    return VerificationDialog(parent,recipient,send).exec()==QDialog.DialogCode.Accepted
