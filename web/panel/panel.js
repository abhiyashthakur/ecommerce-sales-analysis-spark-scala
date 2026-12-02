const runButton = document.querySelector('#run-button');
const runStatus = document.querySelector('#run-status');
const output = document.querySelector('#output');
const panelError = document.querySelector('#panel-error');

function setStatus(text, className = '') {
  runStatus.textContent = text;
  runStatus.className = `status-badge${className ? ` ${className}` : ''}`;
}

async function getStatus() {
  const response = await fetch('/panel/api/status', { cache: 'no-store' });
  if (!response.ok) throw new Error(`Could not read job status (${response.status}).`);
  return response.json();
}

function renderState(state) {
  output.textContent = state.output || 'Ready to run. The job will analyze the included 300-row sales CSV.';
  runButton.disabled = state.running;

  if (state.running) setStatus('Running', 'running');
  else if (state.exit_code === 0) setStatus('Completed', 'success');
  else if (state.exit_code !== null) setStatus(`Failed (exit ${state.exit_code})`, 'failed');
  else setStatus('Ready');
}

async function refresh() {
  try {
    const state = await getStatus();
    panelError.hidden = true;
    renderState(state);
  } catch (error) {
    panelError.textContent = error.message;
    panelError.hidden = false;
  }
}

runButton.addEventListener('click', async () => {
  runButton.disabled = true;
  panelError.hidden = true;
  setStatus('Starting', 'running');
  try {
    const response = await fetch('/panel/api/run', {
      method: 'POST',
      headers: { 'X-Panel-Request': '1' },
      cache: 'no-store'
    });
    const result = await response.json();
    if (!response.ok) throw new Error(result.error || `Could not start analysis (${response.status}).`);
    await refresh();
  } catch (error) {
    panelError.textContent = error.message;
    panelError.hidden = false;
    runButton.disabled = false;
    setStatus('Ready');
  }
});

refresh();
window.setInterval(refresh, 2000);
