const copyButton = document.getElementById('copy-address');
const address = document.getElementById('server-address');
const copyStatus = document.getElementById('copy-status');

copyButton.hidden = false;
copyButton.addEventListener('click', async () => {
  try {
    await navigator.clipboard.writeText(address.value);
    copyStatus.textContent = 'Server address copied.';
  } catch {
    address.focus();
    address.select();
    copyStatus.textContent = 'Address selected. Use your device’s Copy command.';
  }
});
