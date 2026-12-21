const viewer = document.querySelector('dialog');
if (viewer && typeof viewer.showModal === 'function') {
  const image = viewer.querySelector('img');
  const original = viewer.querySelector('a');
  const caption = viewer.querySelector('b');
  document.querySelectorAll('.gallery a, .pin, figure a').forEach(link => {
    link.addEventListener('click', event => {
      if (event.metaKey || event.ctrlKey || event.shiftKey || event.altKey) return;
      const target = link.hash ? document.querySelector(link.hash+' a') : link;
      if (!target) return;
      event.preventDefault();
      image.src = original.href = target.href;
      image.alt = caption.textContent = target.querySelector('img').alt;
      image.style.transform = target.closest('.chip') ? 'rotate(180deg)' : '';
      viewer.showModal();
    });
  });
  viewer.querySelector('button').onclick = () => viewer.close();
  viewer.onclick = event => { if (event.target === viewer) viewer.close(); };
}
