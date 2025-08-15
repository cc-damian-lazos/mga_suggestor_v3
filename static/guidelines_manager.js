const routes = {
  mgas: 'guidelines_manager/mgas',
  companies: 'guidelines_manager/companies',
  guidelines: 'guidelines_manager/guidelines'
};

async function fetchJSON(url, opts = {}) {
  const response = await fetch(url, {
    headers: { 'Content-Type': 'application/json' },
    ...opts
  });
  if (!response.ok) {
    let txt = await response.text();
    throw new Error(txt);
  }
  return response.json();
}

const dom_elements = {
  mgaForm: document.getElementById('mgaForm'),
  companyForm: document.getElementById('companyForm'),
  guidelineForm: document.getElementById('guidelineForm'),
  mgaInsurersSelect: document.getElementById('mgaInsurersSelect'),
  companyMgasSelect: document.getElementById('companyMgasSelect'),
  guidelineMGASelect: document.getElementById('guidelineMGASelect'),
  guidelineCompanySelect: document.getElementById('guidelineCompanySelect'),
  mgaTableBody: document.querySelector('#mgaTable tbody'),
  companyTableBody: document.querySelector('#companyTable tbody'),
  guidelineTableBody: document.querySelector('#guidelineTable tbody'),
  refreshBtn: document.getElementById('refreshAllBtn'),
  status: document.getElementById('adminStatus'),
  msgs: {
    mga: document.getElementById('mgaMsg'),
    company: document.getElementById('companyMsg'),
    guideline: document.getElementById('guidelineMsg')
  }
};

let cache = { mgas: [], companies: [], guidelines: [] };

function setStatus(msg, timeout = 3000) {
  if (!dom_elements.status) return;
  dom_elements.status.textContent = msg;
  if (timeout) setTimeout(() => { if (dom_elements.status.textContent === msg) dom_elements.status.textContent = ''; }, timeout);
}

function flash(el, text, type = 'info') {
  if (!el) return;
  el.className = `alert ${type}`;
  el.textContent = text;
  el.style.display = 'block';
  setTimeout(() => { el.style.display = 'none'; }, 3000);
}

function fillSelect(select, items, valueKey = '_id', labelKey = 'name') {
  select.innerHTML = '';
  items.forEach(item => {
    const opt = document.createElement('option');
    opt.value = item[valueKey];
    opt.textContent = item[labelKey];
    select.appendChild(opt);
  });
}

function getMultiValues(select) {
  return Array.from(select.selectedOptions).map(option => option.value);
}
function setMultiValues(select, values) {
  Array.from(select.options).forEach(option => { option.selected = values.includes(option.value); });
}

async function loadAll() {
  setStatus('Cargando...');
  try {
    const [mgas, companies, guidelines] = await Promise.all([
      fetchJSON(routes.mgas),
      fetchJSON(routes.companies),
      fetchJSON(routes.guidelines)
    ]);
    cache = { mgas, companies, guidelines };
    render();
    setStatus('Listo');
  } catch (e) {
    setStatus('Error cargando');
    console.error(e);
  }
}

function render() {
  fillSelect(dom_elements.mgaInsurersSelect, cache.companies);
  fillSelect(dom_elements.companyMgasSelect, cache.mgas);
  fillSelect(dom_elements.guidelineMGASelect, cache.mgas);
  fillSelect(dom_elements.guidelineCompanySelect, cache.companies);

  dom_elements.mgaTableBody.innerHTML = cache.mgas.map(m => {
    const insurers = (m.insurers || []).map(i => `<span class="badge">${i.company_name}</span>`).join('') || '<span class="empty">—</span>';
    return `<tr data-id="${m._id}" data-type="mga">
      <td>${m.name}</td>
      <td>${insurers}</td>
      <td>
        <div class="table-actions">
          <button class="edit" data-edit="mga">Edit</button>
          <button class="delete" data-del="mga">Del</button>
        </div>
      </td>
    </tr>`;
  }).join('');

  dom_elements.companyTableBody.innerHTML = cache.companies.map(c => {
    const mgas = (c.mgas || []).map(i => `<span class="badge">${i.mga_name}</span>`).join('') || '<span class="empty">—</span>';
    return `<tr data-id="${c._id}" data-type="company">
      <td>${c.name}</td>
      <td>${c.rating || ''}</td>
      <td>${mgas}</td>
      <td>
        <div class="table-actions">
          <button class="edit" data-edit="company">Edit</button>
          <button class="delete" data-del="company">Del</button>
        </div>
      </td>
    </tr>`;
  }).join('');

  dom_elements.guidelineTableBody.innerHTML = cache.guidelines.map(g => {
    return `<tr data-id="${g._id}" data-type="guideline">
      <td>${g.mga_name || g.mga_id}</td>
      <td>${g.company_name || g.company_id}</td>
      <td>
        <div class="table-actions">
          <button class="edit" data-edit="guideline">Edit</button>
          <button class="delete" data-del="guideline">Del</button>
        </div>
      </td>
    </tr>`;
  }).join('');
}

async function submitMGA(event) {
  event.preventDefault();
  const formData = new FormData(event.target);
  const id = formData.get('id');
  const payload = {
    name: formData.get('name'),
    details: formData.get('details'),
    insurers: getMultiValues(dom_elements.mgaInsurersSelect)
  };
  try {
    if (id) {
      await fetchJSON(`${routes.mgas}/${id}`, { method: 'PUT', body: JSON.stringify(payload) });
      flash(dom_elements.msgs.mga, 'MGA actualizada', 'success');
    } else {
      await fetchJSON(routes.mgas, { method: 'POST', body: JSON.stringify(payload) });
      flash(dom_elements.msgs.mga, 'MGA creada', 'success');
    }
    event.target.reset();
    await loadAll();
  } catch (err) {
    flash(dom_elements.msgs.mga, 'Error: ' + err.message, 'error');
  }
}

async function submitCompany(e) {
  e.preventDefault();
  const fd = new FormData(e.target);
  const id = fd.get('id');
  const payload = {
    name: fd.get('name'),
    rating: fd.get('rating'),
    mgas: getMultiValues(dom_elements.companyMgasSelect)
  };
  try {
    if (id) {
      await fetchJSON(`${routes.companies}/${id}`, { method: 'PUT', body: JSON.stringify(payload) });
      flash(dom_elements.msgs.company, 'Company actualizada', 'success');
    } else {
      await fetchJSON(routes.companies, { method: 'POST', body: JSON.stringify(payload) });
      flash(dom_elements.msgs.company, 'Company creada', 'success');
    }
    e.target.reset();
    await loadAll();
  } catch (err) {
    flash(dom_elements.msgs.company, 'Error: ' + err.message, 'error');
  }
}

async function submitGuideline(e) {
  e.preventDefault();
  const fd = new FormData(e.target);
  const id = fd.get('id');
  const payload = {
    mga_id: fd.get('mga_id'),
    company_id: fd.get('company_id'),
    details: fd.get('details')
  };
  try {
    if (id) {
      await fetchJSON(`${routes.guidelines}/${id}`, { method: 'PUT', body: JSON.stringify(payload) });
      flash(dom_elements.msgs.guideline, 'Guideline actualizada', 'success');
    } else {
      await fetchJSON(routes.guidelines, { method: 'POST', body: JSON.stringify(payload) });
      flash(dom_elements.msgs.guideline, 'Guideline creada', 'success');
    }
    e.target.reset();
    await loadAll();
  } catch (err) {
    flash(dom_elements.msgs.guideline, 'Error: ' + err.message, 'error');
  }
}

document.addEventListener('click', async e => {
  const btn = e.target.closest('button');
  if (!btn) return;

  if (btn.dataset.action === 'reset-mga') {
    dom_elements.mgaForm.reset(); dom_elements.mgaForm.querySelector('[name=id]').value = '';
    return;
  }
  if (btn.dataset.action === 'reset-company') {
    dom_elements.companyForm.reset(); dom_elements.companyForm.querySelector('[name=id]').value = '';
    return;
  }
  if (btn.dataset.action === 'reset-guideline') {
    dom_elements.guidelineForm.reset(); dom_elements.guidelineForm.querySelector('[name=id]').value = '';
    return;
  }

  if (btn.dataset.edit) {
    const type = btn.dataset.edit;
    const tr = btn.closest('tr');
    const id = tr.dataset.id;
    if (type === 'mga') {
      const m = cache.mgas.find(x => x._id === id);
      dom_elements.mgaForm.id.value = m._id;
      dom_elements.mgaForm.name.value = m.name;
      dom_elements.mgaForm.details.value = JSON.stringify(m.details || {}, null, 2);
      setMultiValues(dom_elements.mgaInsurersSelect, (m.insurers || []).map(i => i.company_id));
      flash(dom_elements.msgs.mga, 'Cargando para edición', 'info');
    } else if (type === 'company') {
      const c = cache.companies.find(x => x._id === id);
      dom_elements.companyForm.id.value = c._id;
      dom_elements.companyForm.name.value = c.name;
      dom_elements.companyForm.rating.value = c.rating || '';
      setMultiValues(dom_elements.companyMgasSelect, (c.mgas || []).map(i => i.mga_id));
      flash(dom_elements.msgs.company, 'Cargando para edición', 'info');
    } else if (type === 'guideline') {
      const g = cache.guidelines.find(x => x._id === id);
      dom_elements.guidelineForm.id.value = g._id;
      dom_elements.guidelineForm.mga_id.value = g.mga_id;
      dom_elements.guidelineForm.company_id.value = g.company_id;
      dom_elements.guidelineForm.details.value = JSON.stringify(g.details || {}, null, 2);
      flash(dom_elements.msgs.guideline, 'Cargando para edición', 'info');
    }
    return;
  }

  if (btn.dataset.del) {
    if (!confirm('¿Eliminar?')) return;
    const type = btn.dataset.del;
    const tr = btn.closest('tr');
    const id = tr.dataset.id;
    const map = { mga: routes.mgas, company: routes.companies, guideline: routes.guidelines };
    try {
      await fetchJSON(`${map[type]}/${id}`, { method: 'DELETE' });
      await loadAll();
    } catch (err) {
      alert('Error eliminando: ' + err.message);
    }
    return;
  }

  if (btn.id === 'refreshAllBtn') {
    loadAll();
  }
});

dom_elements.mgaForm.addEventListener('submit', submitMGA);
dom_elements.companyForm.addEventListener('submit', submitCompany);
dom_elements.guidelineForm.addEventListener('submit', submitGuideline);