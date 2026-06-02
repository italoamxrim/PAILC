from database import db
from models import AnaliseLocal


def salvar_analise(
        resultado,
        cep,
        tipo_negocio,
        score,
        quantidade_locais,
        usuario_id=None
):
    try:

        nova_analise = AnaliseLocal(
            usuario_id=usuario_id,

            cep=cep,

            endereco=resultado.get('endereco'),

            latitude=str(resultado.get('lat')),

            longitude=str(resultado.get('lng')),

            tipo_negocio=tipo_negocio,

            score=score,

            cor_score=resultado.get('cor_score'),

            recomendacao=resultado.get('recomendacao'),

            quantidade_locais=quantidade_locais
        )

        db.session.add(nova_analise)

        db.session.commit()

        return nova_analise

    except Exception as erro:

        db.session.rollback()

        raise erro