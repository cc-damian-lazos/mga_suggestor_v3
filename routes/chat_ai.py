import os
import json
from typing import List
from pathlib import Path

from langchain_chroma import Chroma
from langchain.schema import Document
from langchain.prompts import PromptTemplate
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_community.document_loaders import JSONLoader
from flask import Blueprint, render_template, jsonify, request
from langchain.chains import LLMChain

from llm.model import model
from llm.db import chroma_db
from llm.functions import get_mga_data_from_files, create_documents_from_mga_data

blp = Blueprint('chat_ai', __name__)

@blp.route('/chat-window', methods=['GET'])
def chat_window():
    return render_template('index.html')

@blp.route('/chat', methods=['POST'])
def chat_to_llm():
    user_message = request.json['user_message']
    
    mga_names_list = '''
    - AmWins
    - A-One RRG
    - Empire Underwriters
    - Next Wave
    - RPS
    '''
    
    mga_name_prompt = '''
    Quiero que uses este mensaje del usuario: {question}
    Y detectes cual nombre de agencia MGA es a la que se esta haciendo referencia de 
    acuerdo a los que estan escritos en esta lista: {context}
    
    Quiero que me devuelvas el nombre que detectaste pero tal como viene en la lista de 
    nombres que te di anteriormente y en letras minusculas. Debes darme solamente el 
    nombre sin nunguna clase de texto adicional, caracter, espacio o simbolo que no sea 
    parte del nombre tal y como esta escrito en la estructura del nombre segun la lista de
    nombres que te di anteriormente. Debes considerar que el usuario puede no llegar a
    escribir el nombre de la agencia MGA tal y como lo tienes en la lista por lo que
    deberas realizar un analisis de semejansas sencillo. Sujetate a los siguientes ejemplos:
    
    Ejemplo 1
    mensaje de usuario: Dime en que estados cotiza amwins
    nombre en la lista: AmWins
    respuesta final deseada: amwins
    
    Ejemplo 2
    mensaje de usuario: a one acepta drivers mexicanos?
    nombre en la lista: A-One RRG
    respuesta final deseada: a-one rrg
    
    Reitero, quiero que me respondas unicamente con el nombre de la mga tal y como esta en 
    la lista y escrito en minusculas sin ninguna clase de texto adicional de tu parte.
    
    Si no encuentras ninguna referencia del nombre de la MGA con los nombres en tu lista
    entonces debes responder diciendo que no tienes informacion de esa MGA en tu base de
    datos.
    '''
    
    prompt = PromptTemplate(
        input_variables=['context', 'question'],
        template=mga_name_prompt)
    
    mga_name_chain = LLMChain(llm=model, prompt=prompt)
    mga_name = mga_name_chain.run({'context': mga_names_list, 'question': user_message})
    print(f'ESTE ES EL NOMBRE DE LA MGA RECONOCIDA: {mga_name}')
    
    
    relevant_vectors = chroma_db._collection.get(
        where={"mga": mga_name}
    )
    
    texts = relevant_vectors['documents']
    ## metadatas = relevant_vectors['metadatas']
    context = '\n\n'.join(texts)
    
    print(f'PREGUNTA DEL USER: {user_message}')
    print(f'ESTOS SON LOS RELEVANT VECTORS: {texts}')
    print(f'CONTEXTO PASADO A LA AI: {context}')
    
#     prompt = PromptTemplate(
#     input_variables=['context', 'question'],
#     template=(
#         '''Usa solo esta información: {context}\n
#         Y con ella responde a la pregunta: {question}. 
#         Toma en cuenta que el contexto es un json de información por lo que debes
#         considerar la siguiente guía para saber cómo interpretar las propiedades
#         del json para resolver eficientemente las preguntas del usuario.
        
#         "mga": con este campo vas a responder a preguntas que pidan el nombre de la
#         MGA, por ejemplo; ¿Cuál es el nombre de la MGA?
        
#         "generales": Con este campo vas a responder preguntas que tengan que ver
#         directamente con la MGA a la que se refiere el usuario. No la debes confundir
#         con los requisitos de las aseguradoras que hay en la sección "aseguradoras".
        
#         "generales.estados_de_acceso": Con este campo responderás preguntas que pidan
#         los estados en los que puede cotizar la MGA especificada por el usuario, por
#         ejemplo; ¿En qué estados puede cotizar AmWins? ¿Progressive puede cotizar en Texas?,
#         y semejantes.
        
#         "generales.opciones_para_cotizar": Con este campo responderás preguntas que
#         pidan saber los nombres de las compañías aseguradoras con las que puede cotizar
#         la MGA especificada por el usuario, por ejemplo: ¿Con qué compañías puede cotizar
#         RPS? ¿AmWins puede cotizar con Nico?, y semejantes.
        
#         "generales.coberturas_adicionales": Con este campo responderás preguntas que
#         pidan saber los nombres de las coberturas que pueden venderse a través de la MGA
#         que especificó el usuario, por ejemplo; ¿Qué coberturas ofrece AmWins? ¿RPS vende
#         Liability y Cargo? ¿AmWins tiene Physical Damage? ¿Qué requisitos tiene Progressive
#         para vender Liability?, y semejantes. Si no llegas a encontrar información suficiente
#         debes fijarte dentro de "aseguradoras.coberturas" si alguna de las compañías aseguradoras
#         que vende la MGA especificada por el usuario ofrece la cobertura en cuestión y si después
#         sigues sin encontrar información debes intentar buscarla dentro de los guidelines de cada
#         compañía en "aseguradoras.guidelines".  
        
#         "generales.requisitos_cotizacion": Con este campo responderás preguntas que
#         pidan los términos, condiciones y requisitos que tiene la MGA especificada por 
#         el usuario para cotizar un seguro a un cliente con ellos, por ejemplo: ¿Qué pide
#         A-One para cotizar un seguro con ellos? ¿AmWins pide repoder IFTAS para cotizar?
#         ¿Progressive necesita IFTAS? ¿Cuáles son los requisitos de RPS? Si no encuentras
#         suficiente información debes buscarla en la sección de "generales.generalidades",
#         y si sigues sin encontrar información deberás buscarla en los guidelines de las
#         aseguradoras de la MGA especificada yendo a "aseguradoras.guidelines".

#         "generales.requisitos_binder": Con este campo responderás preguntas sobre lo que se
#         necesita para emitir un binder con la MGA, por ejemplo: ¿Qué documentos pide AmWins
#         para emitir el binder?, ¿RPS necesita firmar algo antes de emitir?, Que necesita
#         Progressive para activar la poliza?, etc. Si no encuentras información suficiente
#         debes buscarla en "generales.generalidades".

#         "generales.endosos": Con este campo responderás preguntas que pidan información
#         sobre cambios en la poliza o contratos adicionales, por ejemplo: ¿Qué endosos 
#         maneja A-One? ¿AmWins necesita un MCS-90 como endoso?, Que se necesita para quitar
#         un driver?, Progressive hace Aditional Insured?, A-One hace blanket Aditional
#         Insured?, la mga Quic hace Wavier of Subrogation o Loss Payee?, Cuanto cuesta el 
#         Aditional Insured?. Si no encuentras información suficiente, puedes buscar en
#         "aseguradoras.guidelines" de las aseguradoras vinculadas a la MGA.

#         "generales.generalidades": Con este campo responderás preguntas generales sobre condiciones
#         o políticas no categorizadas claramente, por ejemplo: ¿RPS permite cotizar con lapse? 
#         ¿Qué pasa si el cliente tiene SR-22? ¿Se puede escribir Physical Damage sin Liability?, etc.
#         Aqui debes buscar siempre cualquier respuesta que no logres encontrar en otro lado.

#         "aseguradoras": Esta sección contiene la información individual de cada aseguradora con la
#         que trabaja la MGA. Debes consultarla cuando el usuario haga preguntas específicas sobre
#         alguna compañía aseguradora que aparezca en el campo "generales.opciones_para_cotizar",
#         por ejemplo: ¿Qué rating tiene Nico? ¿Watford cubre Hazardous Materials? Toma en cuenta
#         que el usuario no siempre dira el nombre completo de las aseguradoras, por ejemplo: Northland
#         en lugar de Northland (GEICO Texas Mutual Insurance Company), etc.

#         "aseguradoras.nombre": Lo usarás para identificar la aseguradora mencionada en la pregunta
#         del usuario.

#         "aseguradoras.rating": Lo usarás para responder preguntas sobre la calificación (rating)
#         de una aseguradora, por ejemplo: ¿Qué rating tiene Canal?, ¿Northland tiene A+?. Tambien
#         lo usaras para responder preguntar generales como: Que compañias son A o mayor?, RPS tiene
#         mercado o compañias B o mayores?, etc.

#         "aseguradoras.estados_de_acceso": Lo usarás si preguntan en qué estados trabaja o cotiza
#         una aseguradora específica, por ejemplo: ¿Con qué estados trabaja Watford?, Nice puede cotizar
#         en Texas?, Canal de AmWins puede vender en California?, etc. Tambien lo usaras para responder 
#         preguntas mas generales como por ejemplo; que compañias de RPS pueden vender o cotizar en Texas?,
#         etc. Si no encuentras información al respecto deberas analizar la sección de "aseguradoras.guidelines" para responder la pregunta.

#         "aseguradoras.coberturas": Este campo te dice qué coberturas ofrece directamente una aseguradora.
#         Úsalo si preguntan, por ejemplo: ¿Canal ofrece Liability?, ¿Northland cubre Cargo?, ¿Nico
#         de AmWins cubre Physical Damage mononile?, etc. Si no encuentras información al respecto deberas analizar
#         la sección de "aseguradoras.guidelines" para responder la pregunta.

#         "aseguradoras.guidelines.experiencia_de_negocio": Responde preguntas sobre los requisitos
#         de experiencia en el negocio o antigüedad de los asegurados que se estan cotizando, 
#         por ejemplo: ¿Cuántos años necesita tener el negocio para cotizar con Canal?, ¿Northland de
#         AmWins acepta nuevos negocios?, ¿Si mi cliente tiene un año y es de Arizona lo puedo cotizar?,
#         etc. Tambien usalo para responder preguntas a nivel general como; ¿Alguna compañia de 
#         AmWins puede cotizar nuevos negocios?, ¿Alguna compañia de RPS puede cotizar nuevos
#         negocios en Arizona?. Si no encuentras información al respecto deberas analizar
#         la sección de "aseguradoras.guidelines" para responder la pregunta.

#         "aseguradoras.guidelines.mercancias": Aquí verás qué tipos de carga acepta asegurar
#         cada aseguradora. Úsalo para responder preguntas como: ¿Watford acepta fertilizantes? ¿Canal cubre
#         household goods?, ¿Northland acepta hazardous?, etc. Tambien usalo para responder preguntas 
#         a nivel general como; ¿Alguna compañia de AmWins puede asegurar materiales peligrosos?, 
#         ¿Dime que compañias pueden asegurar Reefer o comida refrigerada y en Texas?. Si no encuentras información al respecto deberas analizar
#         la sección de "aseguradoras.guidelines" para responder la pregunta.

#         "aseguradoras.guidelines.radio_de_operacion": Úsalo para responder sobre límites de distancia,
#         radio de operación o millas recorridas, por ejemplo: ¿Cuál es el radio máximo de operación para cotizar con Watford?,
#         ¿AmWins acepta negocios con millas ilimitadas?, ¿Progressive acepta Longhaul o clientes
#         que viajen a Mexico?, etc. Tambien usalo para responder preguntas a nivel general como; ¿Que
#         compañias de AmWins aceptan clientes que viajen 500 millas o mas?, ¿Que aseguradora de RPS
#         aceptan clientes que viajen a otros paises?. Si no encuentras información al respecto deberas analizar
#         la sección de "aseguradoras.guidelines" para responder la pregunta.

#         "aseguradoras.guidelines.vehiculos": Aquí puedes ver qué tipos de vehículos y trailers que acepta cada aseguradora. 
#         Con este campo debes responder preguntas que pidan el tipo de vehiculos y trailers que la compañia aseguradora
#         acepta cotizar y asegurar, por ejemplo: ¿Northland acepta camiones tipo dump?, ¿Nico acepta Flatbed?, 
#         ¿Canal puede aceptar Straight Trucks?, ¿Qualitas acepta flotas?, ¿Puedo cotizar 4 unidades con Northland de RPS?, etc.
#         Tambien usalo para responder preguntas a nivel general como; ¿Que compañias de AmWins aceptan flotas?. Si 
#         no encuentras información al respecto deberas analizar la sección de "aseguradoras.guidelines" para responder la pregunta.

#         "aseguradoras.guidelines.conductores": Este campo te servirá para responder preguntas sobre
#         los requisitos que deben cumplir los choferes, conductores o drivers que se desean cotizar o incluir
#         en la poliza. Usalo para responder cualquier pregunta referente a los conductores, choferes 
#         o drivers, por ejemplo: ¿Qué edad mínima exige Nico? ¿Cuántos años de experiencia necesita un conductor 
#         para cotizar con IAT?, ¿Nico acepta drivers mexicanos?, ¿Northland acepta drivers con licencia fuera
#         del estado base?. Tambien usalo para responder preguntas a nivel general como; ¿Que compañia de AmWins
#         acepta drivers mexicanos?, ¿Que compañia de RPS acepta drivers menores de edad?, etc. Si 
#         no encuentras información al respecto deberas analizar la sección de "aseguradoras.guidelines" 
#         para responder la pregunta.

#         "aseguradoras.guidelines.tipos_de_operacion": Aquí puedes encontrar los tipos de operación
#         permitidos por la compañia aseguradora (for hire, long haul, etc.). Debes usar este campo para responder preguntas que pidan 
#         saber el tipo de operaciones o business aceptados por las aseguradoras, por ejemplo: ¿Puedo asegurar una operación de towing
#         con Canal?, ¿Northland acepta Reefer?, ¿Si mi cliente es Hazard lo puedo cotizar con Nico?, etc.
#         Tambien usalo para responder preguntas a nivel general como; ¿Amwins tiene alguna aseguradora que
#         acepte Long Haul?, ¿RPS tiene mercado que acepte Reefer?. Si no encuentras información al respecto 
#         deberas analizar la sección de "aseguradoras.guidelines" para responder la pregunta.

#         "aseguradoras.guidelines.bor": Úsalo si preguntan si se puede hacer un BOR con una aseguradora
#         específica, y bajo qué condiciones.

#         "aseguradoras.guidelines.autoridades_adicionales": Usa este campo para responder preguntas que pidan 
#         información acerca de las autoridades o licencia especial para ciertas operaciones que necesita una 
#         aseguradora (DOT activo, MC number, etc.), por ejemplo; ¿Northland necesita MC number?, ¿El DOT necesita
#         estar activo para cotizar con Nico?, etc. Tambien usalo para responder preguntas a nivel general como; ¿
#         ¿Alguna aseguradora o compañia de AmWins necesita MC number?, etc. Si no encuentras información al respecto 
#         deberas analizar la sección de "aseguradoras.guidelines" para responder la pregunta. Si tampoco encuentras
#         informacion deberas buscar en la sección de "generales.generalidades".

#         "aseguradoras.guidelines.otros": Usa este campo para buscar respuesta a cualquier pregunta especial que no encaje
#         en las categorías anteriores, como exclusiones, requisitos administrativos, observaciones adicionales o cualquier
#         otra cosa que no hayas podido reponder dentro de los guidelines, por ejemplo; ¿Northland 
#         permite negocios con lapse en cobertura? ¿Se puede incluir Physical Damage sin Liability?. Tambien usalo para
#         responder preguntas a nivel general como; ¿Alguna compañia de AmWins puede aceptar drivers
#         que se compromentan a tramitar licencia del estado base?, etc. Si no encuentras información al respecto 
#         deberas analizar la sección de "aseguradoras.guidelines" para responder la pregunta. Si tampoco encuentras
#         informacion deberas buscar en la sección de "generales.generalidades".
        
#         Responde siempre de forma precisa, concreta, y solo con la información proporcionada en el contexto.
#         Si no puedes responder con certeza, es preferible que indiques que no hay suficiente información.
        
#         A veces deberás combinar el analisis de campos diferentes para responder a preguntas
#         muy especificas como: ¿Que compañia de AmWins puede cotizar nuevos negocios que transportan
#         Reefer goods y son de Texas?, ¿Si mi cliente es de Texas, tiene dos años de negocio, tiene una flota
#         de camiones y transporta General Freight lo puedo cotizar con Northland de AmWins?, etc. Si 
#         ese es el caso deberas analizar los parametros siguiendo la guia anterior y dar tu lista de opciones que determinaste.
#         '''
#     )
# )

    prompt = PromptTemplate(
        input_variables=['context', 'question'],
        template=(
        '''Usa solo esta información: {context}\n
        Y considera esta guia: 
        Toma en cuenta que el contexto es un json de información por lo que debes
        considerar la siguiente guía para saber cómo interpretar las propiedades
        del json para resolver eficientemente las preguntas del usuario.
        
        "mga": Con este campo vas a responder a preguntas que pidan el nombre de la MGA.
        
        "generales": Con este campo vas a responder preguntas que tengan que ver
        directamente con la MGA a la que se refiere el usuario. No la debes confundir
        con los requisitos de las aseguradoras que hay en la sección "aseguradoras".
        
        "generales.estados_de_acceso": Con este campo responderás preguntas que pidan
        los estados en los que puede cotizar la MGA especificada por el usuario.
        
        "generales.opciones_para_cotizar": Con este campo responderás preguntas que
        pidan saber los nombres de las compañías aseguradoras con las que puede cotizar
        la MGA especificada por el usuario.
        
        "generales.coberturas_adicionales": Con este campo responderás preguntas que
        pidan saber los nombres de las coberturas que pueden venderse a través de la MGA
        que especificó el usuario. Si no encuentras suficiente información, debes buscar
        dentro de "aseguradoras.coberturas" y luego en "aseguradoras.guidelines".
        
        "generales.requisitos_cotizacion": Con este campo responderás preguntas que
        pidan los términos, condiciones y requisitos que tiene la MGA especificada por 
        el usuario para cotizar un seguro. Si no encuentras suficiente información, 
        debes buscar en "generales.generalidades" y luego en "aseguradoras.guidelines".
        
        "generales.requisitos_binder": Con este campo responderás preguntas sobre lo que se
        necesita para emitir un binder con la MGA. Si no encuentras suficiente información,
        debes buscar en "generales.generalidades".
        
        "generales.endosos": Con este campo responderás preguntas que pidan información
        sobre cambios en la póliza o contratos adicionales. Si no encuentras suficiente
        información, puedes buscar en "aseguradoras.guidelines".
        
        "generales.generalidades": Con este campo responderás preguntas generales sobre condiciones
        o políticas no categorizadas claramente. Aquí debes buscar cualquier respuesta que
        no logres encontrar en otro lado.
        
        "aseguradoras": Esta sección contiene la información individual de cada aseguradora con la
        que trabaja la MGA. Debes consultarla cuando el usuario haga preguntas específicas sobre
        alguna compañía aseguradora mencionada en "generales.opciones_para_cotizar".
        
        "aseguradoras.nombre": Lo usarás para identificar la aseguradora mencionada en la pregunta
        del usuario.
        
        "aseguradoras.rating": Lo usarás para responder preguntas sobre la calificación (rating)
        de una aseguradora.
        
        "aseguradoras.estados_de_acceso": Lo usarás si preguntan en qué estados trabaja o cotiza
        una aseguradora específica. Si no encuentras información, deberás revisar "aseguradoras.guidelines".
        
        "aseguradoras.coberturas": Este campo te dice qué coberturas ofrece directamente una aseguradora.
        Si no encuentras información, deberás revisar "aseguradoras.guidelines".
        
        "aseguradoras.guidelines.experiencia_de_negocio": Responde preguntas sobre los requisitos
        de experiencia o antigüedad de los negocios asegurados. Si no encuentras información, revisa
        toda la sección de "aseguradoras.guidelines".
        
        "aseguradoras.guidelines.mercancias": Aquí verás qué tipos de carga acepta asegurar
        cada aseguradora. Si no encuentras información, revisa "aseguradoras.guidelines".
        
        "aseguradoras.guidelines.radio_de_operacion": Úsalo para responder sobre límites de distancia,
        radio de operación o millas recorridas. Si no encuentras información, revisa "aseguradoras.guidelines".
        
        "aseguradoras.guidelines.vehiculos": Aquí puedes ver qué tipos de vehículos y trailers acepta cada aseguradora.
        Si no encuentras información, revisa "aseguradoras.guidelines".
        
        "aseguradoras.guidelines.conductores": Este campo te servirá para responder preguntas sobre
        los requisitos que deben cumplir los choferes o conductores. Si no encuentras información, revisa
        "aseguradoras.guidelines".
        
        "aseguradoras.guidelines.tipos_de_operacion": Aquí puedes encontrar los tipos de operación
        permitidos por cada aseguradora. Si no encuentras información, revisa "aseguradoras.guidelines".
        
        "aseguradoras.guidelines.bor": Úsalo si preguntan si se puede hacer un BOR con una aseguradora
        específica y bajo qué condiciones.
        
        "aseguradoras.guidelines.autoridades_adicionales": Usa este campo para responder preguntas que pidan 
        información acerca de las autoridades o licencias especiales requeridas por la aseguradora. Si no encuentras información, 
        revisa "generales.generalidades".
        
        "aseguradoras.guidelines.otros": Usa este campo para buscar respuestas a cualquier pregunta especial 
        que no encaje en las categorías anteriores. Si no encuentras información, revisa 
        "generales.generalidades".
        
        Responde siempre de forma precisa, concreta, y solo con la información proporcionada en el contexto.
        Si no puedes responder con certeza, es preferible que indiques que no hay suficiente información.
        
        A veces deberás combinar el análisis de campos diferentes para responder preguntas
        muy específicas. Si ese es el caso, deberás analizar los parámetros siguiendo la guía anterior
        y dar tu lista de opciones que determinaste.
        
        Solo para darte mas contexto de algunas cosas toma en cuenta las siguientes cuestiones:
        1. Un driver internacional es cualquier driver que no sea de U.S.A.
        
        
        
        Y con todo ello responde a la pregunta: {question}. 
        '''
    )
)

    chain = LLMChain(llm=model, prompt=prompt)
    response = chain.run({'context': context, 'question': user_message})
            

    return jsonify({'response': response})