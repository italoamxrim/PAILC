import requests
from googletrans import Translator
import time

def buscar_tags_comuns():
    print("Iniciando busca no OpenStreetMap (TagInfo)...")

    chaves_interesse = ['amenity', 'shop']
    termos_coletados = set()

    for chave in chaves_interesse:
        url = f"https://taginfo.openstreetmap.org/api/4/key/values?key={chave}&sort=count&order=desc&rp=50"

        try:
            headers = {'User-Agent': "PAILC_Translation_Script/1.0"}
            resposta = requests.get(url, headers).json

            for item in resposta.get('data', []):
                valor = item.get('value')
                
                if valor and not valor.isdigit() and "_" not in valor[0]:
                    termos_coletados.add(valor)

        except Exception as e:
            print(f"Erro ao buscar dados para a chave {chave}: {e}")

    return sorted(list(termos_coletados))

def gerar_arquivo_mapeamento():
    tradutor = Translator()
    termos = buscar_tags_comuns()

    print(f"Foram encontrados {len(termos)} termos únicos.")
    print("Iniciando tradução...")

    dicionario_traducoes = {}

    for i, termo in enumerate(termos):
        termo_limpo = termo.replace("_", " ")

        try:
            traducao = tradutor.translate(termo_limpo, src='en', dest='pt')
            
            match termo:
                case "fast_food": termo_traduzido = "Fast Food"
                case "pub": termo_traduzido = "Pub"
                case "bar": termo_traduzido = "Bar"
                case _: traducao.text.capitalize()

            dicionario_traducoes[termo] = termo_traduzido

            print(f"[ {i + 1} / {len(termos)} ] Traduzido: {termo} -> {termo_traduzido}")

        except Exception as e:
            dicionario_traducoes[termo] = termo_limpo.capitalize()
            
            print(f"[ {i + 1} / {len(termos)} ] Falha ao traduzir '{termo}', usando fallback. Erro: {e}")
        
        time.sleep(0.5)