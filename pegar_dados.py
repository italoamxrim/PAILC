import requests

# nomenclaturas para endereco
LOGRADOURO = "logradouro"
BAIRRO = "bairro"
LOCALIDADE = "localidade"

# Nominatim exige um 'User-Agent' proprio para evitar bloqueios
email_user_agent = "zeroexnihil@gmail.com"

# raio de busca
RAIO_BUSCA = 500

def buscar_endereco(cep):
    cep_limpo = str(cep).replace("-", "").replace(".", "")

    if len(cep_limpo) != 8:
        return {"erro": "CEP de tamanho invalido!"}

    url_viacep = f"https://viacep.com.br/ws/{cep_limpo}/json/"
    resp_cep = requests.get(url_viacep).json()

    if "erro" in resp_cep:
        return {"erro": "CEP não encontrado!"}
    
    return f"{resp_cep[LOGRADOURO]}, {resp_cep[BAIRRO]}, {resp_cep[LOCALIDADE]}"

def buscar_coordenadas_geograficas(endereco):
    if isinstance(endereco, dict) and "erro" in endereco:
        return endereco

    headers = {'User-Agent': f"PAILC_Contact: {email_user_agent}"}
    params = {
        'format': 'json',
        'q': endereco,
        'limit': 1
    }
    url_nominatim = f"https://nominatim.openstreetmap.org/search"

    try:
        resp = requests.get(url_nominatim, headers=headers, params=params, timeout=10).json()

        if not resp:
            return {'erro': "Coordenadas não encontradas!"}
        
        lat = float(resp[0]['lat'])
        lng = float(resp[0]['lon'])

        return (lat, lng)

    except Exception as e:
        return {'erro': f"Erro no Nominatim. {e}"}

def buscar_locais_proximos(cep):
    endereco_encontrado = buscar_endereco(cep)
    coord_geo = buscar_coordenadas_geograficas(endereco_encontrado)

    if isinstance(coord_geo, dict) and "erro" in coord_geo:
        return coord_geo

    latitude, longitude = coord_geo

    query_overpass = f"""
    [out:json];
    (
        node["amenity"](around:{RAIO_BUSCA}, {latitude}, {longitude});
        node["shop"](around:{RAIO_BUSCA}, {latitude}, {longitude});
    );
    out body;
    """

    url_overpass = "https://overpass-api.de/api/interpreter"

    headers = {'User-Agent': f"PAILC_Contact: {email_user_agent}"}
    try: 
        resposta = requests.post(url_overpass, data={'data': query_overpass}, headers=headers, timeout=15)
        
        if resposta.status_code != 200:
            return {'erro': f"Overpass retornou status '{resposta.status_code}'. Servidor instavel ou bloqueado."}

        resposta_overpass = resposta.json()

        locais = []
        for item in resposta_overpass.get('elements', []):
            tags = item.get('tags', {})
            nome = tags.get('name', 'Sem nome')
            tipo = tags.get('amenity') or tags.get('shop')
            locais.append({'nome': nome, 'tipo': tipo, 'distancia': 100})
        
        return {
            'lat': latitude,
            'lng': longitude,
            'endereco': endereco_encontrado,
            'locais_proximos': locais
        }
    except Exception as e :
        return {'erro': f"Erro no Overpass: {e}"}

if __name__ == "__main__":
    result_BuscarEndereco = buscar_endereco(cep=13040075)
    print(result_BuscarEndereco)
    result_BuscarCoordGeo = buscar_coordenadas_geograficas(result_BuscarEndereco)
    print(result_BuscarCoordGeo)
    result_BuscarLocaisProximos = buscar_locais_proximos(cep=13040075)
    print(result_BuscarLocaisProximos)