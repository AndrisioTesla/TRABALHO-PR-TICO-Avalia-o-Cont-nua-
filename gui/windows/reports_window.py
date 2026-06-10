from PyQt6.QtWidgets import QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton, QComboBox, QDateEdit, QTextEdit, QMessageBox
from PyQt6.QtCore import QDate
from services.report_service import ReportService
import pandas as pd

class ReportsWindow(QMainWindow):
    def __init__(self, user_info, dashboard=None):
        super().__init__()
        self.user_info = user_info
        self.dashboard = dashboard
        self.report_service = ReportService()
        self.setWindowTitle("SmartCare AI - Relatórios")
        self.setGeometry(200, 200, 800, 600)
        self.init_ui()

    def init_ui(self):
        central = QWidget()
        self.setCentralWidget(central)
        layout = QVBoxLayout(central)

        title = QLabel("📊 Relatórios do Sistema")
        title.setStyleSheet("font-size: 20px; font-weight: bold;")
        layout.addWidget(title)

        # Botões para relatórios
        btn_patient = QPushButton("👥 Resumo de Pacientes")
        btn_patient.clicked.connect(self.show_patient_report)
        btn_triage = QPushButton("🤖 Relatório de Triagens (30 dias)")
        btn_triage.clicked.connect(self.show_triage_report)
        btn_appointment = QPushButton("📅 Relatório de Consultas")
        btn_appointment.clicked.connect(self.show_appointment_report)
        layout.addWidget(btn_patient)
        layout.addWidget(btn_triage)
        layout.addWidget(btn_appointment)

        self.text_output = QTextEdit()
        self.text_output.setReadOnly(True)
        layout.addWidget(self.text_output)

        self.btn_back = QPushButton("🔙 Voltar")
        self.btn_back.clicked.connect(self.go_back)
        layout.addWidget(self.btn_back)

    def show_patient_report(self):
        df = self.report_service.generate_patient_summary()
        if df is None or df.empty:
            report = "RESUMO DE PACIENTES\nNenhum paciente encontrado."
        else:
            total = len(df)
            # tentar calcular média de idade se a coluna existir e for numérica
            avg_age = None
            if 'Idade' in df.columns:
                try:
                    avg_age = float(df['Idade'].dropna().astype(float).mean())
                except Exception:
                    avg_age = None
            gender_info = None
            if 'Gênero' in df.columns:
                gender_counts = df['Gênero'].fillna('Desconhecido').value_counts().to_dict()
                gender_info = ', '.join([f"{k}: {v}" for k, v in gender_counts.items()])
            report = f"RESUMO DE PACIENTES\nTotal: {total}\nMédia de idade: {avg_age if avg_age is not None else 'N/D'}\nGênero: {gender_info if gender_info else 'N/D'}"
        self.text_output.setText(report)

    def show_triage_report(self):
        df = self.report_service.generate_triage_report(30)
        if df is None or df.empty:
            report = "RELATÓRIO DE TRIAGENS (30 dias)\nNenhuma triagem encontrada."
        else:
            total = len(df)
            priorities = None
            if 'Prioridade' in df.columns:
                pr_counts = df['Prioridade'].fillna('N/D').value_counts().to_dict()
                priorities = ', '.join([f"{k}: {v}" for k, v in pr_counts.items()])
            report = f"RELATÓRIO DE TRIAGENS (30 dias)\nTotal: {total}\nPrioridades: {priorities if priorities else 'N/D'}"
        self.text_output.setText(report)

    def show_appointment_report(self):
        # Simplificado
        report = "Relatório de consultas - implementar conforme necessário"
        self.text_output.setText(report)

    def go_back(self):
        if self.dashboard:
            self.dashboard.show()
        self.close()