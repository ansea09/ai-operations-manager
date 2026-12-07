function copyFromTarget(button, target, status, label) {
  if (!button || !target) return;
  const text = target.value ?? target.textContent ?? '';
  const name = label || 'Text';
  const announce = (message) => {
    if (status) {
      status.textContent = message;
    }
  };
  const fallbackSelect = () => {
    let selected = false;
    try {
      if (typeof target.focus === 'function') {
        target.focus();
      }
      if (typeof target.select === 'function') {
        target.select();
        selected = true;
      } else if (typeof window.getSelection === 'function') {
        const selection = window.getSelection();
        if (selection && typeof selection.selectAllChildren === 'function') {
          selection.selectAllChildren(target);
          selected = selection.rangeCount > 0;
        }
      }
    } catch {
      selected = false;
    }
    if (selected) {
      announce(name + ' selected. Use your device’s Copy command.');
    } else {
      announce(name + ' could not be copied automatically. Select and copy the text manually.');
    }
  };

  if (!navigator.clipboard || typeof navigator.clipboard.writeText !== 'function') {
    fallbackSelect();
    return;
  }

  navigator.clipboard.writeText(text).then(
    () => announce(name + ' copied.'),
    fallbackSelect
  );
}

function enableCopy(buttonId, targetId, statusId, label) {
  const button = document.getElementById(buttonId);
  const target = document.getElementById(targetId);
  if (!button || !target) return;
  if (!button.hasAttribute('data-copy-target')) {
    button.setAttribute('data-copy-target', targetId);
  }
  if (statusId && !button.hasAttribute('data-copy-status')) {
    button.setAttribute('data-copy-status', statusId);
  }
  if (label && !button.hasAttribute('data-copy-label')) {
    button.setAttribute('data-copy-label', label);
  }
  button.hidden = false;
}

enableCopy('copy-address', 'server-address', 'copy-status', 'Server address');
enableCopy('copy-question', 'question-text', 'question-copy-status', 'Prompt');

document.querySelectorAll('button[data-copy-target]').forEach((button) => {
  const target = document.getElementById(button.getAttribute('data-copy-target'));
  if (!button || !target) return;
  button.hidden = false;
});

document.addEventListener('click', (event) => {
  const button = event.target instanceof Element
    ? event.target.closest('button[data-copy-target]')
    : null;
  if (!button) return;
  const targetId = button.getAttribute('data-copy-target');
  const target = targetId ? document.getElementById(targetId) : null;
  if (!button || !target) return;
  const statusId = button.getAttribute('data-copy-status');
  const status = statusId ? document.getElementById(statusId) : null;
  const label = button.getAttribute('data-copy-label') || 'Text';
  copyFromTarget(button, target, status, label);
});
