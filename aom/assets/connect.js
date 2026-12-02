function enableCopy(buttonId, targetId, statusId, label) {
  const button = document.getElementById(buttonId);
  const target = document.getElementById(targetId);
  const status = document.getElementById(statusId);

  button.hidden = false;
  button.addEventListener('click', async () => {
    try {
      await navigator.clipboard.writeText(target.value ?? target.textContent);
      status.textContent = label + ' copied.';
    } catch {
      target.focus();
      if (target.select) {
        target.select();
      } else {
        window.getSelection().selectAllChildren(target);
      }
      status.textContent = label + ' selected. Use your device’s Copy command.';
    }
  });
}

enableCopy('copy-address', 'server-address', 'copy-status', 'Server address');
enableCopy('copy-question', 'question-text', 'question-copy-status', 'Question');
