from PyQt6.QtWidgets import QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton, QComboBox, QLineEdit, QSpinBox, QDoubleSpinBox, QTableWidget, QTableWidgetItem, QMessageBox, QHeaderView, QAbstractItemView
from PyQt6.QtCore import Qt
from services.triage_service import TriageService
from services.patient_service import PatientService

class TriageWindow(QMainWindow):
    def __init__(self, user_info, dashboard=None):
        super().__init__()
        self.user_info = user_info
        self.dashboard = dashboard
        self.triage_service = TriageService()
        self.patient_service = PatientService()
        self.setWindowTitle("SmartCare AI - Triagem Inteligente")
        self.setGeometry(200, 200, 1200, 700)
        self.init_ui()
        self.load_triages()

    def init_ui(self):
        central = QWidget()
        self.setCentralWidget(central)
        main_layout = QVBoxLayout(central)

        # Título
        title = QLabel("🤖 Triagem Assistida por IA")
        title.setStyleSheet("font-size: 20px; font-weight: bold;")
        main_layout.addWidget(title)

        # Formulário de nova triagem
        form_group = QWidget()
        form_layout = QHBoxLayout(form_group)
        self.patient_combo = QComboBox()
        self.patient_combo.setMinimumWidth(200)
        self.load_patients_combo()
        self.fever_spin = QDoubleSpinBox()
        self.fever_spin.setRange(35, 42)
        self.fever_spin.setSuffix(" °C")
        self.oxygen_spin = QDoubleSpinBox()
        self.oxygen_spin.setRange(50, 100)
        self.oxygen_spin.setSuffix(" %")
        self.systolic_spin = QSpinBox()
        self.systolic_spin.setRange(60, 250)
        self.diastolic_spin = QSpinBox()
        self.diastolic_spin.setRange(40, 150)
        self.heart_spin = QSpinBox()
        self.heart_spin.setRange(30, 200)
        self.pain_spin = QSpinBox()
        self.pain_spin.setRange(0, 10)
        self.symptoms_edit = QLineEdit()
        self.symptoms_edit.setPlaceholderText("Sintomas adicionais...")
        self.btn_predict = QPushButton("🤖 IA Classificar")
        self.btn_predict.clicked.connect(self.predict_priority)
        self.btn_save = QPushButton("💾 Salvar Triagem")
        self.btn_save.clicked.connect(self.save_triage)

        form_layout.addWidget(QLabel("Paciente:"))
        form_layout.addWidget(self.patient_combo)
        form_layout.addWidget(QLabel("Febre:"))
        form_layout.addWidget(self.fever_spin)
        form_layout.addWidget(QLabel("SatO2:"))
        form_layout.addWidget(self.oxygen_spin)
        form_layout.addWidget(QLabel("Pressão:"))
        form_layout.addWidget(self.systolic_spin)
        form_layout.addWidget(QLabel("/"))
        form_layout.addWidget(self.diastolic_spin)
        form_layout.addWidget(QLabel("FC:"))
        form_layout.addWidget(self.heart_spin)
        form_layout.addWidget(QLabel("Dor:"))
        form_layout.addWidget(self.pain_spin)
        form_layout.addWidget(self.symptoms_edit)
        form_layout.addWidget(self.btn_predict)
        form_layout.addWidget(self.btn_save)
        main_layout.addWidget(form_group)

        # Tabela de triagens
        self.table = QTableWidget()
        self.table.setColumnCount(7)
        self.table.setHorizontalHeaderLabels(["ID", "Paciente", "Prioridade", "Febre", "SatO2", "FC", "Data"])
        self.table.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        main_layout.addWidget(self.table)

        self.btn_back = QPushButton("🔙 Voltar")
        self.btn_back.clicked.connect(self.go_back)
        main_layout.addWidget(self.btn_back)

    def load_patients_combo(self):
        patients = self.patient_service.get_all()
        self.patient_combo.clear()
        self.patient_combo.addItem("Selecione...", -1)
        for p in patients:
            self.patient_combo.addItem(p.name, p.id)

    def load_triages(self):
        triages = self.triage_service.get_recent(30)
        self.table.setRowCount(len(triages))
        for row, t in enumerate(triages):
            patient = self.patient_service.get_by_id(t.patient_id)
            patient_name = patient.name if patient else "N/A"
            self.table.setItem(row, 0, QTableWidgetItem(str(t.id)))
            self.table.setItem(row, 1, QTableWidgetItem(patient_name))
            self.table.setItem(row, 2, QTableWidgetItem(t.priority))
            self.table.setItem(row, 3, QTableWidgetItem(str(t.fever)))
            self.table.setItem(row, 4, QTableWidgetItem(str(t.oxygen_sat)))
            self.table.setItem(row, 5, QTableWidgetItem(str(t.heart_rate)))
            self.table.setItem(row, 6, QTableWidgetItem(t.created_at.strftime("%d/%m %H:%M")))

    def predict_priority(self):
        patient_id = self.patient_combo.currentData()
        if patient_id == -1:
            QMessageBox.warning(self, "Aviso", "Selecione um paciente")
            return
        features = {
            "age": self.patient_service.get_by_id(patient_id).age,
            "fever": self.fever_spin.value(),
            "oxygen_sat": self.oxygen_spin.value(),
            "systolic_bp": self.systolic_spin.value(),
            "diastolic_bp": self.diastolic_spin.value(),
            "heart_rate": self.heart_spin.value(),
            "pain_level": self.pain_spin.value()
        }
        try:
            priority = self.triage_service.predictor.predict(features)
            QMessageBox.information(self, "IA - Classificação", f"Prioridade sugerida: {priority}")
        except Exception as e:
            QMessageBox.warning(self, "Erro IA", str(e))

    def save_triage(self):
        patient_id = self.patient_combo.currentData()
        if patient_id == -1:
            QMessageBox.warning(self, "Aviso", "Selecione um paciente")
            return
        data = {
            "patient_id": patient_id,
            "symptoms": self.symptoms_edit.text(),
            "fever": self.fever_spin.value(),
            "oxygen_sat": self.oxygen_spin.value(),
            "systolic_bp": self.systolic_spin.value(),
            "diastolic_bp": self.diastolic_spin.value(),
            "heart_rate": self.heart_spin.value(),
            "pain_level": self.pain_spin.value()
        }
        try:
            self.triage_service.create_triage(data)
            QMessageBox.information(self, "Sucesso", "Triagem salva!")
            self.load_triages()
            # Limpar formulário
            self.fever_spin.setValue(0)
            self.oxygen_spin.setValue(0)
            self.systolic_spin.setValue(0)
            self.diastolic_spin.setValue(0)
            self.heart_spin.setValue(0)
            self.pain_spin.setValue(0)
            self.symptoms_edit.clear()
        except Exception as e:
            QMessageBox.warning(self, "Erro", str(e))

    def go_back(self):
        if self.dashboard:
            self.dashboard.show()
        self.close()