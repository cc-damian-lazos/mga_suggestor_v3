let prompts = [];
let currentPrompt = null;

// Cargar prompts al iniciar
document.addEventListener('DOMContentLoaded', function() {
    loadPrompts();
    setupSearchFilter();
    setupCreateForm();
});

// === CARGA Y RENDERIZADO ===
async function loadPrompts() {
    try {
        showLoading();
        const response = await fetch('/api/prompts');
        const data = await response.json();
        
        if (response.ok) {
            prompts = data.prompts || [];
            renderPrompts(prompts);
        } else {
            throw new Error(data.error || 'Error desconocido');
        }
    } catch (error) {
        console.error('Error cargando prompts:', error);
        showErrorInGrid('Error al cargar los prompts: ' + error.message);
    }
}

function showLoading() {
    const grid = document.getElementById('promptsGrid');
    grid.innerHTML = '<div class="loading">Cargando prompts...</div>';
}

function showErrorInGrid(message) {
    const grid = document.getElementById('promptsGrid');
    grid.innerHTML = `<div class="error">${message}</div>`;
}

function renderPrompts(promptsToRender) {
    const grid = document.getElementById('promptsGrid');
    
    if (promptsToRender.length === 0) {
        grid.innerHTML = '<div class="loading">No se encontraron prompts en la base de datos</div>';
        return;
    }
    
    grid.innerHTML = promptsToRender.map(prompt => `
        <div class="prompt-card" onclick="selectPrompt('${prompt._id}')">
            <div class="prompt-card-actions">
                <button onclick="event.stopPropagation(); duplicatePrompt('${prompt._id}')" title="Duplicar">📋</button>
                <button onclick="event.stopPropagation(); deletePrompt('${prompt._id}')" title="Eliminar" class="danger">🗑️</button>
            </div>
            <h3>${prompt.name}</h3>
            <p>Variables: ${(prompt.input_variables || []).join(', ')}</p>
            <p>Actualizado: ${formatDate(prompt.updated_at || prompt.created_at || new Date())}</p>
        </div>
    `).join('');
}

// === SELECCIÓN Y EDICIÓN ===
function selectPrompt(promptId) {
    const prompt = prompts.find(p => p._id === promptId);
    if (!prompt) {
        showError('Prompt no encontrado');
        return;
    }
    
    currentPrompt = prompt;
    
    // Resaltar prompt seleccionado
    document.querySelectorAll('.prompt-card').forEach(card => {
        card.classList.remove('active');
    });
    event.target.closest('.prompt-card').classList.add('active');
    
    // Llenar formulario
    document.getElementById('promptId').value = promptId;
    document.getElementById('promptName').value = prompt.name;
    document.getElementById('promptTemplate').value = prompt.template || '';
    document.getElementById('inputVariables').value = (prompt.input_variables || []).join(', ');
    document.getElementById('editorTitle').textContent = `Editando: ${prompt.name}`;
    
    // Mostrar editor y ocultar mensaje inicial
    document.getElementById('promptEditor').style.display = 'flex';
    document.getElementById('noSelection').style.display = 'none';
    
    clearMessages();
}

async function savePrompt() {
    if (!currentPrompt) {
        showError('No hay prompt seleccionado');
        return;
    }

    const promptId = document.getElementById('promptId').value;
    const template = document.getElementById('promptTemplate').value.trim();
    const inputVariables = document.getElementById('inputVariables').value
        .split(',')
        .map(v => v.trim())
        .filter(v => v);
    
    if (!template) {
        showError('El template no puede estar vacío');
        return;
    }

    const updatedPrompt = {
        template: template,
        input_variables: inputVariables,
        template_format: currentPrompt.template_format || 'f-string',
        _type: currentPrompt._type || 'prompt'
    };
    
    try {
        showLoadingButton('button.primary', 'Guardando...');

        const response = await fetch(`/update_prompt/${promptId}`, {
            method: 'PUT',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(updatedPrompt)
        });
        
        const data = await response.json();
        
        if (response.ok) {
            showSuccess(data.message || 'Prompt guardado exitosamente');
            Object.assign(currentPrompt, updatedPrompt);
            loadPrompts(); // Recargar lista para actualizar timestamps
        } else {
            throw new Error(data.error || 'Error al guardar');
        }
    } catch (error) {
        console.error('Error guardando prompt:', error);
        showError('Error al guardar el prompt: ' + error.message);
    } finally {
        restoreButton('button.primary', 'Guardar Cambios');
    }
}

// === CREAR NUEVO PROMPT ===
function showCreateModal() {
    document.getElementById('createModal').style.display = 'flex';
    document.getElementById('newPromptName').focus();
}

function closeCreateModal() {
    document.getElementById('createModal').style.display = 'none';
    document.getElementById('createForm').reset();
}

function setupCreateForm() {
    document.getElementById('createForm').addEventListener('submit', async function(e) {
        e.preventDefault();
        
        const name = document.getElementById('newPromptName').value.trim();
        const template = document.getElementById('newPromptTemplate').value.trim();
        const inputVariables = document.getElementById('newInputVariables').value
            .split(',')
            .map(v => v.trim())
            .filter(v => v);
        
        if (!name || !template) {
            alert('Nombre y template son obligatorios');
            return;
        }
        
        try {
            showLoadingOverlay('Creando prompt...');
            
            const response = await fetch('/create_prompt', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({
                    name: name,
                    template: template,
                    input_variables: inputVariables
                })
            });
            
            const data = await response.json();
            
            if (response.ok) {
                closeCreateModal();
                loadPrompts();
                showSuccess(data.message);
                // Seleccionar el nuevo prompt
                setTimeout(() => selectPrompt(data.prompt._id), 500);
            } else {
                throw new Error(data.error);
            }
        } catch (error) {
            alert('Error creando prompt: ' + error.message);
        } finally {
            hideLoadingOverlay();
        }
    });
}

// === DUPLICAR PROMPT ===
async function duplicatePrompt(promptId) {
    try {
        showLoadingOverlay('Duplicando prompt...');
        
        const response = await fetch(`/duplicate_prompt/${promptId}`, {
            method: 'POST'
        });
        
        const data = await response.json();
        
        if (response.ok) {
            loadPrompts();
            showSuccess(data.message);
            // Seleccionar el prompt duplicado
            setTimeout(() => selectPrompt(data.prompt._id), 500);
        } else {
            throw new Error(data.error);
        }
    } catch (error) {
        showError('Error duplicando prompt: ' + error.message);
    } finally {
        hideLoadingOverlay();
    }
}

function duplicateCurrentPrompt() {
    if (currentPrompt) {
        duplicatePrompt(currentPrompt._id);
    }
}

// === ELIMINAR PROMPT ===
function deletePrompt(promptId) {
    const prompt = prompts.find(p => p._id === promptId);
    showConfirmModal(
        'Eliminar Prompt',
        `¿Estás seguro de que quieres eliminar "${prompt?.name}"? Esta acción no se puede deshacer.`,
        () => confirmDeletePrompt(promptId)
    );
}

function deleteCurrentPrompt() {
    if (currentPrompt) {
        deletePrompt(currentPrompt._id);
    }
}

async function confirmDeletePrompt(promptId) {
    try {
        showLoadingOverlay('Eliminando prompt...');
        
        const response = await fetch(`/delete_prompt/${promptId}`, {
            method: 'DELETE'
        });
        
        const data = await response.json();
        
        if (response.ok) {
            if (currentPrompt && currentPrompt._id === promptId) {
                closeEditor();
            }
            loadPrompts();
            showSuccess(data.message);
        } else {
            throw new Error(data.error);
        }
    } catch (error) {
        showError('Error eliminando prompt: ' + error.message);
    } finally {
        hideLoadingOverlay();
        closeConfirmModal();
    }
}

// === EXPORTAR/IMPORTAR ===
async function exportPrompts() {
    try {
        showLoadingOverlay('Exportando prompts...');
        
        const response = await fetch('/export_prompts');
        const data = await response.json();
        
        if (response.ok) {
            // Crear archivo para descarga
            const blob = new Blob([JSON.stringify(data, null, 2)], {
                type: 'application/json'
            });
            const url = URL.createObjectURL(blob);
            const a = document.createElement('a');
            a.href = url;
            a.download = `mga_prompts_export_${new Date().toISOString().split('T')[0]}.json`;
            document.body.appendChild(a);
            a.click();
            document.body.removeChild(a);
            URL.revokeObjectURL(url);
            
            showSuccess(`Exportados ${data.count} prompts correctamente`);
        } else {
            throw new Error(data.error);
        }
    } catch (error) {
        showError('Error exportando prompts: ' + error.message);
    } finally {
        hideLoadingOverlay();
    }
}

function importPrompts(event) {
    const file = event.target.files[0];
    if (!file) return;
    
    const reader = new FileReader();
    reader.onload = async function(e) {
        try {
            const data = JSON.parse(e.target.result);
            const promptsToImport = data.prompts || data; // Soportar diferentes formatos
            
            if (!Array.isArray(promptsToImport)) {
                throw new Error('Formato de archivo inválido');
            }
            
            showLoadingOverlay('Importando prompts...');
            
            const response = await fetch('/import_prompts', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ prompts: promptsToImport })
            });
            
            const result = await response.json();
            
            if (response.ok) {
                loadPrompts();
                showSuccess(result.message);
                if (result.errors && result.errors.length > 0) {
                    console.warn('Errores durante la importación:', result.errors);
                }
            } else {
                throw new Error(result.error);
            }
        } catch (error) {
            showError('Error importando prompts: ' + error.message);
        } finally {
            hideLoadingOverlay();
            event.target.value = ''; // Limpiar input
        }
    };
    reader.readAsText(file);
}

// === MODAL DE CONFIRMACIÓN ===
function showConfirmModal(title, message, onConfirm) {
    document.getElementById('confirmTitle').textContent = title;
    document.getElementById('confirmMessage').textContent = message;
    document.getElementById('confirmButton').onclick = onConfirm;
    document.getElementById('confirmModal').style.display = 'flex';
}

function closeConfirmModal() {
    document.getElementById('confirmModal').style.display = 'none';
}

// === UTILIDADES ===
function closeEditor() {
    document.getElementById('promptEditor').style.display = 'none';
    document.getElementById('noSelection').style.display = 'block';
    document.querySelectorAll('.prompt-card').forEach(card => {
        card.classList.remove('active');
    });
    currentPrompt = null;
    clearMessages();
}

function setupSearchFilter() {
    const searchInput = document.getElementById('searchPrompts');
    searchInput.addEventListener('input', function() {
        const searchTerm = this.value.toLowerCase();
        const filteredPrompts = prompts.filter(prompt => 
            prompt.name.toLowerCase().includes(searchTerm)
        );
        renderPrompts(filteredPrompts);
    });
}

function showLoadingOverlay(message) {
    const overlay = document.createElement('div');
    overlay.className = 'loading-overlay';
    overlay.innerHTML = `<div class="loading-spinner">${message}</div>`;
    overlay.id = 'loadingOverlay';
    document.body.appendChild(overlay);
}

function hideLoadingOverlay() {
    const overlay = document.getElementById('loadingOverlay');
    if (overlay) {
        overlay.remove();
    }
}

function showLoadingButton(selector, text) {
    const button = document.querySelector(selector);
    if (button) {
        button.dataset.originalText = button.textContent;
        button.textContent = text;
        button.disabled = true;
    }
}

function restoreButton(selector, defaultText) {
    const button = document.querySelector(selector);
    if (button) {
        button.textContent = button.dataset.originalText || defaultText;
        button.disabled = false;
    }
}

function formatDate(date) {
    return new Date(date).toLocaleDateString('es-ES', {
        year: 'numeric',
        month: 'short',
        day: 'numeric',
        hour: '2-digit',
        minute: '2-digit'
    });
}

// === GESTIÓN DE MENSAJES ===
function showError(message) {
    showMessage(message, 'error');
}

function showSuccess(message) {
    showMessage(message, 'success');
}

function showMessage(message, type) {
    clearMessages();
    
    const messageDiv = document.createElement('div');
    messageDiv.className = type;
    messageDiv.textContent = message;
    
    const container = document.getElementById('messageContainer');
    container.appendChild(messageDiv);
    
    setTimeout(() => {
        messageDiv.remove();
    }, 4000);
}

function clearMessages() {
    const container = document.getElementById('messageContainer');
    container.innerHTML = '';
}

// Cerrar modales con ESC
document.addEventListener('keydown', function(e) {
    if (e.key === 'Escape') {
        closeCreateModal();
        closeConfirmModal();
    }
});