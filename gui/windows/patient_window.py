from PyQt6.QtWidgets import QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton, QTableWidget, QTableWidgetItem, QLineEdit, QComboBox, QDateEdit, QMessageBox, QHeaderView, QAbstractItemView
from PyQt6.QtCore import Qt, QDate
from services.patient_service import PatientService
from models.patient_model import Patient

class PatientWindow(QMainWindow):
    def __init__(self, user_info, dashboard=None):
        super().__init__()
        self.user_info = user_info
        self.dashboard = dashboard
        self.patient_service = PatientService()
        self.setWindowTitle("SmartCare AI - Gestão de Pacientes")
        self.setGeometry(200, 200, 1100, 700)
        self.init_ui()
        self.load_patients()

    def init_ui(self):
        central = QWidget()
        self.setCentralWidget(central)
        layout = QVBoxLayout(central)

        # Título
        title = QLabel("👥 Lista de Pacientes")
        title.setStyleSheet("font-size: 20px; font-weight: bold; margin: 10px;")
        layout.addWidget(title)

        # Barra de ferramentas
        toolbar = QHBoxLayout()
        self.btn_add = QPushButton("➕ Adicionar")
        self.btn_add.clicked.connect(self.add_patient)
        self.btn_edit = QPushButton("✏️ Editar")
        self.btn_edit.clicked.connect(self.edit_patient)
        self.btn_delete = QPushButton("🗑️ Excluir")
        self.btn_delete.clicked.connect(self.delete_patient)
        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText("Buscar por nome...")
        self.search_input.textChanged.connect(self.search_patients)
        toolbar.addWidget(self.btn_add)
        toolbar.addWidget(self.btn_edit)
        toolbar.addWidget(self.btn_delete)
        toolbar.addStretch()
        toolbar.addWidget(self.search_input)
        layout.addLayout(toolbar)

        # Tabela
        self.table = QTableWidget()
        self.table.setColumnCount(6)
        self.table.setHorizontalHeaderLabels(["ID", "Nome", "Idade", "Gênero", "Telefone", "Data Cadastro"])
        self.table.setAlternatingRowColors(True)
        self.table.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        layout.addWidget(self.table)

        # Botão voltar
        self.btn_back = QPushButton("🔙 Voltar ao Dashboard")
        self.btn_back.clicked.connect(self.go_back)
        layout.addWidget(self.btn_back)

    def load_patients(self, patients=None):
        if patients is None:
            patients = self.patient_service.get_all()
        self.table.setRowCount(len(patients))
        for row, p in enumerate(patients):
            self.table.setItem(row, 0, QTableWidgetItem(str(p.id)))
            self.table.setItem(row, 1, QTableWidgetItem(p.name))
            self.table.setItem(row, 2, QTableWidgetItem(str(p.age)))
            self.table.setItem(row, 3, QTableWidgetItem(p.gender or ""))
            self.table.setItem(row, 4, QTableWidgetItem(p.phone or ""))
            self.table.setItem(row, 5, QTableWidgetItem(p.created_at.strftime("%d/%m/%Y") if p.created_at else ""))

    def search_patients(self, text):
        if not text:
            self.load_patients()
        else:
            results = self.patient_service.search_by_name(text)
            self.load_patients(results)

    def add_patient(self):
        # Janela simples de diálogo (pode melhorar com QDialog)
        from PyQt6.QtWidgets import QDialog, QFormLayout, QLineEdit, QSpinBox, QComboBox, QDialogButtonBox
        dialog = QDialog(self)
        dialog.setWindowTitle("Novo Paciente")
        layout = QFormLayout(dialog)
        name_edit = QLineEdit()
        age_spin = QSpinBox()
        age_spin.setRange(0, 120)
        gender_combo = QComboBox()
        gender_combo.addItems(["", "Masculino", "Feminino", "Outro"])
        phone_edit = QLineEdit()
        address_edit = QLineEdit()
        layout.addRow("Nome:", name_edit)
        layout.addRow("Idade:", age_spin)
        layout.addRow("Gênero:", gender_combo)
        layout.addRow("Telefone:", phone_edit)
        layout.addRow("Endereço:", address_edit)
        buttons = QDialogButtonBox(QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel)
        buttons.accepted.connect(dialog.accept)
        buttons.rejected.connect(dialog.reject)
        layout.addRow(buttons)
        if dialog.exec() == QDialog.DialogCode.Accepted:
            data = {
                "name": name_edit.text(),
                "age": age_spin.value(),
                "gender": gender_combo.currentText(),
                "phone": phone_edit.text(),
                "address": address_edit.text()
            }
            try:
                self.patient_service.create_patient(data)
                QMessageBox.information(self, "Sucesso", "Paciente cadastrado!")
                self.load_patients()
            except Exception as e:
                QMessageBox.warning(self, "Erro", str(e))

    def edit_patient(self):
        selected = self.table.currentRow()
        if selected < 0:
            QMessageBox.warning(self, "Aviso", "Selecione um paciente para editar")
            return
        patient_id = int(self.table.item(selected, 0).text())
        patient = self.patient_service.get_by_id(patient_id)
        if not patient:
            return
        from PyQt6.QtWidgets import QDialog, QFormLayout, QLineEdit, QSpinBox, QComboBox, QDialogButtonBox
        dialog = QDialog(self)
        dialog.setWindowTitle("Editar Paciente")
        layout = QFormLayout(dialog)
        name_edit = QLineEdit(patient.name)
        age_spin = QSpinBox()
        age_spin.setRange(0, 120)
        age_spin.setValue(patient.age)
        gender_combo = QComboBox()
        gender_combo.addItems(["", "Masculino", "Feminino", "Outro"])
        gender_combo.setCurrentText(patient.gender or "")
        phone_edit = QLineEdit(patient.phone or "")
        address_edit = QLineEdit(patient.address or "")
        layout.addRow("Nome:", name_edit)
        layout.addRow("Idade:", age_spin)
        layout.addRow("Gênero:", gender_combo)
        layout.addRow("Telefone:", phone_edit)
        layout.addRow("Endereço:", address_edit)
        buttons = QDialogButtonBox(QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel)
        buttons.accepted.connect(dialog.accept)
        buttons.rejected.connect(dialog.reject)
        layout.addRow(buttons)
        if dialog.exec() == QDialog.DialogCode.Accepted:
            data = {
                "name": name_edit.text(),
                "age": age_spin.value(),
                "gender": gender_combo.currentText(),
                "phone": phone_edit.text(),
                "address": address_edit.text()
            }
            try:
                self.patient_service.update(patient_id, data)
                QMessageBox.information(self, "Sucesso", "Paciente atualizado!")
                self.load_patients()
            except Exception as e:
                QMessageBox.warning(self, "Erro", str(e))

    def delete_patient(self):
        selected = self.table.currentRow()
        if selected < 0:
            QMessageBox.warning(self, "Aviso", "Selecione um paciente para excluir")
            return
        patient_id = int(self.table.item(selected, 0).text())
        confirm = QMessageBox.question(self, "Confirmar", f"Excluir paciente ID {patient_id}?",
        QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No)
        if confirm == QMessageBox.StandardButton.Yes:
            try:
                self.patient_service.delete(patient_id)
                QMessageBox.information(self, "Sucesso", "Paciente removido!")
                self.load_patients()
            except Exception as e:
                QMessageBox.warning(self, "Erro", str(e))

    def go_back(self):
        if self.dashboard:
            self.dashboard.show()
        self.close()