from sqlalchemy import Column, Integer, String
from database import db
from werkzeug.security import generate_password_hash, check_password_hash

class Usuario(db.Model):
    __tablename__ = 'usuario'

    id = Column(Integer, primary_key=True)
    nome = Column(String(100))
    email = Column(String(100), unique=True, nullable=False)
    telefone = Column(String(100))
    senha_hash = Column(String(255), nullable=False)
    tipo_negocio = Column(String(100))

    def gerar_senha_hash(self, senha):
        self.senha_hash = generate_password_hash(senha)
    
    def verificar_senha(self, senha):
        return check_password_hash(self.senha_hash, senha)