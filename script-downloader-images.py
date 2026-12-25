import json
import os
import re
import time
import unicodedata
import requests

# Configurações
API_KEY = os.getenv("PIXABAY_API_KEY", "36124721-d677ca1527ec76f36933d7b36")
ARQUIVO_TXT = "product_names.txt"
PASTA_SAIDA = "static/imagens/lojas/produtos"
ARQUIVO_MAPA = "mapeamento_produtos.json"
DELAY_SEGUNDOS = 0.7  # Pixabay permite até 100 req/minuto (~1.6 req/s)

os.makedirs(PASTA_SAIDA, exist_ok=True)


def gerar_slug(texto: str) -> str:
    """Gera um nome de arquivo seguro baseado no nome original do produto."""
    nfkd = unicodedata.normalize("NFKD", texto)
    sem_acento = "".join(c for c in nfkd if not unicodedata.combining(c))
    return re.sub(r"[^a-zA-Z0-9]+", "_", sem_acento.lower()).strip("_")


def limpar_termo_busca(nome_produto: str) -> str:
    """
    Remove categoria após '-', medidas, unidades, doses e modelos genéricos
    para melhorar a precisão na busca do Pixabay.
    """
    termo = re.split(r"\s+-\s+", nome_produto)[0]

    padroes_remover = [
        r"\b\d+(?:[.,]\d+)?\s*(?:kg|g|mg|ml|l|mm|m|cm|w|v|a|ah|cp|un)\b",
        r"\b\d+/\d+\s*r\d+\b",
        r"\b\d+w\d+\b",
        r"\bdot\d+\b",
        r"\b\d+°\b",
        r"\b\d+['\"]\b",
        r"\b[a-zA-Z]\b",
        r"\bultra\b",
    ]
    for padrao in padroes_remover:
        termo = re.sub(padrao, "", termo, flags=re.IGNORECASE)

    termo = re.sub(r"\s+", " ", termo).strip()
    return termo if termo else nome_produto.strip()


def buscar_imagem_pixabay(query: str) -> str | None:
    """Consulta a API do Pixabay e retorna a URL da 1ª imagem."""
    url = "https://pixabay.com/api/"
    params = {
        "key": API_KEY,
        "q": query,
        "lang": "pt",
        "image_type": "photo",
        "safesearch": "true",
        "per_page": 3,
        "page": 1,
    }

    resp = requests.get(url, params=params, timeout=15)

    if resp.status_code == 429:
        print("  [!] Rate limit atingido (429). Aguardando 60s...")
        time.sleep(60)
        resp = requests.get(url, params=params, timeout=15)

    resp.raise_for_status()
    dados = resp.json()
    hits = dados.get("hits", [])

    if not hits:
        return None

    # webformatURL tem largura de 640px (ideal para cards de produtos e leve)
    return hits[0].get("webformatURL") or hits[0].get("largeImageURL")


def baixar_arquivo(url: str, caminho_destino: str) -> None:
    """Faz o download binário da imagem."""
    resp = requests.get(url, timeout=20)
    resp.raise_for_status()
    with open(caminho_destino, "wb") as f:
        f.write(resp.content)


def main():
    if not API_KEY or API_KEY == "COLE_SUA_API_KEY_AQUI":
        raise ValueError("Configure sua PIXABAY_API_KEY antes de executar.")

    with open(ARQUIVO_TXT, "r", encoding="utf-8") as f:
        produtos = [linha.strip() for linha in f if linha.strip()]

    print(f"Total de produtos carregados: {len(produtos)}\n")

    nao_encontrados = []
    mapeamento = {}

    for idx, produto in enumerate(produtos, start=1):
        nome_arquivo = f"{gerar_slug(produto)}.jpg"
        caminho_final = os.path.join(PASTA_SAIDA, nome_arquivo)

        if os.path.exists(caminho_final):
            print(f"[{idx}/{len(produtos)}] Já existe: {nome_arquivo}")
            mapeamento[produto] = nome_arquivo
            continue

        termo_busca = limpar_termo_busca(produto)
        print(f"[{idx}/{len(produtos)}] '{produto}' -> buscando: '{termo_busca}'")

        try:
            url_img = buscar_imagem_pixabay(termo_busca)

            # Fallback: tenta apenas a primeira palavra se a busca composta falhar
            if not url_img and len(termo_busca.split()) > 1:
                primeira_palavra = termo_busca.split()[0]
                print(f"  -> Tentando termo mais amplo: '{primeira_palavra}'")
                time.sleep(DELAY_SEGUNDOS)
                url_img = buscar_imagem_pixabay(primeira_palavra)

            if url_img:
                baixar_arquivo(url_img, caminho_final)
                print(f"  [OK] Salvo em: {nome_arquivo}")
                mapeamento[produto] = nome_arquivo
            else:
                print(f"  [X] Nenhuma imagem encontrada para: {produto}")
                nao_encontrados.append(produto)
                mapeamento[produto] = None

        except Exception as e:
            print(f"  [ERRO] Falha em '{produto}': {e}")
            nao_encontrados.append(produto)
            mapeamento[produto] = None

        time.sleep(DELAY_SEGUNDOS)

    with open(ARQUIVO_MAPA, "w", encoding="utf-8") as f:
        json.dump(mapeamento, f, ensure_ascii=False, indent=2)

    if nao_encontrados:
        with open("nao_encontrados.txt", "w", encoding="utf-8") as f:
            f.write("\n".join(nao_encontrados))
        print(f"\nConcluído. {len(nao_encontrados)} itens sem imagem salvos em 'nao_encontrados.txt'.")
    else:
        print("\nConcluído com 100% de sucesso!")


if __name__ == "__main__":
    main()
