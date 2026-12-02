// Lead form: client-side check. Draft only: nothing is sent, the message says so.
// In the real site the form posts to the server, which sends the lead to Telegram and e-mail.
(function () {
	var form = document.getElementById('lead-form');
	if (!form) return;
	var status = document.getElementById('form-status');

	function check(input, errId, ok) {
		var err = document.getElementById(errId);
		input.setAttribute('aria-invalid', ok ? 'false' : 'true');
		if (ok) { input.removeAttribute('aria-describedby'); } else { input.setAttribute('aria-describedby', errId); }
		err.hidden = ok;
		return ok;
	}

	form.addEventListener('submit', function (e) {
		e.preventDefault();
		var name = form.elements.name, phone = form.elements.phone;
		var digits = phone.value.replace(/\D/g, '');
		var okName = check(name, 'f-name-err', name.value.trim().length > 1);
		var okPhone = check(phone, 'f-phone-err', digits.length >= 10);
		status.className = 'form-status';
		if (!okName || !okPhone) {
			status.textContent = '';
			(okName ? phone : name).focus();
			return;
		}
		form.querySelector('button[type="submit"]').disabled = true;
		status.classList.add('is-ok');
		status.textContent = 'Это черновик: заявка никуда не отправлена. На готовом сайте она сразу придёт вам в Telegram.';
	});
})();
