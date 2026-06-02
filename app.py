from flask import Flask, request, jsonify
from flask_cors import CORS
from database import db
from models import Usuario
from pegar_dados import buscar_locais_proximos

app = Flask(__name__)
CORS(app)

app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///pailc.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db.init_app(app)

with app.app_context():
    db.create_all()

@app.route('/api/cadastrar', methods=['POST'])
def cadastrar_usuario():
    dados = request.json

    novo_cadastro = Usuario(
        nome = dados.get('nome'),
        email = dados.get('email'),
        telefone = dados.get('telefone'),
        tipo_negocio = 'Outros'
    )
    novo_cadastro.gerar_senha_hash(dados.get('senha'))

    db.session.add(novo_cadastro)
    db.session.commit()
    return jsonify({'mensagem': 'Sucesso!'})

@app.route('/api/login', methods=['POST'])
def realizar_login():
    login_digitado = request.json
    email = login_digitado.get('email')
    senha = login_digitado.get('senha')

    usuario = None
    if email and senha:
        usuario: Usuario = Usuario.query.filter_by(email=email).first()
    
    if usuario and usuario.verificar_senha(senha=senha):
        return jsonify({
            'usuario': {
                'id': f'{usuario.id}',
                'nome': f'{usuario.nome}',
                'email': f'{usuario.email}',
                'telefone': f'{usuario.telefone}',
                'tipo_negocio': f'{usuario.tipo_negocio if usuario.tipo_negocio else 'Outros'}'
            }
        }), 200
    
    else:
        return jsonify({'erro': "email ou senha invalidos"}), 401

@app.route('/api/analisar-local', methods=['POST'])
def analisar_local():
    dados = request.json
    cep = dados.get('cep')
    tipo_negocio = dados.get('tipo_negocio', 'Outros')

    resultado = buscar_locais_proximos(cep)

    if "erro" in resultado:
        return jsonify(resultado), 400
    
    locais = resultado.get('locais_proximos', [])
    quantidade_locais = len(locais)

    score = min(quantidade_locais * 5, 100)
    
    resultado['score'] = score
    resultado['cor_score'] = 'verde' if score > 70 else ('amarelo' if score > 30 else 'vermelho')
    resultado['recomendacao'] = f"Encontrados {quantidade_locais} estabelecimentos"
    resultado['negocios_relevantes'] = [loc for loc in locais if str(loc['tipo']).lower() == tipo_negocio.lower()]
    resultado['negocios_gerais'] = [loc for loc in locais if str(loc['tipo']).lower() != tipo_negocio.lower()]

    return jsonify(resultado)

if __name__ == '__main__':
    app.run(debug=True, port=5000)