
class LoginForm {
  constructor() {
    this.form = document.getElementById('loginForm');
    if (!this.form) return;

    this.email = document.getElementById('id_username');
    this.password = document.getElementById('id_password');
    this.passwordToggle = document.getElementById('passwordToggle');

    this.init();
  }

  init() {
    this.setupFloatingLabels();
    this.setupPasswordToggle();
    this.bindEvents();
  }

  setupFloatingLabels() {
    const inputs = [this.email, this.password];
    inputs.forEach(input => {
      if (!input) return;

      if (input.value.trim() !== '') {
        input.classList.add('has-value');
      }

      input.addEventListener('input', () => this.handleInput(input));
      input.addEventListener('focus', () => input.classList.add('has-value'));
      input.addEventListener('blur', () => {
        if (input.value.trim() === '') {
          input.classList.remove('has-value');
        }
      });
    });
  }

  handleInput(input) {
    if (input.value.trim() !== '') {
      input.classList.add('has-value');
    } else {
      input.classList.remove('has-value');
    }
  }

  setupPasswordToggle() {
    if (!this.passwordToggle || !this.password) return;

    this.passwordToggle.addEventListener('click', () => {
      const type = this.password.getAttribute('type') === 'password' ? 'text' : 'password';
      this.password.setAttribute('type', type);
      const icon = this.passwordToggle.querySelector('.eye-icon');
      if (icon) {
        icon.classList.toggle('show-password');
      }
    });
  }

  bindEvents() {
    this.form.addEventListener('submit', (e) => {
      const btn = this.form.querySelector('.login-btn');
      if (btn) btn.classList.add('loading');
    });
  }
}

document.addEventListener('DOMContentLoaded', () => {
  new LoginForm();
});