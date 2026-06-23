class RegistrationForm {
  constructor() {
    this.form = document.getElementById('registrationForm');
    if (!this.form) return;

    this.email = document.getElementById('id_email');
    this.fullName = document.getElementById('id_full_name');
    this.password1 = document.getElementById('id_password1');
    this.password2 = document.getElementById('id_password2');
    this.passwordToggle1 = document.getElementById('passwordToggle1');
    this.passwordToggle2 = document.getElementById('passwordToggle2');

    this.init();
  }

  init() {
    this.setupFloatingLabels();
    this.setupPasswordToggles();
    this.bindEvents();
  }

  setupFloatingLabels() {
    const inputs = [this.email, this.fullName, this.password1, this.password2];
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

  setupPasswordToggles() {
    const toggles = [
      { toggle: this.passwordToggle1, input: this.password1 },
      { toggle: this.passwordToggle2, input: this.password2 }
    ];

    toggles.forEach(({ toggle, input }) => {
      if (!toggle || !input) return;
      toggle.addEventListener('click', () => {
        const type = input.getAttribute('type') === 'password' ? 'text' : 'password';
        input.setAttribute('type', type);
        const icon = toggle.querySelector('.eye-icon');
        if (icon) icon.classList.toggle('show-password');
      });
    });
  }

  bindEvents() {
    this.form.addEventListener('submit', (e) => {
      const btn = this.form.querySelector('.registration-btn');
      if (btn) btn.classList.add('loading');
    });
  }
}

document.addEventListener('DOMContentLoaded', () => {
  new RegistrationForm();
});