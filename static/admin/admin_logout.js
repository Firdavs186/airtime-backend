(function() {
  /** Очищаем только storage; cookies не трогаем до отправки формы, иначе пропадает CSRF и выходит 403. */
  function clearStorageOnly() {
    try {
      localStorage.clear();
      sessionStorage.clear();
    } catch (e) {}
  }
  document.addEventListener('DOMContentLoaded', function() {
    var form = document.getElementById('logout-form');
    if (form) {
      form.addEventListener('submit', function(e) {
        e.preventDefault();
        clearStorageOnly();
        form.submit();
      });
    }
  });
})();
