document.addEventListener("DOMContentLoaded", () => {
  // Auf dem eigenen Rechner (Vorschau) wird nie etwas verschickt.
  const preview = location.protocol === "file:" || ["localhost", "127.0.0.1"].includes(location.hostname);
  const send = async (form, subject) => {
    if (preview) return;
    const data = new FormData(form);
    data.append("access_key", form.dataset.key);
    data.append("subject", subject);
    data.append("from_name", "SG-Impact Webseite");
    const res = await fetch("https://api.web3forms.com/submit", { method: "POST", body: data, headers: { Accept: "application/json" } });
    const json = await res.json();
    if (!json.success) throw new Error(json.message || "Versand fehlgeschlagen");
  };
  const say = (form, text, cls = "") => {
    const s = form.querySelector(".form-status");
    s.textContent = text;
    s.className = "form-status " + cls;
  };

  // Anfrage in drei Schritten
  const dialog = document.querySelector(".f-dialog");
  if (dialog) {
    const form = dialog.querySelector("form");
    const steps = [...form.querySelectorAll(".f-step")];
    const count = form.querySelector("[data-count]");
    const bar = form.querySelector(".f-bar i");
    const site = form.elements.webseite;
    const none = form.elements.keine_webseite;
    let i = 0;
    const show = (n) => {
      i = n;
      steps.forEach((s, k) => (s.hidden = k !== i));
      count.textContent = "Schritt " + (i + 1) + " von " + steps.length;
      bar.style.width = ((i + 1) / steps.length) * 100 + "%";
      dialog.scrollTop = 0;
      steps[i].querySelector("h2").focus({ preventScroll: true });
    };
    const valid = () => [...steps[i].querySelectorAll("input")].every((el) => el.reportValidity());
    document.querySelectorAll("[data-open]").forEach((a) =>
      a.addEventListener("click", (e) => { e.preventDefault(); dialog.showModal(); show(i); })
    );
    form.querySelector(".f-close").addEventListener("click", () => dialog.close());
    none.addEventListener("change", () => {
      site.disabled = none.checked;
      site.required = !none.checked;
    });
    form.querySelectorAll("[data-back]").forEach((b) => b.addEventListener("click", () => show(i - 1)));
    form.addEventListener("submit", async (e) => {
      e.preventDefault();
      if (!valid()) return;
      if (i < steps.length - 1) return show(i + 1);
      const button = steps[i].querySelector("[type=submit]");
      button.disabled = true;
      say(form, "Wird gesendet …");
      const v = (n) => form.elements[n].value.trim();
      try {
        await send(form, "Neue Entwurf-Anfrage: " + v("betrieb") + ", " + v("ort"));
        location.href = "danke.html";
      } catch {
        say(form, "Das hat leider nicht geklappt. Bitte versuch es noch einmal oder ruf mich an: 0151 59102629.", "err");
        button.disabled = false;
      }
    });
  }

  // Button-Leiste am Handy, sobald der große Button nicht zu sehen ist
  const bar = document.querySelector(".ig-bar");
  const main = document.querySelector(".f-cta .btn");
  if (bar && main && "IntersectionObserver" in window)
    new IntersectionObserver(([e]) => bar.classList.toggle("an", !e.isIntersecting), { threshold: 0.6 }).observe(main);
});
