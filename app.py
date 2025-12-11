from flask import Flask, render_template, request, redirect, url_for, session, flash

app = Flask(__name__)
app.secret_key = 'sua_chave_secreta_aqui'

# PRODUTOS agora têm categorias e preços variados
app.config['PRODUTOS'] = {
    1: {'id': 1, 'nome': 'Camiseta Básica',   'preco': 29.90, 'categoria': 'Roupas', 'imagem_url': 'https://upload.wikimedia.org/wikipedia/commons/thumb/1/14/Product_sample_icon_picture.png/640px-Product_sample_icon_picture.png'},
    2: {'id': 2, 'nome': 'Tênis Casual',      'preco': 199.90, 'categoria': 'Calçados', 'imagem_url': 'https://upload.wikimedia.org/wikipedia/commons/thumb/1/14/Product_sample_icon_picture.png/640px-Product_sample_icon_picture.png'},
    3: {'id': 3, 'nome': 'Mochila',           'preco': 149.50, 'categoria': 'Acessórios', 'imagem_url': 'https://upload.wikimedia.org/wikipedia/commons/thumb/1/14/Product_sample_icon_picture.png/640px-Product_sample_icon_picture.png'},
    4: {'id': 4, 'nome': 'Boné',              'preco': 39.90, 'categoria': 'Acessórios', 'imagem_url': 'https://upload.wikimedia.org/wikipedia/commons/thumb/1/14/Product_sample_icon_picture.png/640px-Product_sample_icon_picture.png'},
    5: {'id': 5, 'nome': 'Calça Jeans',       'preco': 129.90, 'categoria': 'Roupas', 'imagem_url': 'https://upload.wikimedia.org/wikipedia/commons/thumb/1/14/Product_sample_icon_picture.png/640px-Product_sample_icon_picture.png'},
    6: {'id': 6, 'nome': 'Meias (3 pares)',   'preco': 19.00, 'categoria': 'Roupas', 'imagem_url': 'https://upload.wikimedia.org/wikipedia/commons/thumb/1/14/Product_sample_icon_picture.png/640px-Product_sample_icon_picture.png'},
    7: {'id': 7, 'nome': 'Carteira',          'preco': 69.90, 'categoria': 'Acessórios', 'imagem_url': 'https://upload.wikimedia.org/wikipedia/commons/thumb/1/14/Product_sample_icon_picture.png/640px-Product_sample_icon_picture.png'},
    8: {'id': 8, 'nome': 'Sandália',          'preco': 79.90, 'categoria': 'Calçados', 'imagem_url': 'https://upload.wikimedia.org/wikipedia/commons/thumb/1/14/Product_sample_icon_picture.png/640px-Product_sample_icon_picture.png'},
    9: {'id': 9, 'nome': 'Relógio',           'preco': 249.00, 'categoria': 'Acessórios', 'imagem_url': 'https://upload.wikimedia.org/wikipedia/commons/thumb/1/14/Product_sample_icon_picture.png/640px-Product_sample_icon_picture.png'},
}

# -----------------------
# Página principal (produtos) com filtro por categoria
# -----------------------
@app.route('/')
def index():
    produtos = app.config['PRODUTOS']
    # parâmetro de filtro ?categoria=Roupas
    categoria = request.args.get('categoria', None)
    if categoria and categoria != 'Todos':
        produtos_filtrados = {pid: p for pid, p in produtos.items() if p['categoria'] == categoria}
    else:
        produtos_filtrados = produtos

    # lista de categorias para o select
    categorias = sorted({p['categoria'] for p in produtos.values()})
    categorias.insert(0, 'Todos')

    return render_template('index.html', produtos=produtos_filtrados, categorias=categorias, categoria_selecionada=categoria)

# -----------------------
# Adicionar ao carrinho com quantidade
# Carrinho guardado na session como dict: { "<produto_id>": quantidade, ... }
# (usamos string para a chave porque session é serializado em JSON)
# -----------------------
@app.route('/adicionar/<int:produto_id>', methods=['POST'])
def adicionar_ao_carrinho(produto_id):
    produtos = app.config['PRODUTOS']
    if produto_id not in produtos:
        flash('Produto inválido.')
        return redirect(url_for('index'))

    try:
        quantidade = int(request.form.get('quantidade', 1))
    except ValueError:
        quantidade = 1
    if quantidade < 1:
        quantidade = 1

    carrinho = session.get('carrinho', {})  # dict: produto_id(str) -> quantidade
    key = str(produto_id)
    carrinho[key] = carrinho.get(key, 0) + quantidade
    session['carrinho'] = carrinho

    flash(f'{quantidade}x "{produtos[produto_id]["nome"]}" adicionado(s) ao carrinho!')
    return redirect(url_for('index'))

# -----------------------
# Ver carrinho: montamos uma lista de itens com subtotal e total
# -----------------------
@app.route('/carrinho')
def carrinho():
    produtos = app.config['PRODUTOS']
    sess_carrinho = session.get('carrinho', {})  # dict com chaves string
    itens = []
    total = 0.0
    for pid_str, quantidade in sess_carrinho.items():
        pid = int(pid_str)
        prod = produtos.get(pid)
        if not prod:
            continue
        subtotal = prod['preco'] * quantidade
        itens.append({
            'id': pid,
            'nome': prod['nome'],
            'preco': prod['preco'],
            'quantidade': quantidade,
            'subtotal': subtotal,
        })
        total += subtotal

    return render_template('carrinho.html', itens=itens, total=total)

# -----------------------
# Remover um produto do carrinho
# -----------------------
@app.route('/remover/<int:produto_id>', methods=['POST'])
def remover_do_carrinho(produto_id):
    carrinho = session.get('carrinho', {})
    key = str(produto_id)
    if key in carrinho:
        del carrinho[key]
        session['carrinho'] = carrinho
        flash('Produto removido do carrinho!')
    else:
        flash('Produto não encontrado no carrinho.')
    return redirect(url_for('carrinho'))

# -----------------------
# Atualizar quantidade de um produto (vindo do carrinho)
# -----------------------
@app.route('/atualizar/<int:produto_id>', methods=['POST'])
def atualizar_quantidade(produto_id):
    try:
        nova_qtd = int(request.form.get('quantidade', 1))
    except ValueError:
        nova_qtd = 1
    if nova_qtd < 1:
        # remove se a quantidade for menor que 1
        return redirect(url_for('remover_do_carrinho', produto_id=produto_id))

    carrinho = session.get('carrinho', {})
    key = str(produto_id)
    if key in carrinho:
        carrinho[key] = nova_qtd
        session['carrinho'] = carrinho
        flash('Quantidade atualizada.')
    else:
        flash('Produto não encontrado no carrinho.')
    return redirect(url_for('carrinho'))

# -----------------------
# Limpar todo o carrinho
# -----------------------
@app.route('/limpar_carrinho', methods=['POST'])
def limpar_carrinho():
    session['carrinho'] = {}
    flash('Carrinho limpo.')
    return redirect(url_for('carrinho'))

# -----------------------
# Página Sobre
# -----------------------
@app.route('/sobre')
def sobre():
    return render_template('sobre.html')

if __name__ == '__main__':
    app.run(debug=True)
