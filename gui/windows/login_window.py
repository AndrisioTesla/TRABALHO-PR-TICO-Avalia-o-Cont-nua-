import sys
from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QLineEdit,
    QPushButton, QMessageBox, QFrame
)
from PyQt6.QtCore import Qt, QPropertyAnimation, QEasingCurve, QSize
from PyQt6.QtGui import QFont, QLinearGradient, QPalette, QBrush, QColor, QIcon
from services.auth_service import AuthService
from gui.windows.dashboard_window import DashboardWindow

class AnimatedButton(QPushButton):
    """Botão com animação de hover (escurecimento suave)"""
    def __init__(self, text, parent=None):
        super().__init__(text, parent)
        self.animation = QPropertyAnimation(self, b"color")
        self.animation.setDuration(200)
        self.original_color = self.palette().buttonText().color()
        self.hover_color = QColor(200, 200, 200)
    
    def enterEvent(self, event):
        self.animation.stop()
        self.animation.setEndValue(self.hover_color)
        self.animation.start()
        super().enterEvent(event)
    
    def leaveEvent(self, event):
        self.animation.stop()
        self.animation.setEndValue(self.original_color)
        self.animation.start()
        super().leaveEvent(event)

class LoginWindow(QWidget):
    def __init__(self):
        super().__init__()
        self.auth_service = AuthService()
        self.setWindowTitle("SmartCare AI - Login")
        # Janela redimensionável, sem bordas padrão, fundo transparente
        self.setWindowFlags(Qt.WindowType.FramelessWindowHint)
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        self.setMinimumSize(400, 350)  # Tamanho mínimo confortável
        self.resize(550, 480)          # Tamanho inicial
        self.init_ui()
        self.center_window()
    
    def center_window(self):
        """Centraliza a janela na tela (respeitando o tamanho atual)"""
        screen = self.screen().geometry()
        x = (screen.width() - self.width()) // 2
        y = (screen.height() - self.height()) // 2
        self.move(x, y)
    
    def init_ui(self):
        # Layout principal (ocupa toda a janela)
        main_layout = QVBoxLayout()
        main_layout.setContentsMargins(10, 10, 10, 10)
        main_layout.setSpacing(0)
        
        # ==================== BARRA DE TÍTULO PERSONALIZADA ====================
        title_bar = QFrame()
        title_bar.setObjectName("title_bar")
        title_bar.setFixedHeight(40)
        title_bar.setStyleSheet("""
            QFrame#title_bar {
                background-color: rgba(20, 25, 35, 200);
                border-top-left-radius: 15px;
                border-top-right-radius: 15px;
            }
        """)
        title_layout = QHBoxLayout(title_bar)
        title_layout.setContentsMargins(15, 0, 10, 0)
        
        # Ícone e título da janela
        icon_label = QLabel("")
        icon_label.setStyleSheet("font-size: 18px;")
        title_label = QLabel("SmartCare AI Hospital")
        title_label.setStyleSheet("color: white; font-size: 14px; font-weight: bold;")
        title_layout.addWidget(icon_label)
        title_layout.addWidget(title_label)
        title_layout.addStretch()
        
        # Botão minimizar (opcional, mas útil)
        self.btn_minimize = QPushButton("─")
        self.btn_minimize.setFixedSize(30, 25)
        self.btn_minimize.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_minimize.setStyleSheet("""
            QPushButton {
                background-color: transparent;
                color: white;
                font-size: 16px;
                font-weight: bold;
                border: none;
                border-radius: 5px;
            }
            QPushButton:hover {
                background-color: rgba(255, 255, 255, 0.2);
            }
        """)
        self.btn_minimize.clicked.connect(self.showMinimized)
        
        # Botão fechar (sair)
        self.btn_close = QPushButton("✕")
        self.btn_close.setFixedSize(30, 25)
        self.btn_close.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_close.setStyleSheet("""
            QPushButton {
                background-color: transparent;
                color: white;
                font-size: 14px;
                font-weight: bold;
                border: none;
                border-radius: 5px;
            }
            QPushButton:hover {
                background-color: #E63946;
            }
        """)
        self.btn_close.clicked.connect(self.close_application)
        
        title_layout.addWidget(self.btn_minimize)
        title_layout.addWidget(self.btn_close)
        
        # ==================== CARD CENTRAL (CONTEÚDO) ====================
        card = QFrame()
        card.setObjectName("card")
        card.setStyleSheet("""
            QFrame#card {
                background-color: rgba(30, 30, 40, 230);
                border-bottom-left-radius: 20px;
                border-bottom-right-radius: 20px;
                border: 1px solid rgba(255, 255, 255, 0.1);
                border-top: none;
            }
        """)
        card_layout = QVBoxLayout(card)
        card_layout.setSpacing(20)
        card_layout.setContentsMargins(40, 30, 40, 30)
        
        # Título principal
        title = QLabel("Sistema de Gestão Hospitalar Inteligente")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        title.setWordWrap(True)  # Permite quebra de linha em redimensionamentos
        title.setStyleSheet("""
            font-size: 23px;
            font-weight: bold;
            color: white;
            margin-bottom: 4px;
        """)
        card_layout.addWidget(title)
        
        # Subtítulo
        subtitle = QLabel("SmartCare AI")
        subtitle.setAlignment(Qt.AlignmentFlag.AlignCenter)
        subtitle.setWordWrap(True)
        subtitle.setStyleSheet("font-size: 13px; color: #aaa; margin-bottom: 15px;")
        card_layout.addWidget(subtitle)
        
        # Campo de usuário
        user_layout = QHBoxLayout()
        user_icon = QLabel("👤")
        user_icon.setStyleSheet("font-size: 18px; background: transparent;")
        user_layout.addWidget(user_icon)
        
        self.txt_user = QLineEdit()
        self.txt_user.setPlaceholderText("Nome de utilizador")
        self.txt_user.setStyleSheet("""
            QLineEdit {
                background-color: rgba(50, 50, 65, 200);
                border: 1px solid #5a5a70;
                border-radius: 12px;
                padding: 10px 15px;
                font-size: 14px;
                color: white;
            }
            QLineEdit:focus {
                border: 1px solid #4CAF50;
            }
        """)
        user_layout.addWidget(self.txt_user)
        card_layout.addLayout(user_layout)
        
        # Campo de senha
        pass_layout = QHBoxLayout()
        pass_icon = QLabel("🔒")
        pass_icon.setStyleSheet("font-size: 18px; background: transparent;")
        pass_layout.addWidget(pass_icon)
        
        self.txt_pass = QLineEdit()
        self.txt_pass.setPlaceholderText("Palavra-passe")
        self.txt_pass.setEchoMode(QLineEdit.EchoMode.Password)
        self.txt_pass.setStyleSheet("""
            QLineEdit {
                background-color: rgba(50, 50, 65, 200);
                border: 1px solid #5a5a70;
                border-radius: 12px;
                padding: 10px 15px;
                font-size: 14px;
                color: white;
            }
            QLineEdit:focus {
                border: 1px solid #4CAF50;
            }
        """)
        pass_layout.addWidget(self.txt_pass)
        card_layout.addLayout(pass_layout)
        
        # Botão mostrar/ocultar senha
        self.show_pass_cb = QPushButton("👁️ Mostrar palavra-passe")
        self.show_pass_cb.setCursor(Qt.CursorShape.PointingHandCursor)
        self.show_pass_cb.setStyleSheet("""
            QPushButton {
                background: transparent;
                color: #aaa;
                font-size: 12px;
                text-align: left;
                border: none;
            }
            QPushButton:hover {
                color: white;
            }
        """)
        self.show_pass_cb.clicked.connect(self.toggle_password_visibility)
        card_layout.addWidget(self.show_pass_cb)
        
        # Frame para os dois botões (Entrar e Sair)
        buttons_frame = QHBoxLayout()
        buttons_frame.setSpacing(15)
        
        # Botão Entrar
        self.btn_login = QPushButton("ENTRAR")
        self.btn_login.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_login.setStyleSheet("""
            QPushButton {
                background-color: #2C7DA0;
                border-radius: 25px;
                padding: 12px;
                font-size: 15px;
                font-weight: bold;
                color: white;
                border: none;
            }
            QPushButton:hover {
                background-color: #1F5E7A;
            }
            QPushButton:pressed {
                background-color: #164B60;
            }
        """)
        self.btn_login.clicked.connect(self.do_login)
        buttons_frame.addWidget(self.btn_login)
        
        # Botão Sair
        self.btn_logout = QPushButton("SAIR")
        self.btn_logout.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_logout.setStyleSheet("""
            QPushButton {
                background-color: #6C757D;
                border-radius: 25px;
                padding: 12px;
                font-size: 15px;
                font-weight: bold;
                color: white;
                border: none;
            }
            QPushButton:hover {
                background-color: #5A6268;
            }
            QPushButton:pressed {
                background-color: #4E555B;
            }
        """)
        self.btn_logout.clicked.connect(self.close_application)
        buttons_frame.addWidget(self.btn_logout)
        
        card_layout.addLayout(buttons_frame)
        
        # Rodapé (versão)
        footer = QLabel("© 2026 SmartCare AI – Versão 2.0 | Instituto Politécnico UNIKIVI")
        footer.setAlignment(Qt.AlignmentFlag.AlignCenter)
        footer.setWordWrap(True)
        footer.setStyleSheet("color: #777; font-size: 10px; margin-top: 15px;")
        card_layout.addWidget(footer)
        
        # Adicionar tudo ao layout principal
        main_layout.addWidget(title_bar)
        main_layout.addWidget(card)
        self.setLayout(main_layout)
        
        # Aplicar fundo gradiente à janela (atrás do card)
        self.set_global_background()
    
    def set_global_background(self):
        """Define fundo gradiente que se adapta ao tamanho da janela"""
        gradient = QLinearGradient(0, 0, 0, self.height())
        gradient.setColorAt(0, QColor(15, 25, 45))
        gradient.setColorAt(1, QColor(30, 50, 80))
        palette = self.palette()
        palette.setBrush(QPalette.ColorRole.Window, QBrush(gradient))
        self.setPalette(palette)
    
    def resizeEvent(self, event):
        """Atualiza gradiente e mantém o card responsivo"""
        self.set_global_background()
        super().resizeEvent(event)
    
    def toggle_password_visibility(self):
        """Alterna a exibição da senha"""
        if self.txt_pass.echoMode() == QLineEdit.EchoMode.Password:
            self.txt_pass.setEchoMode(QLineEdit.EchoMode.Normal)
            self.show_pass_cb.setText("🙈 Ocultar palavra-passe")
        else:
            self.txt_pass.setEchoMode(QLineEdit.EchoMode.Password)
            self.show_pass_cb.setText("👁️ Mostrar palavra-passe")
    
    def do_login(self):
        username = self.txt_user.text().strip()
        password = self.txt_pass.text()
        if not username or not password:
            QMessageBox.warning(self, "Aviso", "Preencha utilizador e palavra-passe")
            return
        try:
            user = self.auth_service.login(username, password)
            self.dashboard = DashboardWindow(user)
            self.dashboard.show()
            self.close()
        except Exception as e:
            QMessageBox.critical(self, "Erro de autenticação", str(e))
            self.txt_pass.clear()
            self.txt_user.setFocus()
    
    def close_application(self):
        """Fecha completamente a aplicação"""
        reply = QMessageBox.question(
            self, "Sair",
            "Deseja realmente sair do sistema?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No
        )
        if reply == QMessageBox.StandardButton.Yes:
            self.close()

# Para teste directo (opcional)
if __name__ == "__main__":
    from PyQt6.QtWidgets import QApplication
    app = QApplication(sys.argv)
    window = LoginWindow()
    window.show()
    sys.exit(app.exec())