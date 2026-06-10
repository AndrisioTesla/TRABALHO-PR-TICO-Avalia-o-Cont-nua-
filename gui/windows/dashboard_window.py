import os
from datetime import datetime, timedelta
from PyQt6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QFrame, QScrollArea, QGridLayout, QSizePolicy, QMessageBox, QTableWidget,
    QTableWidgetItem, QHeaderView, QAbstractItemView
)
from PyQt6.QtCore import Qt, QSize, QTimer
from PyQt6.QtGui import QFont, QIcon, QColor, QPalette
import matplotlib.pyplot as plt
from matplotlib.backends.backend_qt5agg import FigureCanvasQTAgg as FigureCanvas
from matplotlib.figure import Figure
import pandas as pd

# Serviços (assumindo que existem; ajuste os imports conforme sua estrutura)
from services.auth_service import AuthService
from services.dashboard_service import DashboardService
from services.patient_service import PatientService
from services.triage_service import TriageService
from services.report_service import ReportService

# Janelas dos módulos (serão importadas quando necessário)
from gui.windows.patient_window import PatientWindow
from gui.windows.doctor_window import DoctorWindow
from gui.windows.triage_window import TriageWindow
from gui.windows.medical_record_window import MedicalRecordWindow
from gui.windows.reports_window import ReportsWindow


class DashboardWindow(QMainWindow):
    def __init__(self, user_info):
        super().__init__()
        self.user_info = user_info
        self.auth_service = AuthService()
        self.dashboard_service = DashboardService()
        self.patient_service = PatientService()
        self.triage_service = TriageService()
        self.report_service = ReportService()
        self._current_module_window = None
        
        self.setWindowTitle(f"SmartCare AI - Dashboard ({user_info['username']})")
        self.setGeometry(100, 100, 1300, 800)
        self.setMinimumSize(1000, 600)
        self.setStyleSheet(self.get_main_stylesheet())
        
        self.init_ui()
        self.load_dashboard_data()
        
        # Timer para atualizar dados a cada 60 segundos (opcional)
        self.timer = QTimer()
        self.timer.timeout.connect(self.load_dashboard_data)
        self.timer.start(60000)  # 60 segundos
    
    def get_main_stylesheet(self):
        return """
            QMainWindow {
                background-color: #1e1e2f;
            }
            QLabel {
                color: #ffffff;
            }
            QPushButton {
                background-color: #2c3e50;
                border: none;
                border-radius: 8px;
                padding: 8px 15px;
                font-weight: bold;
                color: white;
            }
            QPushButton:hover {
                background-color: #34495e;
            }
            QPushButton:pressed {
                background-color: #1a2632;
            }
            QTableWidget {
                background-color: #2d2d3a;
                alternate-background-color: #353542;
                color: white;
                gridline-color: #3a3a4a;
                border: none;
                border-radius: 8px;
            }
            QHeaderView::section {
                background-color: #1e1e2f;
                color: #aaa;
                padding: 5px;
                border: none;
            }
            QFrame {
                background-color: #2d2d3a;
                border-radius: 12px;
            }
        """
    
    def init_ui(self):
        # Widget central
        central_widget = QWidget()
        central_widget.setStyleSheet("background-color: #1e1e2f;")
        main_layout = QHBoxLayout(central_widget)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)
        
        # ==================== SIDEBAR ====================
        sidebar = QFrame()
        sidebar.setFixedWidth(250)
        sidebar.setStyleSheet("""
            QFrame {
                background-color: #252536;
                border-right: 1px solid #3a3a4a;
            }
        """)
        sidebar_layout = QVBoxLayout(sidebar)
        sidebar_layout.setContentsMargins(15, 30, 15, 30)
        sidebar_layout.setSpacing(15)
        
        # Logo / título
        logo = QLabel("SmartCare AI")
        logo.setStyleSheet("font-size: 22px; font-weight: bold; margin-bottom: 20px;")
        logo.setAlignment(Qt.AlignmentFlag.AlignCenter)
        sidebar_layout.addWidget(logo)
        
        # Botões do menu
        self.btn_dashboard = self.create_menu_button(" PAINEL PRINCIPAL", True)
        self.btn_patients = self.create_menu_button("👥 Pacientes")
        self.btn_doctors = self.create_menu_button("👨‍⚕️ Médicos")
        self.btn_triage = self.create_menu_button("🤖 Triagem IA")
        self.btn_records = self.create_menu_button("📋 Prontuários")
        self.btn_reports = self.create_menu_button("📈 Relatórios")
        
        sidebar_layout.addWidget(self.btn_dashboard)
        sidebar_layout.addWidget(self.btn_patients)
        sidebar_layout.addWidget(self.btn_doctors)
        sidebar_layout.addWidget(self.btn_triage)
        sidebar_layout.addWidget(self.btn_records)
        sidebar_layout.addWidget(self.btn_reports)
        sidebar_layout.addStretch()
        
        # Botão logout
        self.btn_logout = self.create_menu_button("🚪 Sair", is_logout=True)
        sidebar_layout.addWidget(self.btn_logout)
        
        # Conectar botões
        self.btn_patients.clicked.connect(lambda: self.open_module("patients"))
        self.btn_doctors.clicked.connect(lambda: self.open_module("doctors"))
        self.btn_triage.clicked.connect(lambda: self.open_module("triage"))
        self.btn_records.clicked.connect(lambda: self.open_module("records"))
        self.btn_reports.clicked.connect(lambda: self.open_module("reports"))
        self.btn_logout.clicked.connect(self.logout)
        
        # ==================== ÁREA PRINCIPAL ====================
        self.content_area = QScrollArea()
        self.content_area.setWidgetResizable(True)
        self.content_area.setStyleSheet("QScrollArea { border: none; background: transparent; }")
        self.content_widget = QWidget()
        self.content_layout = QVBoxLayout(self.content_widget)
        self.content_layout.setContentsMargins(20, 20, 20, 20)
        self.content_layout.setSpacing(20)
        self.content_area.setWidget(self.content_widget)
        
        main_layout.addWidget(sidebar)
        main_layout.addWidget(self.content_area, 1)
        
        self.setCentralWidget(central_widget)
        
        # Inicialmente mostra o dashboard
        self.show_dashboard()
    
    def create_menu_button(self, text, is_active=False, is_logout=False):
        btn = QPushButton(text)
        btn.setCursor(Qt.CursorShape.PointingHandCursor)
        btn.setFixedHeight(45)
        base_style = """
            QPushButton {
                text-align: left;
                padding-left: 15px;
                font-size: 14px;
                font-weight: normal;
                background-color: transparent;
                color: #ccc;
            }
            QPushButton:hover {
                background-color: #3a3a4a;
                color: white;
            }
        """
        if is_active:
            base_style += """
                QPushButton {
                    background-color: #2C7DA0;
                    color: white;
                    font-weight: bold;
                }
                QPushButton:hover {
                    background-color: #1F5E7A;
                }
            """
        if is_logout:
            base_style += """
                QPushButton {
                    color: #ff6b6b;
                }
                QPushButton:hover {
                    background-color: #5a2a2a;
                    color: #ff8a8a;
                }
            """
        btn.setStyleSheet(base_style)
        return btn
    
    def show_dashboard(self):
        # Limpar conteúdo anterior
        self.clear_content()
        
        # Título
        title = QLabel("📊 Dashboard")
        title.setStyleSheet("font-size: 24px; font-weight: bold; margin-bottom: 10px;")
        self.content_layout.addWidget(title)
        
        # Subtítulo com data/hora
        now = QLabel(datetime.now().strftime("%d/%m/%Y %H:%M"))
        now.setStyleSheet("color: #aaa; margin-bottom: 20px;")
        self.content_layout.addWidget(now)
        
        # ========== CARDS ==========
        cards_layout = QHBoxLayout()
        cards_layout.setSpacing(20)
        
        # Card 1: Total de pacientes
        self.card_total = self.create_card("👥 Total Pacientes", "0", "#2C7DA0")
        cards_layout.addWidget(self.card_total)
        
        # Card 2: Pacientes críticos (Emergência + Urgente)
        self.card_criticos = self.create_card("🚨 Casos Críticos", "0", "#E63946")
        cards_layout.addWidget(self.card_criticos)
        
        # Card 3: Consultas hoje
        self.card_consultas = self.create_card("📅 Consultas Hoje", "0", "#4CAF50")
        cards_layout.addWidget(self.card_consultas)
        
        # Card 4: Taxa de ocupação (simulada)
        self.card_ocupacao = self.create_card("🏥 Ocupação Leitos", "0%", "#FFB74D")
        cards_layout.addWidget(self.card_ocupacao)
        
        self.content_layout.addLayout(cards_layout)
        
        # ========== GRÁFICOS ==========
        graphs_layout = QHBoxLayout()
        graphs_layout.setSpacing(20)
        
        # Gráfico de distribuição de prioridades (barras)
        self.priority_figure = Figure(figsize=(6, 4), facecolor="#2d2d3a")
        self.priority_canvas = FigureCanvas(self.priority_figure)
        self.priority_canvas.setStyleSheet("background-color: #2d2d3a; border-radius: 10px;")
        graphs_layout.addWidget(self.priority_canvas)
        
        # Gráfico de evolução semanal (linha)
        self.trend_figure = Figure(figsize=(6, 4), facecolor="#2d2d3a")
        self.trend_canvas = FigureCanvas(self.trend_figure)
        self.trend_canvas.setStyleSheet("background-color: #2d2d3a; border-radius: 10px;")
        graphs_layout.addWidget(self.trend_canvas)
        
        self.content_layout.addLayout(graphs_layout)
        
        # ========== TABELA DE ALERTAS ==========
        alert_label = QLabel("⚠️ Pacientes com Alta Prioridade (Últimos 7 dias)")
        alert_label.setStyleSheet("font-size: 16px; font-weight: bold; margin-top: 10px;")
        self.content_layout.addWidget(alert_label)
        
        self.alerts_table = QTableWidget()
        self.alerts_table.setAlternatingRowColors(True)
        self.alerts_table.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self.alerts_table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.alerts_table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.alerts_table.setStyleSheet("QTableWidget { background-color: #2d2d3a; }")
        self.content_layout.addWidget(self.alerts_table)
        
        # Carregar dados reais
        self.load_dashboard_data()
    
    def create_card(self, title, value, color):
        card = QFrame()
        card.setStyleSheet(f"""
            QFrame {{
                background-color: #2d2d3a;
                border-radius: 15px;
                border-left: 5px solid {color};
            }}
        """)
        card.setFixedHeight(120)
        layout = QVBoxLayout(card)
        layout.setContentsMargins(15, 10, 15, 10)
        
        lbl_title = QLabel(title)
        lbl_title.setStyleSheet("font-size: 14px; color: #aaa;")
        layout.addWidget(lbl_title)
        
        lbl_value = QLabel(value)
        lbl_value.setStyleSheet(f"font-size: 32px; font-weight: bold; color: {color};")
        lbl_value.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(lbl_value)
        
        # Guardar referência para atualizar valor
        card.value_label = lbl_value
        return card
    
    def load_dashboard_data(self):
        """Busca dados dos serviços e atualiza dashboard"""
        try:
            # Buscar dados (assumindo que os serviços têm métodos apropriados)
            # Ajuste conforme sua implementação real
            total_patients = len(self.patient_service.get_all())
            # Pacientes críticos: prioridade 'Emergência' ou 'Urgente'
            all_triages = self.triage_service.get_all() if hasattr(self.triage_service, 'get_all') else []
            criticos = sum(1 for t in all_triages if t.priority in ['Emergência', 'Urgente'])
            # Consultas hoje (assumindo que AppointmentService existe)
            try:
                from services.appointment_service import AppointmentService
                app_service = AppointmentService()
                today = datetime.now().date()
                consultas_hoje = app_service.get_count_by_date(today)
            except:
                consultas_hoje = 0
            # Ocupação fictícia (pode vir de leitos)
            ocupacao = min(85, int(criticos * 2.5)) if criticos else 35
            
            # Atualizar cards
            self.card_total.value_label.setText(str(total_patients))
            self.card_criticos.value_label.setText(str(criticos))
            self.card_consultas.value_label.setText(str(consultas_hoje))
            self.card_ocupacao.value_label.setText(f"{ocupacao}%")
            
            # Gráfico de prioridades (baseado em triagens)
            priorities = ['Normal', 'Urgente', 'Emergência']
            counts = [0, 0, 0]
            for t in all_triages:
                if t.priority == 'Normal':
                    counts[0] += 1
                elif t.priority == 'Urgente':
                    counts[1] += 1
                elif t.priority == 'Emergência':
                    counts[2] += 1
            
            self.priority_figure.clear()
            ax1 = self.priority_figure.add_subplot(111)
            ax1.bar(priorities, counts, color=['#4CAF50', '#FFB74D', '#E63946'])
            ax1.set_title("Distribuição por Prioridade", color='white')
            ax1.set_ylabel("Quantidade", color='white')
            ax1.tick_params(colors='white')
            ax1.set_facecolor('#2d2d3a')
            self.priority_figure.patch.set_facecolor('#2d2d3a')
            self.priority_canvas.draw()
            
            # Gráfico de tendência semanal (últimos 7 dias)
            # Simula dados de atendimentos por dia
            dates = [(datetime.now() - timedelta(days=i)).strftime("%d/%m") for i in range(6, -1, -1)]
            daily_counts = [len([t for t in all_triages if t.created_at.date() == (datetime.now() - timedelta(days=i)).date()]) for i in range(6, -1, -1)]
            self.trend_figure.clear()
            ax2 = self.trend_figure.add_subplot(111)
            ax2.plot(dates, daily_counts, marker='o', color='#2C7DA0', linewidth=2)
            ax2.fill_between(dates, daily_counts, alpha=0.3, color='#2C7DA0')
            ax2.set_title("Atendimentos (últimos 7 dias)", color='white')
            ax2.set_xlabel("Data", color='white')
            ax2.set_ylabel("Quantidade", color='white')
            ax2.tick_params(colors='white')
            ax2.set_facecolor('#2d2d3a')
            self.trend_figure.patch.set_facecolor('#2d2d3a')
            self.trend_canvas.draw()
            
            # Tabela de alertas (pacientes críticos recentes)
            # Buscar triagens críticas dos últimos 7 dias com dados do paciente
            critical_triages = [t for t in all_triages if t.priority in ['Emergência', 'Urgente'] and t.created_at.date() >= (datetime.now() - timedelta(days=7)).date()]
            critical_triages = sorted(critical_triages, key=lambda x: x.created_at, reverse=True)[:10]
            
            self.alerts_table.setRowCount(len(critical_triages))
            self.alerts_table.setColumnCount(5)
            self.alerts_table.setHorizontalHeaderLabels(["Paciente", "Idade", "Prioridade", "Data", "Sintomas resumidos"])

            for i, triage in enumerate(critical_triages):
                patient = self.patient_service.get_by_id(triage.patient_id) if triage.patient_id else None
                patient_name = patient.name if patient else "N/A"
                age = str(patient.age) if patient else "?"
                # Cor da linha baseada na prioridade
                color = "#5a2a2a" if triage.priority == 'Emergência' else "#4a3a2a"
                self.alerts_table.setItem(i, 0, QTableWidgetItem(patient_name))
                self.alerts_table.setItem(i, 1, QTableWidgetItem(age))
                self.alerts_table.setItem(i, 2, QTableWidgetItem(triage.priority))
                self.alerts_table.setItem(i, 3, QTableWidgetItem(triage.created_at.strftime("%d/%m %H:%M")))
                symptoms_short = triage.symptoms[:50] + "..." if len(triage.symptoms) > 50 else triage.symptoms
                self.alerts_table.setItem(i, 4, QTableWidgetItem(symptoms_short))
                for j in range(5):
                    self.alerts_table.item(i, j).setBackground(QColor(color))

        except Exception as e:
            print(f"Erro ao carregar dashboard: {e}")
            # Valores padrão
            self.card_total.value_label.setText("0")
            self.card_criticos.value_label.setText("0")

    def clear_content(self):
        """Remove todos os widgets da área de conteúdo"""
        for i in reversed(range(self.content_layout.count())):
            widget = self.content_layout.itemAt(i).widget()
            if widget:
                widget.deleteLater()

    def open_module(self, module_name):
        """Abre a janela correspondente ao módulo"""
        try:
            window = None
            if module_name == "patients":
                window = PatientWindow(self.user_info, self)
            elif module_name == "doctors":
                window = DoctorWindow(self.user_info, self)
            elif module_name == "triage":
                window = TriageWindow(self.user_info, self)
            elif module_name == "records":
                window = MedicalRecordWindow(self.user_info, self)
            elif module_name == "reports":
                window = ReportsWindow(self.user_info, self)
            else:
                return
            if window is None:
                raise RuntimeError(f"Falha ao criar a janela do módulo: {module_name}")
            self._current_module_window = window
            self.hide()  # Esconde dashboard somente após a janela estar pronta
            window.show()
            window.destroyed.connect(lambda *args: self.on_module_closed())
        except Exception as e:
            import traceback
            traceback.print_exc()
            QMessageBox.critical(self, "Erro", f"Não foi possível abrir o módulo: {e}")
            self.show()
    
    def on_module_closed(self):
        """Quando o módulo é fechado, reexibe o dashboard e recarrega dados"""
        self._current_module_window = None
        self.show()
        self.load_dashboard_data()
    
    def logout(self):
        reply = QMessageBox.question(self, "Sair", "Deseja realmente sair do sistema?",
        QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No)
        if reply == QMessageBox.StandardButton.Yes:
            self.auth_service.logout()
            self.close()
            # Reabrir janela de login (assumindo que o main.py gerencia)
            from gui.windows.login_window import LoginWindow
            self.login_window = LoginWindow()
            self.login_window.show()