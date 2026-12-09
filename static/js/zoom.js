// Agrandissement des captures d'écran : un clic (ou Entrée) ouvre l'image en grand dans la page.
(function () {
  var imgs = document.querySelectorAll("img[data-zoom]");
  if (!imgs.length || !window.HTMLDialogElement) return;
  var en = document.documentElement.lang.indexOf("en") === 0;

  var dialog = document.createElement("dialog");
  dialog.className = "zoom";
  dialog.innerHTML =
    '<button type="button" class="zoom-close" aria-label="' + (en ? "Close" : "Fermer") + '">×</button>' +
    "<figure><img alt=\"\"><figcaption></figcaption></figure>";
  document.body.appendChild(dialog);
  var big = dialog.querySelector("img");
  var caption = dialog.querySelector("figcaption");

  function open(img) {
    big.src = img.currentSrc || img.src;
    big.alt = img.alt;
    caption.textContent = img.alt;
    dialog.showModal();
  }

  imgs.forEach(function (img) {
    img.tabIndex = 0;
    img.setAttribute("role", "button");
    img.setAttribute("aria-haspopup", "dialog");
    img.title = en ? "Enlarge" : "Agrandir";
    img.addEventListener("click", function () { open(img); });
    img.addEventListener("keydown", function (e) {
      if (e.key === "Enter" || e.key === " ") { e.preventDefault(); open(img); }
    });
  });

  // Un clic n'importe où (image, fond, bouton) referme ; Échap aussi, nativement.
  dialog.addEventListener("click", function () { dialog.close(); });
})();
