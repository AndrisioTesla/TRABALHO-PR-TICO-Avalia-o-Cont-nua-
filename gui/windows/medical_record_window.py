from PyQt6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QFormLayout, 
    QTextEdit, QLineEdit, QPushButton, QComboBox, 
    QMessageBox, QLabel
)
from PyQt6.QtCore import Qt, QDateTime
from datetime import datetime
from services.medical_record_service import MedicalRecordService
from services.patient_service import PatientService

class MedicalRecordWindow(QMainWindow):
    def __init__(self, user_info, dashboard=None):
        super().__init__()
        self.user_info = user_info
        self.dashboard = dashboard
        self.record_service = MedicalRecordService()
        self.patient_service = PatientService()
        self.setWindowTitle("SmartCare AI - Prontuário Eletrónico")
        self.setGeometry(200, 200, 700, 600)
        self.init_ui()
        self.load_patients()
    
    def init_ui(self):
        central = QWidget()
        self.setCentralWidget(central)
        layout = QVBoxLayout(central)
        
        title = QLabel("📋 Prontuário do Paciente")
        title.setStyleSheet("font-size: 20px; font-weight: bold;")
        layout.addWidget(title)
        
        form = QFormLayout()
        
        # Seleção do paciente
        self.patient_combo = QComboBox()
        self.patient_combo.setPlaceholderText("Selecione o paciente")
        form.addRow("Paciente:", self.patient_combo)
        
        # Diagnóstico
        self.diagnosis_input = QLineEdit()
        self.diagnosis_input.setPlaceholderText("Ex: Hipertensão, Diabetes, etc.")
        form.addRow("Diagnóstico:", self.diagnosis_input)
        
        # Prescrição
        self.prescription_input = QTextEdit()
        self.prescription_input.setPlaceholderText("Receita médica...")
        self.prescription_input.setMaximumHeight(100)
        form.addRow("Prescrição:", self.prescription_input)
        
        # Exames
        self.exams_input = QTextEdit()
        self.exams_input.setPlaceholderText("Exames solicitados...")
        self.exams_input.setMaximumHeight(100)
        form.addRow("Exames:", self.exams_input)
        
        # Observações
        self.notes_input = QTextEdit()
        self.notes_input.setPlaceholderText("Observações clínicas...")
        self.notes_input.setMaximumHeight(100)
        form.addRow("Observações:", self.notes_input)
        
        layout.addLayout(form)
        
        # Botões
        btn_layout = QVBoxLayout()
        self.btn_save = QPushButton("💾 Salvar Prontuário")
        self.btn_save.clicked.connect(self.save_record)  # <-- LIGAÇÃO DO BOTÃO
        self.btn_save.setStyleSheet("""
            QPushButton {
                background-color: #2C7DA0;
                color: white;
                padding: 10px;
                font-weight: bold;
                border-radius: 8px;
            }
            QPushButton:hover {
                background-color: #1F5E7A;
            }
        """)
        
        self.btn_back = QPushButton("🔙 Voltar")
        self.btn_back.clicked.connect(self.go_back)
        
        btn_layout.addWidget(self.btn_save)
        btn_layout.addWidget(self.btn_back)
        layout.addLayout(btn_layout)
    
    def load_patients(self):
        """Carrega a lista de pacientes no combo box"""
        patients = self.patient_service.get_all()
        self.patient_combo.clear()
        for p in patients:
            self.patient_combo.addItem(f"{p.id} - {p.name}", p.id)
    
    def save_record(self):
        """Salva o prontuário no banco de dados"""
        patient_id = self.patient_combo.currentData()
        if not patient_id:
            QMessageBox.warning(self, "Aviso", "Selecione um paciente.")
            return
        
        diagnosis = self.diagnosis_input.text().strip()
        prescription = self.prescription_input.toPlainText().strip()
        exams = self.exams_input.toPlainText().strip()
        notes = self.notes_input.toPlainText().strip()
        
        if not diagnosis and not prescription and not exams and not notes:
            QMessageBox.warning(self, "Aviso", "Preencha pelo menos um campo (diagnóstico, prescrição, exames ou observações).")
            return
        
        try:
            data = {
                "patient_id": patient_id,
                "diagnosis": diagnosis,
                "prescription": prescription,
                "exams": exams,
                "notes": notes,
                "date": datetime.now()
            }
            self.record_service.create_record(data)
            QMessageBox.information(self, "Sucesso", "Prontuário salvo com sucesso!")
            self.clear_form()
        except Exception as e:
            QMessageBox.critical(self, "Erro", f"Não foi possível salvar: {str(e)}")
    
    def clear_form(self):
        """Limpa os campos do formulário"""
        self.diagnosis_input.clear()
        self.prescription_input.clear()
        self.exams_input.clear()
        self.notes_input.clear()
        self.patient_combo.setCurrentIndex(0)
    
    def go_back(self):
        """Volta para o dashboard"""
        if self.dashboard:
            self.dashboard.show()
        self.close()