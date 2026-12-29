document.addEventListener('DOMContentLoaded', () => {
  const accountBtn = document.getElementById('userAccountBtn');
  const dropdownContent = document.getElementById('userDropdownContent');

  if (accountBtn && dropdownContent) {
    accountBtn.addEventListener('click', (e) => {
      e.stopPropagation();
      dropdownContent.classList.toggle('show');
    });

    document.addEventListener('click', (e) => {
      if (!dropdownContent.contains(e.target) && !accountBtn.contains(e.target)) {
        dropdownContent.classList.remove('show');
      }
    });
  }
});
