let driverCounter = 0;
let coverageCounter = 0;
let vehicleCounter = 0;

// Lista de estados USA para reutilizar
const USA_STATES = [
    { value: '', text: 'Seleccionar estado...' },
    { value: 'AL', text: 'Alabama' },
    { value: 'AK', text: 'Alaska' },
    { value: 'AZ', text: 'Arizona' },
    { value: 'AR', text: 'Arkansas' },
    { value: 'CA', text: 'California' },
    { value: 'CO', text: 'Colorado' },
    { value: 'CT', text: 'Connecticut' },
    { value: 'DE', text: 'Delaware' },
    { value: 'FL', text: 'Florida' },
    { value: 'GA', text: 'Georgia' },
    { value: 'HI', text: 'Hawaii' },
    { value: 'ID', text: 'Idaho' },
    { value: 'IL', text: 'Illinois' },
    { value: 'IN', text: 'Indiana' },
    { value: 'IA', text: 'Iowa' },
    { value: 'KS', text: 'Kansas' },
    { value: 'KY', text: 'Kentucky' },
    { value: 'LA', text: 'Louisiana' },
    { value: 'ME', text: 'Maine' },
    { value: 'MD', text: 'Maryland' },
    { value: 'MA', text: 'Massachusetts' },
    { value: 'MI', text: 'Michigan' },
    { value: 'MN', text: 'Minnesota' },
    { value: 'MS', text: 'Mississippi' },
    { value: 'MO', text: 'Missouri' },
    { value: 'MT', text: 'Montana' },
    { value: 'NE', text: 'Nebraska' },
    { value: 'NV', text: 'Nevada' },
    { value: 'NH', text: 'New Hampshire' },
    { value: 'NJ', text: 'New Jersey' },
    { value: 'NM', text: 'New Mexico' },
    { value: 'NY', text: 'New York' },
    { value: 'NC', text: 'North Carolina' },
    { value: 'ND', text: 'North Dakota' },
    { value: 'OH', text: 'Ohio' },
    { value: 'OK', text: 'Oklahoma' },
    { value: 'OR', text: 'Oregon' },
    { value: 'PA', text: 'Pennsylvania' },
    { value: 'RI', text: 'Rhode Island' },
    { value: 'SC', text: 'South Carolina' },
    { value: 'SD', text: 'South Dakota' },
    { value: 'TN', text: 'Tennessee' },
    { value: 'TX', text: 'Texas' },
    { value: 'UT', text: 'Utah' },
    { value: 'VT', text: 'Vermont' },
    { value: 'VA', text: 'Virginia' },
    { value: 'WA', text: 'Washington' },
    { value: 'WV', text: 'West Virginia' },
    { value: 'WI', text: 'Wisconsin' },
    { value: 'WY', text: 'Wyoming' },
    { value: 'DC', text: 'District of Columbia' }
];

// Inicializar formulario
document.addEventListener('DOMContentLoaded', function() {
    setupForm();
    addDriver(); // Agregar un driver por defecto
    addCoverage(); // Agregar un coverage por defecto
    addVehicle(); // Agregar un vehicle por defecto
});

function setupForm() {
    const form = document.getElementById('transportForm');
    form.addEventListener('submit', handleSubmit);
}

// Función para generar options de estados
function generateStatesOptions() {
    return USA_STATES.map(state => 
        `<option value="${state.value}">${state.text}</option>`
    ).join('');
}

// === GESTIÓN DE DRIVERS ===
function addDriver() {
    driverCounter++;
    const container = document.getElementById('driversContainer');
    
    const driverHtml = `
        <div class="dynamic-item" id="driver-${driverCounter}">
            <button type="button" class="remove-btn" onclick="removeDriver(${driverCounter})">×</button>
            <h4>Driver ${driverCounter}</h4>
            
            <div class="form-row">
                <div class="form-group">
                    <label for="driver-cdl-state-${driverCounter}">CDL State</label>
                    <select id="driver-cdl-state-${driverCounter}" name="drivers[${driverCounter}][cdl_state]">
                        ${generateStatesOptions()}
                    </select>
                </div>
                
                <div class="form-group">
                    <label for="driver-dob-${driverCounter}">Date of Birth</label>
                    <input type="date" id="driver-dob-${driverCounter}" name="drivers[${driverCounter}][date_of_birth]">
                </div>
            </div>
            
            <div class="form-row">
                <div class="form-group">
                    <label for="driver-experience-${driverCounter}">Years of Experience</label>
                    <input type="number" id="driver-experience-${driverCounter}" name="drivers[${driverCounter}][years_of_experience]" min="0">
                </div>
            </div>
        </div>
    `;
    
    container.insertAdjacentHTML('beforeend', driverHtml);
}

function removeDriver(id) {
    const element = document.getElementById(`driver-${id}`);
    if (element) {
        element.remove();
    }
}

// === GESTIÓN DE COVERAGES ===
function addCoverage() {
    coverageCounter++;
    const container = document.getElementById('coveragesContainer');
    
    const coverageHtml = `
        <div class="dynamic-item" id="coverage-${coverageCounter}">
            <button type="button" class="remove-btn" onclick="removeCoverage(${coverageCounter})">×</button>
            <h4>Coverage ${coverageCounter}</h4>
            
            <div class="form-row">
                <div class="form-group">
                    <label for="coverage-name-${coverageCounter}">Name</label>
                    <select id="coverage-name-${coverageCounter}" name="coverages[${coverageCounter}][name]">
                        <option value="">Seleccionar cobertura...</option>
                        <option value="General Liability">General Liability</option>
                        <option value="Auto Liability">Auto Liability</option>
                        <option value="Cargo">Cargo</option>
                        <option value="Physical Damage">Physical Damage</option>
                        <option value="Workers Compensation">Workers Compensation</option>
                    </select>
                </div>
                
                <div class="form-group">
                    <label for="coverage-deductible-${coverageCounter}">Deductible</label>
                    <input type="number" id="coverage-deductible-${coverageCounter}" name="coverages[${coverageCounter}][deductible]" min="0" placeholder="$">
                </div>
            </div>
            
            <div class="form-row">
                <div class="form-group">
                    <label for="coverage-limit-${coverageCounter}">Limit</label>
                    <input type="number" id="coverage-limit-${coverageCounter}" name="coverages[${coverageCounter}][limit]" min="0" placeholder="$">
                </div>
            </div>
        </div>
    `;
    
    container.insertAdjacentHTML('beforeend', coverageHtml);
}

function removeCoverage(id) {
    const element = document.getElementById(`coverage-${id}`);
    if (element) {
        element.remove();
    }
}

// === GESTIÓN DE VEHICLES ===
function addVehicle() {
    vehicleCounter++;
    const container = document.getElementById('vehiclesContainer');
    
    const vehicleHtml = `
        <div class="dynamic-item" id="vehicle-${vehicleCounter}">
            <button type="button" class="remove-btn" onclick="removeVehicle(${vehicleCounter})">×</button>
            <h4>Vehicle ${vehicleCounter}</h4>
            
            <div class="form-row">
                <div class="form-group">
                    <label for="vehicle-type-${vehicleCounter}">Type</label>
                    <select id="vehicle-type-${vehicleCounter}" name="vehicles[${vehicleCounter}][type]">
                        <option value="">Seleccionar tipo...</option>
                        <option value="Tractor">Tractor</option>
                        <option value="Straight Truck">Straight Truck</option>
                        <option value="Trailer">Trailer</option>
                    </select>
                </div>
                
                <div class="form-group">
                    <label for="vehicle-year-${vehicleCounter}">Year</label>
                    <input type="number" id="vehicle-year-${vehicleCounter}" name="vehicles[${vehicleCounter}][year]" min="1980" max="2024">
                </div>
            </div>
            
            <div class="form-row">
                <div class="form-group">
                    <label for="vehicle-value-${vehicleCounter}">Value</label>
                    <input type="number" id="vehicle-value-${vehicleCounter}" name="vehicles[${vehicleCounter}][value]" min="0" placeholder="$">
                </div>
                
                <div class="form-group">
                    <label for="vehicle-deductible-${vehicleCounter}">Deductible</label>
                    <input type="number" id="vehicle-deductible-${vehicleCounter}" name="vehicles[${vehicleCounter}][deductible]" min="0" placeholder="$">
                </div>
            </div>
            
            <div class="form-row">
                <div class="form-group">
                    <label for="vehicle-gross-weight-${vehicleCounter}">Gross Weight (lbs)</label>
                    <input type="number" id="vehicle-gross-weight-${vehicleCounter}" name="vehicles[${vehicleCounter}][gross_weight]" min="0">
                </div>
            </div>
        </div>
    `;
    
    container.insertAdjacentHTML('beforeend', vehicleHtml);
}

function removeVehicle(id) {
    const element = document.getElementById(`vehicle-${id}`);
    if (element) {
        element.remove();
    }
}

// === MANEJO DEL FORMULARIO ===
async function handleSubmit(event) {
    event.preventDefault();
    
    try {
        clearMessages();
        showLoading('Procesando datos...');
        
        const formData = collectFormData();
        
        // Validaciones
        if (!validateFormData(formData)) {
            return;
        }
        
        // Enviar datos
        const response = await fetch('/submit_client_data', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify(formData)
        });
        
        const result = await response.json();
        
        if (response.ok) {
            showSuccess(result.message);
            console.log('Datos procesados:', result.data);
        } else {
            throw new Error(result.error || 'Error desconocido');
        }
        
    } catch (error) {
        showError('Error: ' + error.message);
    } finally {
        hideLoading();
    }
}

function collectFormData() {
    return {
        state: document.getElementById('state').value,
        businessExperience: document.getElementById('businessExperience').value,
        operationRadius: document.getElementById('operationRadius').value || 0,
        commodities: document.getElementById('commodities').value
            .split(',')
            .map(c => c.trim())
            .filter(c => c),
        drivers: collectDynamicData('driver'),
        coverages: collectDynamicData('coverage'),
        vehicles: collectDynamicData('vehicle'),
        additional_comments: document.getElementById('additionalComments').value.trim()
    };
}

function collectDynamicData(type) {
    const items = [];
    const containers = document.querySelectorAll(`#${type}sContainer .dynamic-item`);
    
    containers.forEach(container => {
        const inputs = container.querySelectorAll('input, select');
        const item = {};
        
        inputs.forEach(input => {
            const fieldName = input.name.match(/\[([^\]]+)\]$/)?.[1];
            if (fieldName && input.value) {
                item[fieldName] = input.type === 'number' ? 
                    parseInt(input.value) || 0 : 
                    input.value;
            }
        });
        
        if (Object.keys(item).length > 0) {
            items.push(item);
        }
    });
    
    return items;
}

function validateFormData(data) {
    if (!data.state) {
        showError('State es requerido');
        return false;
    }
    
    // if (!data.years_of_experience || data.years_of_experience < 0) {
    //     showError('Years of Experience es requerido y debe ser mayor a 0');
    //     return false;
    // }
    
    return true;
}

// === UTILIDADES ===
function clearForm() {
    if (confirm('¿Estás seguro de que quieres limpiar todo el formulario?')) {
        document.getElementById('transportForm').reset();
        
        // Limpiar contenedores dinámicos
        document.getElementById('driversContainer').innerHTML = '';
        document.getElementById('coveragesContainer').innerHTML = '';
        document.getElementById('vehiclesContainer').innerHTML = '';
        
        // Resetear contadores
        driverCounter = 0;
        coverageCounter = 0;
        vehicleCounter = 0;
        
        // Agregar elementos por defecto
        addDriver();
        addCoverage();
        addVehicle();
        
        clearMessages();
    }
}

function showLoading(message) {
    const submitBtn = document.querySelector('button[type="submit"]');
    submitBtn.disabled = true;
    submitBtn.textContent = message;
}

function hideLoading() {
    const submitBtn = document.querySelector('button[type="submit"]');
    submitBtn.disabled = false;
    submitBtn.textContent = 'Submit Data';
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
    }, 5000);
}

function clearMessages() {
    const container = document.getElementById('messageContainer');
    container.innerHTML = '';
}