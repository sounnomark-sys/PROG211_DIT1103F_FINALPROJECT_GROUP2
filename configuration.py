from PyQt6.QtWidgets import (QDialog, QVBoxLayout, QFormLayout, QLineEdit,
    QSpinBox, QLabel, QPushButton, QCheckBox, QMessageBox)
from PyQt6.QtCore import QSettings, Qt
from database import Database

class DatabaseConfiguration(QDialog):
    def __init__(self):
        super().__init__()
        self.setWindowTitle('CodeCampus | PostgreSQL setup')
        self.setMinimumWidth(480)
        self.settings = QSettings('CodeCampus', 'Database')
        self.database = None
        layout = QVBoxLayout(self)
        layout.addWidget(QLabel('Connect to PostgreSQL'))
        hint = QLabel('Enter the server credentials you use in pgAdmin. The password is not saved to disk.')
        hint.setWordWrap(True); layout.addWidget(hint)
        form = QFormLayout(); layout.addLayout(form)
        self.fields = {}
        for key, label, default in [('host','Host','127.0.0.1'),('dbname','Database','codecampus'),('user','Username','postgres'),('password','Password','')]:
            field = QLineEdit('' if key == 'password' else str(self.settings.value(key, default)))
            if key == 'password': field.setEchoMode(QLineEdit.EchoMode.Password)
            self.fields[key] = field; form.addRow(label, field)
        self.port = QSpinBox(); self.port.setRange(1,65535); self.port.setValue(int(self.settings.value('port',5432))); form.addRow('Port',self.port)
        self.create = QCheckBox('Create database if missing (requires permission)'); self.create.setChecked(True); layout.addWidget(self.create)
        button = QPushButton('Test connection and continue'); button.clicked.connect(self.connect_database); layout.addWidget(button)
        cancel = QPushButton('Cancel'); cancel.clicked.connect(self.reject); layout.addWidget(cancel)

    def connect_database(self):
        config = {key: field.text() if key == 'password' else field.text().strip() for key, field in self.fields.items()}
        config['port'] = self.port.value()
        if not all(config[k] for k in ('host','dbname','user')):
            QMessageBox.warning(self,'Missing details','Host, database and username are required.'); return
        try:
            self.database = Database(config, create=self.create.isChecked())
        except Exception as exc:
            QMessageBox.warning(self,'Connection failed',str(exc) + '\n\nCheck the PostgreSQL service, port, username and password, then retry.'); return
        for key in ('host','dbname','user','port'): self.settings.setValue(key,config[key])
        QMessageBox.information(self,'Connected','PostgreSQL connection successful. Tables are ready.')
        self.accept()
