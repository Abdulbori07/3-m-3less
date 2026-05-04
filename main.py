import sys
from PyQt6.QtWidgets import (
    QApplication, QWidget, QVBoxLayout, QLabel,
    QLineEdit, QPushButton, QTableWidget,
    QTableWidgetItem
)

from sqlalchemy import create_engine, Column, Integer, String
from sqlalchemy.orm import sessionmaker, declarative_base

engine = create_engine("sqlite:///users.db")
Session = sessionmaker(bind=engine)
session = Session()
Base = declarative_base()


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True)
    username = Column(String, unique=True)
    password = Column(String)
    role = Column(String, default="employee")


Base.metadata.create_all(engine)

if not session.query(User).filter_by(username="admin").first():
    admin = User(username="admin", password="1234", role="admin")
    session.add(admin)
    session.commit()


class LoginWindow(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Login")

        self.layout = QVBoxLayout()

        self.username_input = QLineEdit()
        self.username_input.setPlaceholderText("Username")

        self.password_input = QLineEdit()
        self.password_input.setPlaceholderText("Password")

        self.login_btn = QPushButton("Login")
        self.login_btn.clicked.connect(self.login)

        self.status = QLabel("")

        self.layout.addWidget(self.username_input)
        self.layout.addWidget(self.password_input)
        self.layout.addWidget(self.login_btn)
        self.layout.addWidget(self.status)

        self.setLayout(self.layout)

    def login(self):
        username = self.username_input.text()
        password = self.password_input.text()

        user = session.query(User).filter_by(
            username=username,
            password=password
        ).first()

        if user:
            self.status.setText("Success")

            if user.role == "admin":
                self.admin_panel = AdminPanel()
                self.admin_panel.show()
            else:
                self.employee_panel = EmployeePanel()
                self.employee_panel.show()

            self.close()
        else:
            self.status.setText("Wrong login or password")


class AdminPanel(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Admin Panel")

        self.layout = QVBoxLayout()

        self.label = QLabel("Users list")

        self.table = QTableWidget()

        self.load_users()

        self.layout.addWidget(self.label)
        self.layout.addWidget(self.table)

        self.setLayout(self.layout)

    def load_users(self):
        users = session.query(User).all()

        self.table.setRowCount(len(users))
        self.table.setColumnCount(3)
        self.table.setHorizontalHeaderLabels(["ID", "Username", "Role"])

        for row, user in enumerate(users):
            self.table.setItem(row, 0, QTableWidgetItem(str(user.id)))
            self.table.setItem(row, 1, QTableWidgetItem(user.username))
            self.table.setItem(row, 2, QTableWidgetItem(user.role))


class EmployeePanel(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Employee Panel")

        layout = QVBoxLayout()
        layout.addWidget(QLabel("Welcome, employee"))

        self.setLayout(layout)


if __name__ == "__main__":
    app = QApplication(sys.argv)

    window = LoginWindow()
    window.show()

    sys.exit(app.exec())