from flask import Flask, jsonify, request, abort
from typing import Dict, List, Any, Optional

app = Flask(__name__)

# Banco de dados em memória (simulado)
livros: List[Dict[str, Any]] = [
    {
        'id': 1,
        'titulo': 'O Senhor dos Anéis - A Sociedade do Anel',
        'autor': 'J.R.R Tolkien',
        'ano_publicacao': 1954
    },
    {
        'id': 2,
        'titulo': 'Harry Potter e a Pedra Filosofal',
        'autor': 'J.K Rowling',
        'ano_publicacao': 1997
    },
    {
        'id': 3,
        'titulo': 'Hábitos Atômicos',
        'autor': 'James Clear',
        'ano_publicacao': 2018
    },
]

# --- Funções auxiliares ---
def encontrar_livro_por_id(livro_id: int) -> Optional[Dict[str, Any]]:
    """Encontra um livro pelo ID."""
    for livro in livros:
        if livro['id'] == livro_id:
            return livro
    return None

def encontrar_indice_livro_por_id(livro_id: int) -> Optional[int]:
    """Encontra o índice de um livro pelo ID."""
    for indice, livro in enumerate(livros):
        if livro['id'] == livro_id:
            return indice
    return None

def validar_dados_livro(dados: Dict[str, Any], criar_novo: bool = False) -> tuple[bool, str]:
    """Valida os dados do livro."""
    campos_obrigatorios = ['titulo', 'autor']
    
    if criar_novo and 'id' not in dados:
        return False, "O campo 'id' é obrigatório para criar um novo livro"
    
    for campo in campos_obrigatorios:
        if campo not in dados or not dados[campo].strip():
            return False, f"O campo '{campo}' é obrigatório e não pode estar vazio"
    
    if criar_novo and dados['id'] <= 0:
        return False, "O ID deve ser um número positivo"
    
    return True, ""

# --- Rotas da API ---
@app.route('/livros', methods=['GET'])
def obter_livros():
    """Obtém todos os livros ou filtra por parâmetros de query."""
    # Adiciona suporte para filtragem
    autor = request.args.get('autor')
    ano = request.args.get('ano')
    
    livros_filtrados = livros
    
    if autor:
        livros_filtrados = [livro for livro in livros_filtrados 
                           if autor.lower() in livro['autor'].lower()]
    
    if ano:
        try:
            ano_int = int(ano)
            livros_filtrados = [livro for livro in livros_filtrados 
                               if livro.get('ano_publicacao') == ano_int]
        except ValueError:
            return jsonify({'erro': 'Parâmetro ano deve ser um número válido'}), 400
    
    return jsonify({
        'total': len(livros_filtrados),
        'livros': livros_filtrados
    })

@app.route('/livros/<int:livro_id>', methods=['GET'])
def obter_livro_por_id(livro_id: int):
    """Obtém um livro específico pelo ID."""
    livro = encontrar_livro_por_id(livro_id)
    
    if livro is None:
        return jsonify({'erro': f'Livro com ID {livro_id} não encontrado'}), 404
    
    return jsonify(livro)

@app.route('/livros', methods=['POST'])
def criar_livro():
    """Cria um novo livro."""
    dados = request.get_json()
    
    if not dados:
        return jsonify({'erro': 'Dados JSON são obrigatórios'}), 400
    
    valido, mensagem = validar_dados_livro(dados, criar_novo=True)
    if not valido:
        return jsonify({'erro': mensagem}), 400
    
    # Verifica se o ID já existe
    if encontrar_livro_por_id(dados['id']):
        return jsonify({'erro': f'Livro com ID {dados["id"]} já existe'}), 409
    
    # Adiciona campos opcionais com valores padrão
    livro_novo = {
        'id': dados['id'],
        'titulo': dados['titulo'].strip(),
        'autor': dados['autor'].strip(),
        'ano_publicacao': dados.get('ano_publicacao'),
        'genero': dados.get('genero'),
        'paginas': dados.get('paginas')
    }
    
    livros.append(livro_novo)
    
    return jsonify({
        'mensagem': 'Livro criado com sucesso',
        'livro': livro_novo
    }), 201

@app.route('/livros/<int:livro_id>', methods=['PUT'])
def atualizar_livro(livro_id: int):
    """Atualiza um livro existente."""
    dados = request.get_json()
    
    if not dados:
        return jsonify({'erro': 'Dados JSON são obrigatórios'}), 400
    
    indice = encontrar_indice_livro_por_id(livro_id)
    
    if indice is None:
        return jsonify({'erro': f'Livro com ID {livro_id} não encontrado'}), 404
    
    valido, mensagem = validar_dados_livro(dados)
    if not valido:
        return jsonify({'erro': mensagem}), 400
    
    # Atualiza apenas os campos fornecidos
    livro_atualizado = livros[indice].copy()
    campos_permitidos = ['titulo', 'autor', 'ano_publicacao', 'genero', 'paginas']
    
    for campo in campos_permitidos:
        if campo in dados:
            livro_atualizado[campo] = dados[campo].strip() if isinstance(dados[campo], str) else dados[campo]
    
    livros[indice] = livro_atualizado
    
    return jsonify({
        'mensagem': 'Livro atualizado com sucesso',
        'livro': livro_atualizado
    })

@app.route('/livros/<int:livro_id>', methods=['PATCH'])
def atualizar_parcialmente_livro(livro_id: int):
    """Atualiza parcialmente um livro (apenas campos fornecidos)."""
    dados = request.get_json()
    
    if not dados:
        return jsonify({'erro': 'Dados JSON são obrigatórios'}), 400
    
    indice = encontrar_indice_livro_por_id(livro_id)
    
    if indice is None:
        return jsonify({'erro': f'Livro com ID {livro_id} não encontrado'}), 404
    
    # Atualiza apenas os campos fornecidos
    campos_permitidos = ['titulo', 'autor', 'ano_publicacao', 'genero', 'paginas']
    
    for campo in campos_permitidos:
        if campo in dados:
            if dados[campo] is not None:
                livros[indice][campo] = dados[campo].strip() if isinstance(dados[campo], str) else dados[campo]
            else:
                # Remove o campo se for explicitamente null
                livros[indice].pop(campo, None)
    
    return jsonify({
        'mensagem': 'Livro atualizado parcialmente com sucesso',
        'livro': livros[indice]
    })

@app.route('/livros/<int:livro_id>', methods=['DELETE'])
def excluir_livro(livro_id: int):
    """Exclui um livro pelo ID."""
    indice = encontrar_indice_livro_por_id(livro_id)
    
    if indice is None:
        return jsonify({'erro': f'Livro com ID {livro_id} não encontrado'}), 404
    
    livro_removido = livros.pop(indice)
    
    return jsonify({
        'mensagem': 'Livro excluído com sucesso',
        'livro_removido': livro_removido
    }), 200

# --- Rota de saúde da API ---
@app.route('/health', methods=['GET'])
def health_check():
    """Endpoint para verificar se a API está funcionando."""
    return jsonify({
        'status': 'healthy',
        'total_livros': len(livros),
        'versao': '1.0.0'
    })

# --- Tratamento de erros ---
@app.errorhandler(404)
def not_found(error):
    return jsonify({'erro': 'Endpoint não encontrado'}), 404

@app.errorhandler(405)
def method_not_allowed(error):
    return jsonify({'erro': 'Método HTTP não permitido para este endpoint'}), 405

@app.errorhandler(500)
def internal_server_error(error):
    return jsonify({'erro': 'Erro interno do servidor'}), 500

# --- Documentação básica ---
@app.route('/', methods=['GET'])
def documentacao():
    """Fornece uma documentação básica da API."""
    return jsonify({
        'api': 'Gerenciamento de Livros',
        'versao': '1.0.0',
        'endpoints': {
            'GET /livros': 'Lista todos os livros (suporta filtros: ?autor=X&ano=Y)',
            'GET /livros/{id}': 'Obtém um livro específico',
            'POST /livros': 'Cria um novo livro',
            'PUT /livros/{id}': 'Atualiza completamente um livro',
            'PATCH /livros/{id}': 'Atualiza parcialmente um livro',
            'DELETE /livros/{id}': 'Remove um livro',
            'GET /health': 'Verifica saúde da API'
        }
    })

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)



#ESTE EXERCICIO FOI MOSTRADO NA AULA DO TRANSFORME-SE#