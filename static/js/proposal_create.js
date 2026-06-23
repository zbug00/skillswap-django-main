class ProposalCreateForm {
  constructor() {
    this.form = document.getElementById('proposalCreateForm');
    if (!this.form) return;

    this.skillOffered = document.getElementById('id_skill_offered');
    this.skillWanted = document.getElementById('id_skill_wanted');
    this.format = document.getElementById('id_format');
    this.deadlines = document.getElementById('id_deadlines');
    this.description = document.getElementById('id_description');

    this.init();
  }

  init() {
    this.setupFloatingLabels();
    this.bindEvents();
  }

  setupFloatingLabels() {
    const inputs = [this.skillOffered, this.skillWanted, this.format, this.deadlines, this.description];
    inputs.forEach(input => {
      if (!input) return;

      if (input.value.trim() !== '') {
        input.classList.add('has-value');
      }

      input.addEventListener('input', () => this.handleInput(input));
      input.addEventListener('change', () => this.handleInput(input));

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

  bindEvents() {
    this.form.addEventListener('submit', (e) => {
      const btn = this.form.querySelector('.proposal-create-btn');
      if (btn) btn.classList.add('loading');
    });
  }
}

document.addEventListener('DOMContentLoaded', () => {
  new ProposalCreateForm();
});