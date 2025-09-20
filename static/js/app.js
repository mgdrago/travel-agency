function startLoading(){
  const btn = document.querySelector('.btn');
  if(btn){
    btn.disabled = true;
    btn.dataset.original = btn.textContent;
    btn.textContent = 'Creating plan...';
  }
  return true;
}

// Help modal toggle
window.addEventListener('DOMContentLoaded', () => {
  const btn = document.getElementById('helpButton');
  const modal = document.getElementById('helpModal');
  const close = document.getElementById('closeHelp');
  if(btn && modal && close){
    btn.addEventListener('click', () => {
      const expanded = btn.getAttribute('aria-expanded') === 'true';
      btn.setAttribute('aria-expanded', String(!expanded));
      modal.classList.toggle('hidden');
    });
    close.addEventListener('click', () => {
      modal.classList.add('hidden');
      btn.setAttribute('aria-expanded', 'false');
    });
    modal.addEventListener('click', (e) => {
      if(e.target === modal){
        modal.classList.add('hidden');
        btn.setAttribute('aria-expanded', 'false');
      }
    });
  }
});