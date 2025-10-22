/**
 * E2E Flow Designer UI Component
 * Professional flow builder for creating comprehensive test flows
 */

class FlowBuilder {
    constructor() {
        this.flows = JSON.parse(localStorage.getItem('saved_flows') || '[]');
        this.currentFlow = null;
        this.stepCounter = 0;
        this.init();
    }

    init() {
        this.createFlowBuilderHTML();
        this.bindEvents();
        this.loadSavedFlows();
    }

    createFlowBuilderHTML() {
        const flowBuilderHTML = `
            <div id="flow-designer" class="flow-designer">
                <div class="flow-header">
                    <h2>E2E Flow Designer</h2>
                    <div class="flow-actions">
                        <button id="new-flow-btn" class="btn btn-primary">+ New Flow</button>
                        <button id="save-flow-btn" class="btn btn-success" disabled>Save Flow</button>
                        <button id="run-flow-btn" class="btn btn-warning" disabled>Run Flow</button>
                        <button id="export-flow-btn" class="btn btn-info" disabled>Export</button>
                    </div>
                </div>

                <div class="flow-content">
                    <div class="flow-editor">
                        <div class="flow-info">
                            <input type="text" id="flow-name" placeholder="Flow Name" class="form-control" />
                            <textarea id="flow-description" placeholder="Flow Description (optional)" class="form-control"></textarea>
                        </div>

                        <div class="flow-steps" id="flow-steps">
                            <div class="no-steps">
                                <p>No steps added yet. Click a step template below to get started.</p>
                            </div>
                        </div>

                        <div class="step-templates">
                            <h3>Step Templates</h3>
                            <div class="template-grid">
                                <button class="template-btn" data-type="navigate">
                                    <i class="icon">🧭</i>
                                    <span>Navigate</span>
                                </button>
                                <button class="template-btn" data-type="click">
                                    <i class="icon">👆</i>
                                    <span>Click</span>
                                </button>
                                <button class="template-btn" data-type="fill">
                                    <i class="icon">✏️</i>
                                    <span>Fill Form</span>
                                </button>
                                <button class="template-btn" data-type="upload">
                                    <i class="icon">📁</i>
                                    <span>Upload File</span>
                                </button>
                                <button class="template-btn" data-type="verify">
                                    <i class="icon">✅</i>
                                    <span>Verify</span>
                                </button>
                                <button class="template-btn" data-type="wait">
                                    <i class="icon">⏱️</i>
                                    <span>Wait</span>
                                </button>
                                <button class="template-btn" data-type="hover">
                                    <i class="icon">🖱️</i>
                                    <span>Hover</span>
                                </button>
                                <button class="template-btn" data-type="select">
                                    <i class="icon">📋</i>
                                    <span>Select</span>
                                </button>
                                <button class="template-btn" data-type="scroll">
                                    <i class="icon">📜</i>
                                    <span>Scroll</span>
                                </button>
                            </div>
                        </div>
                    </div>

                    <div class="flow-sidebar">
                        <div class="saved-flows">
                            <h3>Saved Flows</h3>
                            <div id="flows-list" class="flows-list">
                                <!-- Saved flows will be loaded here -->
                            </div>
                        </div>

                        <div class="flow-preview">
                            <h3>Flow Preview</h3>
                            <div id="flow-preview" class="preview-content">
                                <p>Select a flow to see preview</p>
                            </div>
                        </div>
                    </div>
                </div>
            </div>
        `;

        // Insert into the main content area
        const mainContent = document.querySelector('.main-content') || document.body;
        mainContent.insertAdjacentHTML('beforeend', flowBuilderHTML);
    }

    bindEvents() {
        // Template buttons
        document.querySelectorAll('.template-btn').forEach(btn => {
            btn.addEventListener('click', (e) => {
                const stepType = e.currentTarget.dataset.type;
                this.addStep(stepType);
            });
        });

        // Flow actions
        document.getElementById('new-flow-btn').addEventListener('click', () => this.newFlow());
        document.getElementById('save-flow-btn').addEventListener('click', () => this.saveFlow());
        document.getElementById('run-flow-btn').addEventListener('click', () => this.runFlow());
        document.getElementById('export-flow-btn').addEventListener('click', () => this.exportFlow());

        // Flow name change
        document.getElementById('flow-name').addEventListener('input', () => this.updateSaveButton());
    }

    addStep(type) {
        this.stepCounter++;
        const stepId = `step_${this.stepCounter}`;
        
        const stepHTML = this.createStepHTML(stepId, type);
        
        const flowSteps = document.getElementById('flow-steps');
        const noSteps = flowSteps.querySelector('.no-steps');
        if (noSteps) {
            noSteps.remove();
        }
        
        flowSteps.insertAdjacentHTML('beforeend', stepHTML);
        
        // Bind step events
        this.bindStepEvents(stepId);
        
        this.updateSaveButton();
        this.updatePreview();
    }

    createStepHTML(stepId, type) {
        const stepConfig = this.getStepConfig(type);
        
        return `
            <div class="flow-step" id="${stepId}" data-type="${type}">
                <div class="step-header">
                    <div class="step-info">
                        <span class="step-number">${this.stepCounter}</span>
                        <span class="step-type">${stepConfig.name}</span>
                        <span class="step-icon">${stepConfig.icon}</span>
                    </div>
                    <div class="step-actions">
                        <button class="btn-icon" onclick="flowBuilder.moveStepUp('${stepId}')" title="Move Up">↑</button>
                        <button class="btn-icon" onclick="flowBuilder.moveStepDown('${stepId}')" title="Move Down">↓</button>
                        <button class="btn-icon" onclick="flowBuilder.duplicateStep('${stepId}')" title="Duplicate">📋</button>
                        <button class="btn-icon" onclick="flowBuilder.removeStep('${stepId}')" title="Remove">×</button>
                    </div>
                </div>
                <div class="step-content">
                    ${this.createStepFields(stepId, type, stepConfig)}
                </div>
            </div>
        `;
    }

    getStepConfig(type) {
        const configs = {
            navigate: { name: 'Navigate', icon: '🧭', fields: ['url'] },
            click: { name: 'Click', icon: '👆', fields: ['selector'] },
            fill: { name: 'Fill', icon: '✏️', fields: ['selector', 'value'] },
            upload: { name: 'Upload', icon: '📁', fields: ['selector', 'file_path'] },
            verify: { name: 'Verify', icon: '✅', fields: ['selector', 'verification_type', 'expected_value'] },
            wait: { name: 'Wait', icon: '⏱️', fields: ['wait_time'] },
            hover: { name: 'Hover', icon: '🖱️', fields: ['selector'] },
            select: { name: 'Select', icon: '📋', fields: ['selector', 'value'] },
            scroll: { name: 'Scroll', icon: '📜', fields: ['direction', 'amount'] }
        };
        return configs[type] || { name: 'Unknown', icon: '❓', fields: [] };
    }

    createStepFields(stepId, type, config) {
        let fieldsHTML = '';
        
        config.fields.forEach(field => {
            const fieldConfig = this.getFieldConfig(field, type);
            fieldsHTML += this.createFieldHTML(stepId, field, fieldConfig);
        });

        // Add critical checkbox for all steps
        fieldsHTML += `
            <div class="field-group">
                <label>
                    <input type="checkbox" id="${stepId}_critical" />
                    Critical Step (fail flow if this step fails)
                </label>
            </div>
        `;

        return fieldsHTML;
    }

    getFieldConfig(field, type) {
        const fieldConfigs = {
            url: { type: 'text', placeholder: 'Enter URL (e.g., /login, https://example.com)', label: 'URL' },
            selector: { type: 'text', placeholder: 'CSS selector (e.g., #submit-btn, .form-input)', label: 'Selector' },
            value: { type: 'text', placeholder: 'Value to enter', label: 'Value' },
            file_path: { type: 'text', placeholder: 'Path to file to upload', label: 'File Path' },
            verification_type: { type: 'select', options: [
                { value: 'element_exists', text: 'Element Exists' },
                { value: 'text_contains', text: 'Text Contains' },
                { value: 'url_contains', text: 'URL Contains' },
                { value: 'count', text: 'Element Count' }
            ], label: 'Verification Type' },
            expected_value: { type: 'text', placeholder: 'Expected value', label: 'Expected Value' },
            wait_time: { type: 'number', placeholder: '1000', label: 'Wait Time (ms)' },
            direction: { type: 'select', options: [
                { value: 'down', text: 'Down' },
                { value: 'up', text: 'Up' },
                { value: 'to_element', text: 'To Element' }
            ], label: 'Direction' },
            amount: { type: 'number', placeholder: '500', label: 'Amount' }
        };
        return fieldConfigs[field] || { type: 'text', placeholder: '', label: field };
    }

    createFieldHTML(stepId, field, config) {
        if (config.type === 'select') {
            let optionsHTML = '<option value="">Select...</option>';
            config.options.forEach(option => {
                optionsHTML += `<option value="${option.value}">${option.text}</option>`;
            });
            
            return `
                <div class="field-group">
                    <label for="${stepId}_${field}">${config.label}</label>
                    <select id="${stepId}_${field}" class="form-control">
                        ${optionsHTML}
                    </select>
                </div>
            `;
        } else {
            return `
                <div class="field-group">
                    <label for="${stepId}_${field}">${config.label}</label>
                    <input type="${config.type}" id="${stepId}_${field}" 
                           class="form-control" placeholder="${config.placeholder}" />
                </div>
            `;
        }
    }

    bindStepEvents(stepId) {
        const stepElement = document.getElementById(stepId);
        
        // Update preview when step changes
        stepElement.addEventListener('input', () => {
            this.updatePreview();
        });
    }

    moveStepUp(stepId) {
        const step = document.getElementById(stepId);
        const prevStep = step.previousElementSibling;
        if (prevStep && prevStep.classList.contains('flow-step')) {
            step.parentNode.insertBefore(step, prevStep);
            this.updateStepNumbers();
            this.updatePreview();
        }
    }

    moveStepDown(stepId) {
        const step = document.getElementById(stepId);
        const nextStep = step.nextElementSibling;
        if (nextStep && nextStep.classList.contains('flow-step')) {
            step.parentNode.insertBefore(nextStep, step);
            this.updateStepNumbers();
            this.updatePreview();
        }
    }

    duplicateStep(stepId) {
        const step = document.getElementById(stepId);
        const stepType = step.dataset.type;
        this.addStep(stepType);
        
        // Copy values from original step
        const newStep = document.querySelector('.flow-step:last-child');
        const originalInputs = step.querySelectorAll('input, select, textarea');
        const newInputs = newStep.querySelectorAll('input, select, textarea');
        
        originalInputs.forEach((input, index) => {
            if (newInputs[index]) {
                newInputs[index].value = input.value;
                newInputs[index].checked = input.checked;
            }
        });
    }

    removeStep(stepId) {
        const step = document.getElementById(stepId);
        step.remove();
        this.updateStepNumbers();
        this.updatePreview();
        this.updateSaveButton();
    }

    updateStepNumbers() {
        const steps = document.querySelectorAll('.flow-step');
        steps.forEach((step, index) => {
            const stepNumber = step.querySelector('.step-number');
            if (stepNumber) {
                stepNumber.textContent = index + 1;
            }
        });
    }

    newFlow() {
        this.currentFlow = null;
        document.getElementById('flow-name').value = '';
        document.getElementById('flow-description').value = '';
        document.getElementById('flow-steps').innerHTML = '<div class="no-steps"><p>No steps added yet. Click a step template below to get started.</p></div>';
        this.stepCounter = 0;
        this.updateSaveButton();
        this.updatePreview();
    }

    saveFlow() {
        const flowName = document.getElementById('flow-name').value.trim();
        if (!flowName) {
            alert('Please enter a flow name');
            return;
        }

        const steps = this.getCurrentFlowSteps();
        if (steps.length === 0) {
            alert('Please add at least one step to the flow');
            return;
        }

        const flow = {
            id: this.currentFlow?.id || `flow_${Date.now()}`,
            name: flowName,
            description: document.getElementById('flow-description').value.trim(),
            steps: steps,
            created_at: this.currentFlow?.created_at || new Date().toISOString(),
            updated_at: new Date().toISOString()
        };

        // Update or add flow
        const existingIndex = this.flows.findIndex(f => f.id === flow.id);
        if (existingIndex >= 0) {
            this.flows[existingIndex] = flow;
        } else {
            this.flows.push(flow);
        }

        localStorage.setItem('saved_flows', JSON.stringify(this.flows));
        this.loadSavedFlows();
        this.updateSaveButton();
        
        alert('Flow saved successfully!');
    }

    getCurrentFlowSteps() {
        const steps = [];
        const stepElements = document.querySelectorAll('.flow-step');
        
        stepElements.forEach(stepElement => {
            const stepType = stepElement.dataset.type;
            const stepData = {
                type: stepType,
                name: `${stepType.charAt(0).toUpperCase() + stepType.slice(1)} Step`,
                critical: stepElement.querySelector('input[type="checkbox"]')?.checked || false
            };

            // Get field values
            const inputs = stepElement.querySelectorAll('input, select, textarea');
            inputs.forEach(input => {
                if (input.type === 'checkbox') return; // Skip critical checkbox
                
                const fieldName = input.id.split('_').pop();
                if (input.type === 'number') {
                    stepData[fieldName] = parseInt(input.value) || 0;
                } else {
                    stepData[fieldName] = input.value;
                }
            });

            steps.push(stepData);
        });

        return steps;
    }

    loadFlow(flowId) {
        const flow = this.flows.find(f => f.id === flowId);
        if (!flow) return;

        this.currentFlow = flow;
        document.getElementById('flow-name').value = flow.name;
        document.getElementById('flow-description').value = flow.description || '';
        
        // Clear existing steps
        document.getElementById('flow-steps').innerHTML = '';
        this.stepCounter = 0;

        // Add flow steps
        flow.steps.forEach(step => {
            this.addStep(step.type);
            const stepElement = document.querySelector('.flow-step:last-child');
            
            // Set step values
            Object.keys(step).forEach(key => {
                if (key === 'type' || key === 'name' || key === 'critical') return;
                
                const input = stepElement.querySelector(`input[id$="_${key}"], select[id$="_${key}"]`);
                if (input) {
                    if (input.type === 'checkbox') {
                        input.checked = step[key];
                    } else {
                        input.value = step[key];
                    }
                }
            });
        });

        this.updateSaveButton();
        this.updatePreview();
    }

    runFlow() {
        const flowName = document.getElementById('flow-name').value.trim();
        if (!flowName) {
            alert('Please enter a flow name');
            return;
        }

        const steps = this.getCurrentFlowSteps();
        if (steps.length === 0) {
            alert('Please add at least one step to the flow');
            return;
        }

        const flow = {
            name: flowName,
            description: document.getElementById('flow-description').value.trim(),
            steps: steps
        };

        // Send to backend for execution
        fetch('/api/run-flow', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify(flow)
        })
        .then(response => response.json())
        .then(data => {
            if (data.success) {
                alert('Flow execution started! Check the test results tab for progress.');
            } else {
                alert('Failed to start flow execution: ' + data.error);
            }
        })
        .catch(error => {
            console.error('Error:', error);
            alert('Error starting flow execution: ' + error.message);
        });
    }

    exportFlow() {
        const flowName = document.getElementById('flow-name').value.trim();
        if (!flowName) {
            alert('Please enter a flow name');
            return;
        }

        const steps = this.getCurrentFlowSteps();
        if (steps.length === 0) {
            alert('Please add at least one step to the flow');
            return;
        }

        const flow = {
            name: flowName,
            description: document.getElementById('flow-description').value.trim(),
            steps: steps,
            exported_at: new Date().toISOString()
        };

        // Export as JSON
        const dataStr = JSON.stringify(flow, null, 2);
        const dataBlob = new Blob([dataStr], {type: 'application/json'});
        const url = URL.createObjectURL(dataBlob);
        
        const link = document.createElement('a');
        link.href = url;
        link.download = `${flowName.replace(/[^a-z0-9]/gi, '_').toLowerCase()}_flow.json`;
        document.body.appendChild(link);
        link.click();
        document.body.removeChild(link);
        URL.revokeObjectURL(url);
    }

    loadSavedFlows() {
        const flowsList = document.getElementById('flows-list');
        flowsList.innerHTML = '';

        if (this.flows.length === 0) {
            flowsList.innerHTML = '<p class="no-flows">No saved flows yet</p>';
            return;
        }

        this.flows.forEach(flow => {
            const flowItem = document.createElement('div');
            flowItem.className = 'flow-item';
            flowItem.innerHTML = `
                <div class="flow-item-header">
                    <h4>${flow.name}</h4>
                    <div class="flow-item-actions">
                        <button class="btn-icon" onclick="flowBuilder.loadFlow('${flow.id}')" title="Load">📂</button>
                        <button class="btn-icon" onclick="flowBuilder.deleteFlow('${flow.id}')" title="Delete">🗑️</button>
                    </div>
                </div>
                <p class="flow-description">${flow.description || 'No description'}</p>
                <div class="flow-meta">
                    <span>${flow.steps.length} steps</span>
                    <span>Updated: ${new Date(flow.updated_at).toLocaleDateString()}</span>
                </div>
            `;
            flowsList.appendChild(flowItem);
        });
    }

    deleteFlow(flowId) {
        if (confirm('Are you sure you want to delete this flow?')) {
            this.flows = this.flows.filter(f => f.id !== flowId);
            localStorage.setItem('saved_flows', JSON.stringify(this.flows));
            this.loadSavedFlows();
            
            if (this.currentFlow && this.currentFlow.id === flowId) {
                this.newFlow();
            }
        }
    }

    updateSaveButton() {
        const saveBtn = document.getElementById('save-flow-btn');
        const runBtn = document.getElementById('run-flow-btn');
        const exportBtn = document.getElementById('export-flow-btn');
        
        const hasName = document.getElementById('flow-name').value.trim() !== '';
        const hasSteps = document.querySelectorAll('.flow-step').length > 0;
        
        saveBtn.disabled = !hasName || !hasSteps;
        runBtn.disabled = !hasName || !hasSteps;
        exportBtn.disabled = !hasName || !hasSteps;
    }

    updatePreview() {
        const preview = document.getElementById('flow-preview');
        const steps = this.getCurrentFlowSteps();
        
        if (steps.length === 0) {
            preview.innerHTML = '<p>No steps to preview</p>';
            return;
        }

        let previewHTML = '<h4>Flow Steps:</h4><ol>';
        steps.forEach((step, index) => {
            previewHTML += `<li><strong>${step.name}</strong>`;
            if (step.critical) {
                previewHTML += ' <span class="critical-badge">Critical</span>';
            }
            previewHTML += '</li>';
        });
        previewHTML += '</ol>';
        
        preview.innerHTML = previewHTML;
    }
}

// Initialize flow builder when DOM is loaded
document.addEventListener('DOMContentLoaded', function() {
    window.flowBuilder = new FlowBuilder();
});

// Add CSS styles
const flowBuilderStyles = `
<style>
.flow-designer {
    max-width: 1400px;
    margin: 0 auto;
    padding: 20px;
    font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
}

.flow-header {
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin-bottom: 30px;
    padding: 20px;
    background: white;
    border-radius: 12px;
    box-shadow: 0 2px 8px rgba(0,0,0,0.1);
}

.flow-header h2 {
    margin: 0;
    color: #1a202c;
    font-size: 1.8em;
}

.flow-actions {
    display: flex;
    gap: 10px;
}

.btn {
    padding: 10px 20px;
    border: none;
    border-radius: 6px;
    cursor: pointer;
    font-weight: 600;
    transition: all 0.2s ease;
}

.btn-primary { background: #3b82f6; color: white; }
.btn-success { background: #10b981; color: white; }
.btn-warning { background: #f59e0b; color: white; }
.btn-info { background: #06b6d4; color: white; }

.btn:hover { transform: translateY(-1px); box-shadow: 0 4px 12px rgba(0,0,0,0.15); }
.btn:disabled { opacity: 0.5; cursor: not-allowed; transform: none; box-shadow: none; }

.flow-content {
    display: grid;
    grid-template-columns: 2fr 1fr;
    gap: 30px;
}

.flow-editor {
    background: white;
    border-radius: 12px;
    padding: 30px;
    box-shadow: 0 2px 8px rgba(0,0,0,0.1);
}

.flow-info {
    margin-bottom: 30px;
}

.form-control {
    width: 100%;
    padding: 12px;
    border: 1px solid #e2e8f0;
    border-radius: 6px;
    font-size: 14px;
    margin-bottom: 15px;
}

.form-control:focus {
    outline: none;
    border-color: #3b82f6;
    box-shadow: 0 0 0 3px rgba(59, 130, 246, 0.1);
}

.flow-steps {
    margin-bottom: 30px;
}

.flow-step {
    border: 1px solid #e2e8f0;
    border-radius: 8px;
    margin-bottom: 15px;
    background: #f8fafc;
}

.step-header {
    display: flex;
    justify-content: space-between;
    align-items: center;
    padding: 15px 20px;
    background: white;
    border-bottom: 1px solid #e2e8f0;
    border-radius: 8px 8px 0 0;
}

.step-info {
    display: flex;
    align-items: center;
    gap: 10px;
}

.step-number {
    background: #3b82f6;
    color: white;
    width: 24px;
    height: 24px;
    border-radius: 50%;
    display: flex;
    align-items: center;
    justify-content: center;
    font-size: 12px;
    font-weight: 600;
}

.step-type {
    font-weight: 600;
    color: #1a202c;
}

.step-icon {
    font-size: 1.2em;
}

.step-actions {
    display: flex;
    gap: 5px;
}

.btn-icon {
    background: none;
    border: none;
    padding: 5px;
    cursor: pointer;
    border-radius: 4px;
    font-size: 14px;
}

.btn-icon:hover {
    background: #f1f5f9;
}

.step-content {
    padding: 20px;
}

.field-group {
    margin-bottom: 15px;
}

.field-group label {
    display: block;
    margin-bottom: 5px;
    font-weight: 600;
    color: #374151;
}

.no-steps {
    text-align: center;
    padding: 40px;
    color: #6b7280;
    background: #f9fafb;
    border-radius: 8px;
    border: 2px dashed #d1d5db;
}

.step-templates h3 {
    margin-bottom: 20px;
    color: #1a202c;
}

.template-grid {
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(120px, 1fr));
    gap: 15px;
}

.template-btn {
    display: flex;
    flex-direction: column;
    align-items: center;
    padding: 20px;
    border: 2px solid #e2e8f0;
    border-radius: 8px;
    background: white;
    cursor: pointer;
    transition: all 0.2s ease;
}

.template-btn:hover {
    border-color: #3b82f6;
    background: #f8fafc;
    transform: translateY(-2px);
}

.template-btn .icon {
    font-size: 2em;
    margin-bottom: 8px;
}

.template-btn span {
    font-weight: 600;
    color: #374151;
}

.flow-sidebar {
    display: flex;
    flex-direction: column;
    gap: 30px;
}

.saved-flows, .flow-preview {
    background: white;
    border-radius: 12px;
    padding: 20px;
    box-shadow: 0 2px 8px rgba(0,0,0,0.1);
}

.saved-flows h3, .flow-preview h3 {
    margin: 0 0 20px 0;
    color: #1a202c;
}

.flows-list {
    max-height: 300px;
    overflow-y: auto;
}

.flow-item {
    border: 1px solid #e2e8f0;
    border-radius: 8px;
    padding: 15px;
    margin-bottom: 10px;
    background: #f8fafc;
}

.flow-item-header {
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin-bottom: 8px;
}

.flow-item-header h4 {
    margin: 0;
    color: #1a202c;
    font-size: 1.1em;
}

.flow-item-actions {
    display: flex;
    gap: 5px;
}

.flow-description {
    margin: 0 0 10px 0;
    color: #6b7280;
    font-size: 0.9em;
}

.flow-meta {
    display: flex;
    gap: 15px;
    font-size: 0.8em;
    color: #9ca3af;
}

.no-flows {
    text-align: center;
    color: #6b7280;
    font-style: italic;
}

.critical-badge {
    background: #fef2f2;
    color: #dc2626;
    padding: 2px 6px;
    border-radius: 12px;
    font-size: 0.7em;
    font-weight: 600;
    margin-left: 8px;
}

@media (max-width: 768px) {
    .flow-content {
        grid-template-columns: 1fr;
    }
    
    .flow-header {
        flex-direction: column;
        gap: 15px;
        align-items: stretch;
    }
    
    .flow-actions {
        justify-content: center;
    }
    
    .template-grid {
        grid-template-columns: repeat(3, 1fr);
    }
}
</style>
`;

// Inject styles
document.head.insertAdjacentHTML('beforeend', flowBuilderStyles);
