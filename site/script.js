// Мобильное меню
const toggle = document.getElementById('nav-toggle');
const nav = document.getElementById('nav');
toggle.addEventListener('click', () => nav.classList.toggle('open'));
nav.addEventListener('click', (e) => {
  if (e.target.tagName === 'A') nav.classList.remove('open');
});

// Отправка формы заявки
const form = document.getElementById('lead-form');
const status = document.getElementById('form-status');

form.addEventListener('submit', async (e) => {
  e.preventDefault();
  status.textContent = 'Отправляем…';
  status.className = 'form-status';

  const data = Object.fromEntries(new FormData(form).entries());

  try {
    const res = await fetch('/api/lead', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(data),
    });
    if (!res.ok) throw new Error('HTTP ' + res.status);
    form.reset();
    status.textContent = 'Спасибо! Мы перезвоним вам в ближайшее время.';
    status.className = 'form-status ok';
  } catch (err) {
    status.textContent = 'Не получилось отправить. Позвоните нам, пожалуйста, по телефону.';
    status.className = 'form-status err';
  }
});
