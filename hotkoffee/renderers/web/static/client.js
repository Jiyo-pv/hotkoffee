(function() {
  const chartInstances = {};
  let ws = null;

  function connectWebSocket() {
    const protocol = window.location.protocol === 'https:' ? 'wss:' : 'ws:';
    const wsUrl = `${protocol}//${window.location.host}/ws`;
    ws = new WebSocket(wsUrl);

    ws.onopen = () => {
      console.log('[HotKoffee] WebSocket connected');
    };

    ws.onmessage = (event) => {
      try {
        const msg = JSON.parse(event.data);
        if (msg.type === 'update') {
          handleDomUpdate(msg.payload);
        } else if (msg.type === 'chart_update') {
          handleChartUpdate(msg.payload);
        }
      } catch (err) {
        console.error('[HotKoffee] Message error:', err);
      }
    };

    ws.onclose = () => {
      setTimeout(connectWebSocket, 1000);
    };

    ws.onerror = (err) => {
      console.error('[HotKoffee] WebSocket error:', err);
    };
  }

  function sendEvent(eventType, compId, data = {}) {
    if (ws && ws.readyState === WebSocket.OPEN) {
      ws.send(JSON.stringify({
        event: eventType,
        id: compId,
        data: data
      }));
    }
  }

  function handleDomUpdate(payload) {
    if (!payload || !payload.id || !payload.html) return;
    const { id, html } = payload;
    const existing = document.getElementById(id);
    if (existing) {
      const active = document.activeElement;
      if (active && (active === existing || existing.contains(active))) {
        if (active.tagName === 'INPUT' || active.isContentEditable) {
          return;
        }
      }

      if (existing.classList.contains('hk-chart-canvas') || existing.querySelector('.hk-chart-canvas')) {
        const tempDiv = document.createElement('div');
        tempDiv.innerHTML = html;
        const newElem = tempDiv.firstElementChild;
        if (newElem) {
          const canvases = existing.querySelectorAll('.hk-chart-canvas');
          canvases.forEach(canvas => {
            const newCanvas = newElem.querySelector(`#${canvas.id}`);
            if (newCanvas) {
              newCanvas.replaceWith(canvas);
            }
          });
          existing.replaceWith(newElem);
          initCharts(newElem);
        }
        return;
      }

      const tempDiv = document.createElement('div');
      tempDiv.innerHTML = html;
      const newElem = tempDiv.firstElementChild;
      if (newElem) {
        existing.replaceWith(newElem);
        initCharts(newElem);
      }
    }
  }

  function handleChartUpdate(payload) {
    const { id, labels, datasets } = payload;
    const chart = chartInstances[id];
    if (chart) {
      chart.data.labels = labels;
      chart.data.datasets.forEach((ds, idx) => {
        if (datasets[idx]) {
          Object.assign(ds, datasets[idx]);
        }
      });
      chart.update('none');
    }
  }

  function csvEscape(value) {
    const text = String(value ?? '');
    if (/[",\r\n]/.test(text)) {
      return `"${text.replace(/"/g, '""')}"`;
    }
    return text;
  }

  function tableToCsv(table) {
    const rows = [];
    const headerCells = Array.from(table.querySelectorAll('thead th'))
      .filter(th => !th.classList.contains('hk-table-actions-header'));
    if (headerCells.length) {
      rows.push(headerCells.map(th => csvEscape(th.innerText.trim())).join(','));
    }

    table.querySelectorAll('tbody tr').forEach(row => {
      const cells = Array.from(row.querySelectorAll('td'))
        .filter(td => !td.classList.contains('hk-table-actions'));
      rows.push(cells.map(td => csvEscape(td.innerText.trim())).join(','));
    });

    return rows.join('\r\n') + '\r\n';
  }

  async function saveTableCsv(tableId, suggestedName) {
    const wrapper = document.getElementById(tableId);
    const table = wrapper ? wrapper.querySelector('.hk-table') : document.querySelector(`[data-hk-table-id="${tableId}"]`);
    if (!table) return;

    if (document.activeElement && table.contains(document.activeElement) && document.activeElement.isContentEditable) {
      document.activeElement.blur();
    }

    const csv = tableToCsv(table);
    const filename = (suggestedName || 'table_export.csv').split(/[\\/]/).pop() || 'table_export.csv';
    const blob = new Blob([csv], { type: 'text/csv;charset=utf-8' });

    if (window.showSaveFilePicker) {
      try {
        const handle = await window.showSaveFilePicker({
          suggestedName: filename,
          types: [{
            description: 'CSV file',
            accept: { 'text/csv': ['.csv'] }
          }]
        });
        const writable = await handle.createWritable();
        await writable.write(blob);
        await writable.close();
        return;
      } catch (err) {
        if (err && err.name === 'AbortError') return;
        console.error('[HotKoffee] CSV save picker failed:', err);
      }
    }

    const url = URL.createObjectURL(blob);
    const link = document.createElement('a');
    link.href = url;
    link.download = filename;
    document.body.appendChild(link);
    link.click();
    link.remove();
    URL.revokeObjectURL(url);
  }

  // Global Event Delegation
  document.addEventListener('click', (e) => {
    // 1. Print Page Button
    const printBtn = e.target.closest('.hk-print-btn');
    if (printBtn) {
      window.print();
      return;
    }

    // 2. Table Save CSV Button
    const saveBtn = e.target.closest('.table-btn-save');
    if (saveBtn) {
      const tableId = saveBtn.getAttribute('data-table-id') || saveBtn.dataset.tableId;
      const path = saveBtn.getAttribute('data-save-path') || saveBtn.dataset.savePath;
      saveTableCsv(tableId, path);
      return;
    }

    // 3. Regular Buttons
    const copyBtn = e.target.closest('.hk-copy-config');
    if (copyBtn) {
      const targetId = copyBtn.getAttribute('data-copy-target');
      const target = targetId ? document.getElementById(targetId) : null;
      const text = target ? target.value : '';
      if (navigator.clipboard && text) {
        navigator.clipboard.writeText(text);
      }
      return;
    }

    // 4. Regular Buttons
    const btn = e.target.closest('.hk-button');
    if (btn) {
      sendEvent('click', btn.id);
      return;
    }

    // 5. Table Add Row Button
    const addBtn = e.target.closest('.table-btn-add');
    if (addBtn) {
      const tableId = addBtn.getAttribute('data-table-id') || addBtn.dataset.tableId;
      sendEvent('add_row', tableId);
      return;
    }

    // 6. Table Remove Row Button
    const delBtn = e.target.closest('.table-btn-del');
    if (delBtn) {
      const tableId = delBtn.getAttribute('data-table-id') || delBtn.dataset.tableId;
      sendEvent('delete_row', tableId);
      return;
    }

    // 7. Table Row Remove Button
    const rowDelBtn = e.target.closest('.table-row-del');
    if (rowDelBtn) {
      const tableId = rowDelBtn.getAttribute('data-table-id') || rowDelBtn.dataset.tableId;
      const rowIndex = rowDelBtn.getAttribute('data-row-index') || rowDelBtn.dataset.rowIndex;
      sendEvent('delete_row', tableId, { row: rowIndex });
      return;
    }
  });

  // Global Input Binding
  document.addEventListener('input', (e) => {
    if (e.target && e.target.classList.contains('hk-input')) {
      sendEvent('input', e.target.id, { value: e.target.value, checked: e.target.checked });
    }
  });

  document.addEventListener('change', (e) => {
    if (e.target && e.target.classList.contains('hk-input')) {
      sendEvent('change', e.target.id, { value: e.target.value, checked: e.target.checked });
    }
  });

  // Global Table Cell Editing
  document.addEventListener('focusout', (e) => {
    const td = e.target;
    if (td && td.tagName === 'TD' && td.isContentEditable) {
      const table = td.closest('.hk-table');
      if (table) {
        const row = td.parentElement.rowIndex - 1;
        const col = td.cellIndex;
        const val = td.innerText.trim();
        const tableId = table.getAttribute('data-hk-table-id') || table.id;
        sendEvent('cell_edit', tableId, { row, col, value: val });
      }
    }
  });

  document.addEventListener('keydown', (e) => {
    if (e.key === 'Enter' && e.target && e.target.tagName === 'TD' && e.target.isContentEditable) {
      e.preventDefault();
      e.target.blur();
    }
  });

  function initCharts(root = document) {
    root.querySelectorAll('.hk-chart-canvas').forEach(canvas => {
      const id = canvas.id;
      if (!chartInstances[id] && window.Chart) {
        const type = canvas.dataset.chartType || 'line';
        let rawData = {};
        try {
          rawData = JSON.parse(canvas.dataset.chartData || '{}');
        } catch (e) {}

        const ctx = canvas.getContext('2d');
        const datasets = rawData.datasets || [{
          label: rawData.title || 'Telemetry',
          data: rawData.data || [],
          borderColor: '#3b82f6',
          backgroundColor: 'rgba(59, 130, 246, 0.1)',
          tension: 0.2,
          fill: true,
          pointRadius: 3
        }];

        chartInstances[id] = new Chart(ctx, {
          type: type,
          data: {
            labels: rawData.labels || [],
            datasets: datasets
          },
          options: {
            responsive: true,
            maintainAspectRatio: false,
            animation: false,
            plugins: {
              legend: {
                labels: { color: '#a1a1aa', font: { family: "'Inter', sans-serif", size: 12 } }
              }
            },
            scales: type !== 'doughnut' && type !== 'pie' ? {
              x: {
                ticks: { color: '#71717a', font: { family: "'Inter', sans-serif", size: 11 } },
                grid: { color: '#27272a' }
              },
              y: {
                ticks: { color: '#71717a', font: { family: "'Inter', sans-serif", size: 11 } },
                grid: { color: '#27272a' }
              }
            } : {}
          }
        });
      }
    });
  }

  document.addEventListener('DOMContentLoaded', () => {
    connectWebSocket();
    initCharts(document);
  });

  window.HotKoffee = { sendEvent, initCharts };
})();
