from PyQt6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QLabel,
    QPushButton, QTableWidget, QTableWidgetItem, QLineEdit,
    QMessageBox, QHeaderView, QAbstractItemView, QInputDialog
)
from services.doctor_service import DoctorService

class DoctorWindow(QMainWindow):
    def __init__(self, user_info, dashboard=None):
        super().__init__()
        self.user_info = user_info
        self.dashboard = dashboard
        self.doctor_service = DoctorService()
        self.setWindowTitle("SmartCare AI - Gestão de Médicos")
        self.setGeometry(200, 200, 1000, 600)
        self.init_ui()
        self.load_doctors()

    def init_ui(self):
        central = QWidget()
        self.setCentralWidget(central)
        layout = QVBoxLayout(central)
        
        title = QLabel("👨‍⚕️ Lista de Médicos")
        title.setStyleSheet("font-size: 20px; font-weight: bold;")
        layout.addWidget(title)
        
        toolbar = QHBoxLayout()
        self.btn_add = QPushButton("➕ Adicionar")
        self.btn_add.clicked.connect(self.add_doctor)
        self.btn_edit = QPushButton("✏️ Editar")
        self.btn_edit.clicked.connect(self.edit_doctor)
        self.btn_delete = QPushButton("🗑️ Excluir")
        self.btn_delete.clicked.connect(self.delete_doctor)
        toolbar.addWidget(self.btn_add)
        toolbar.addWidget(self.btn_edit)
        toolbar.addWidget(self.btn_delete)
        toolbar.addStretch()
        layout.addLayout(toolbar)

        self.table = QTableWidget()
        self.table.setColumnCount(5)
        self.table.setHorizontalHeaderLabels(["ID", "Nome", "Especialidade", "ORMED", "Telefone"])
        self.table.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        layout.addWidget(self.table)

        self.btn_back = QPushButton("🔙 Voltar")
        self.btn_back.clicked.connect(self.go_back)
        layout.addWidget(self.btn_back)

    def load_doctors(self):
        """Atualiza a tabela com os médicos do banco"""
        doctors = self.doctor_service.get_all()
        self.table.setRowCount(len(doctors))
        for row, d in enumerate(doctors):
            self.table.setItem(row, 0, QTableWidgetItem(str(d.id)))
            self.table.setItem(row, 1, QTableWidgetItem(d.name))
            self.table.setItem(row, 2, QTableWidgetItem(d.specialty or ""))
            self.table.setItem(row, 3, QTableWidgetItem(d.crm or ""))
            self.table.setItem(row, 4, QTableWidgetItem(d.phone or ""))

    def add_doctor(self):
        """Adiciona um novo médico através de diálogos"""
        name, ok1 = QInputDialog.getText(self, "Adicionar Médico", "Nome completo:")
        if not ok1 or not name.strip():
            return
        
        specialty, ok2 = QInputDialog.getText(self, "Adicionar Médico", "Especialidade:")
        if not ok2:
            return
        
        ormed, ok3 = QInputDialog.getText(self, "Adicionar Médico", "ORMED:")
        if not ok3:
            return
        
        phone, ok4 = QInputDialog.getText(self, "Adicionar Médico", "Telefone:")
        if not ok4:
            return
        
        try:
            data = {
                "name": name.strip(),
                "specialty": specialty.strip(),
                "ormed": ormed.strip(),
                "phone": phone.strip()
            }
            self.doctor_service.create_doctor(data)
            QMessageBox.information(self, "Sucesso", "Médico adicionado com sucesso!")
            self.load_doctors()
        except Exception as e:
            QMessageBox.critical(self, "Erro", f"Não foi possível adicionar: {str(e)}")

    def edit_doctor(self):
        """Edita o médico selecionado na tabela"""
        selected = self.table.currentRow()
        if selected < 0:
            QMessageBox.warning(self, "Aviso", "Selecione um médico para editar.")
            return
        
        doctor_id = int(self.table.item(selected, 0).text())
        doctor = self.doctor_service.get_by_id(doctor_id)
        if not doctor:
            QMessageBox.warning(self, "Erro", "Médico não encontrado.")
            return
        
        # Diálogos pré-preenchidos
        name, ok1 = QInputDialog.getText(self, "Editar Médico", "Nome:", text=doctor.name)
        if not ok1:
            return
        specialty, ok2 = QInputDialog.getText(self, "Editar Médico", "Especialidade:", text=doctor.specialty or "")
        if not ok2:
            return
        ormed, ok3 = QInputDialog.getText(self, "Editar Médico", "ORMED:", text=doctor.ormed or "")
        if not ok3:
            return
        phone, ok4 = QInputDialog.getText(self, "Editar Médico", "Telefone:", text=doctor.phone or "")
        if not ok4:
            return
        
        try:
            data = {
                "name": name.strip(),
                "specialty": specialty.strip(),
                "ormed": ormed.strip(),
                "phone": phone.strip()
            }
            self.doctor_service.update_doctor(doctor_id, data)
            QMessageBox.information(self, "Sucesso", "Médico atualizado com sucesso!")
            self.load_doctors()
        except Exception as e:
            QMessageBox.critical(self, "Erro", f"Erro ao atualizar: {str(e)}")

    def delete_doctor(self):
        """Remove o médico selecionado após confirmação"""
        selected = self.table.currentRow()
        if selected < 0:
            QMessageBox.warning(self, "Aviso", "Selecione um médico para excluir.")
            return
        
        doctor_id = int(self.table.item(selected, 0).text())
        doctor_name = self.table.item(selected, 1).text()
        
        confirm = QMessageBox.question(
            self, "Confirmar exclusão",
            f"Deseja realmente excluir o médico '{doctor_name}'?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )
        if confirm == QMessageBox.StandardButton.Yes:
            try:
                self.doctor_service.delete_doctor(doctor_id)
                QMessageBox.information(self, "Sucesso", "Médico excluído com sucesso!")
                self.load_doctors()
            except Exception as e:
                QMessageBox.critical(self, "Erro", f"Erro ao excluir: {str(e)}")

    def go_back(self):
        """Volta para o dashboard"""
        if self.dashboard:
            self.dashboard.show()
        self.close()