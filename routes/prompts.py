from bson import ObjectId
from flask import Blueprint, render_template, jsonify, request
from datetime import datetime

from llm.db import prompts_db

blp = Blueprint('prompts', __name__)

@blp.route('/show_prompts')
def show_prompts():
    return render_template('prompts.html')

@blp.route('/api/prompts')
def get_prompts():
    try:
        prompts = list(prompts_db.find())
        # Convertir ObjectId a string para JSON
        for prompt in prompts:
            prompt['_id'] = str(prompt['_id'])
        return jsonify({'prompts': prompts})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@blp.route('/update_prompt/<prompt_id>', methods=['PUT'])
def update_prompt(prompt_id):
    try:
        data = request.json
        # Agregar timestamp de actualización
        data['updated_at'] = datetime.now().isoformat()
        
        result = prompts_db.update_one(
            {'_id': ObjectId(prompt_id)},
            {'$set': data}
        )
        if result.modified_count:
            return jsonify({'success': True, 'message': 'Prompt actualizado correctamente'})
        return jsonify({'error': 'No se pudo actualizar el prompt'}), 400
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@blp.route('/create_prompt', methods=['POST'])
def create_prompt():
    try:
        data = request.json
        
        # Validaciones
        if not data.get('name'):
            return jsonify({'error': 'El nombre es obligatorio'}), 400
        if not data.get('template'):
            return jsonify({'error': 'El template es obligatorio'}), 400
            
        # Verificar que el nombre no exista
        existing = prompts_db.find_one({'name': data['name']})
        if existing:
            return jsonify({'error': 'Ya existe un prompt con ese nombre'}), 400
        
        # Crear nuevo prompt
        new_prompt = {
            'name': data['name'],
            'template': data['template'],
            'input_variables': data.get('input_variables', []),
            'optional_variables': data.get('optional_variables', []),
            'output_parser': data.get('output_parser'),
            'partial_variables': data.get('partial_variables', {}),
            'metadata': data.get('metadata'),
            'tags': data.get('tags'),
            'template_format': data.get('template_format', 'f-string'),
            'validate_template': data.get('validate_template', False),
            '_type': 'prompt',
            'created_at': datetime.now().isoformat(),
            'updated_at': datetime.now().isoformat()
        }
        
        result = prompts_db.insert_one(new_prompt)
        new_prompt['_id'] = str(result.inserted_id)
        
        return jsonify({
            'success': True, 
            'message': 'Prompt creado exitosamente',
            'prompt': new_prompt
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@blp.route('/duplicate_prompt/<prompt_id>', methods=['POST'])
def duplicate_prompt(prompt_id):
    try:
        # Obtener prompt original
        original = prompts_db.find_one({'_id': ObjectId(prompt_id)})
        if not original:
            return jsonify({'error': 'Prompt no encontrado'}), 404
        
        # Crear copia
        duplicate = original.copy()
        del duplicate['_id']  # Remover ID original
        duplicate['name'] = f"{original['name']} (Copia)"
        duplicate['created_at'] = datetime.now().isoformat()
        duplicate['updated_at'] = datetime.now().isoformat()
        
        # Verificar nombre único
        counter = 1
        while prompts_db.find_one({'name': duplicate['name']}):
            duplicate['name'] = f"{original['name']} (Copia {counter})"
            counter += 1
        
        result = prompts_db.insert_one(duplicate)
        duplicate['_id'] = str(result.inserted_id)
        
        return jsonify({
            'success': True,
            'message': 'Prompt duplicado exitosamente',
            'prompt': duplicate
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@blp.route('/delete_prompt/<prompt_id>', methods=['DELETE'])
def delete_prompt(prompt_id):
    try:
        result = prompts_db.delete_one({'_id': ObjectId(prompt_id)})
        if result.deleted_count:
            return jsonify({'success': True, 'message': 'Prompt eliminado correctamente'})
        return jsonify({'error': 'Prompt no encontrado'}), 404
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@blp.route('/export_prompts')
def export_prompts():
    try:
        prompts = list(prompts_db.find())
        # Convertir ObjectId a string y limpiar datos
        for prompt in prompts:
            prompt['_id'] = str(prompt['_id'])
        
        return jsonify({
            'prompts': prompts,
            'exported_at': datetime.now().isoformat(),
            'count': len(prompts)
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@blp.route('/import_prompts', methods=['POST'])
def import_prompts():
    try:
        data = request.json
        prompts_to_import = data.get('prompts', [])
        
        if not prompts_to_import:
            return jsonify({'error': 'No se encontraron prompts para importar'}), 400
        
        imported_count = 0
        errors = []
        
        for prompt_data in prompts_to_import:
            try:
                # Remover _id si existe
                if '_id' in prompt_data:
                    del prompt_data['_id']
                
                # Verificar nombre único
                existing = prompts_db.find_one({'name': prompt_data.get('name')})
                if existing:
                    prompt_data['name'] = f"{prompt_data['name']} (Importado)"
                
                # Agregar timestamps
                prompt_data['imported_at'] = datetime.now().isoformat()
                prompt_data['updated_at'] = datetime.now().isoformat()
                
                prompts_db.insert_one(prompt_data)
                imported_count += 1
            except Exception as e:
                errors.append(f"Error importando {prompt_data.get('name', 'unknown')}: {str(e)}")
        
        return jsonify({
            'success': True,
            'message': f'Se importaron {imported_count} prompts correctamente',
            'imported_count': imported_count,
            'errors': errors
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500