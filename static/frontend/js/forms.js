(function () {
  "use strict";

  function byName(form, suffix) {
    return Array.prototype.slice.call(form.querySelectorAll('[name$="' + suffix + '"]'));
  }

  function fieldWrap(el) {
    return el.closest(".am-field, .am-consent, .am-scope-service");
  }

  // ── Draft preservation across refresh / error (sessionStorage) ────────
  var DRAFT_PREFIX = "am-inquiry-draft:";

  function draftKey(form) {
    return DRAFT_PREFIX + location.pathname + ":" + (form.id || form.getAttribute("action") || "form");
  }

  function skipDraftField(el) {
    if (!el.name || el.disabled) return true;
    if (el.name === "csrfmiddlewaretoken" || el.name === "website_url") return true;
    if (el.type === "hidden" || el.type === "submit" || el.type === "button" || el.type === "file") return true;
    return false;
  }

  function serializeForm(form) {
    var data = {};
    var checkSeen = {};
    Array.prototype.forEach.call(form.elements, function (el) {
      if (skipDraftField(el)) return;
      if (el.type === "checkbox") {
        if (!checkSeen[el.name]) {
          checkSeen[el.name] = true;
          data[el.name] = [];
        }
        if (el.checked) data[el.name].push(el.value);
      } else if (el.type === "radio") {
        if (el.checked) data[el.name] = el.value;
      } else {
        data[el.name] = el.value;
      }
    });
    return data;
  }

  function clearAllDrafts() {
    try {
      var keys = [];
      for (var i = 0; i < sessionStorage.length; i++) {
        var k = sessionStorage.key(i);
        if (k && k.indexOf(DRAFT_PREFIX) === 0) keys.push(k);
      }
      keys.forEach(function (k) { sessionStorage.removeItem(k); });
    } catch (e) {}
  }

  function restoreDraft(form) {
    // Server-rendered values (validation errors, bound forms) always win.
    if (form.querySelector(".has-error, .am-form-error, .am-field--invalid, [data-build-server-errors]")) return;
    var raw = null;
    try { raw = sessionStorage.getItem(draftKey(form)); } catch (e) { return; }
    if (!raw) return;
    var data;
    try { data = JSON.parse(raw); } catch (e) { return; }
    if (!data || typeof data !== "object") return;
    Array.prototype.forEach.call(form.elements, function (el) {
      if (skipDraftField(el)) return;
      if (!Object.prototype.hasOwnProperty.call(data, el.name)) return;
      var val = data[el.name];
      if (el.type === "checkbox") {
        el.checked = Array.isArray(val) && val.indexOf(el.value) !== -1;
      } else if (el.type === "radio") {
        el.checked = val === el.value;
      } else if (typeof val === "string") {
        if (el.tagName === "SELECT" && val !== "" && !Array.prototype.some.call(el.options, function (o) { return o.value === val; })) return;
        el.value = val;
      }
    });
    form.dataset.draftRestored = "1";
  }

  function setupDraft(form) {
    var timer = null;
    function save() {
      try { sessionStorage.setItem(draftKey(form), JSON.stringify(serializeForm(form))); } catch (e) {}
    }
    function queueSave() {
      if (timer) clearTimeout(timer);
      timer = setTimeout(save, 250);
    }
    form.addEventListener("input", queueSave);
    form.addEventListener("change", queueSave);
    form.addEventListener("submit", save);
  }

  // ── "Not Sure" exclusivity ────────────────────────────────────────────
  function setupNotSure(form) {
    var boxes = byName(form, "-needs");
    if (!boxes.length) return;
    var notSureValue = "not_sure_need";
    boxes.forEach(function (box) {
      box.addEventListener("change", function () {
        if (box.value === notSureValue && box.checked) {
          boxes.forEach(function (other) {
            if (other !== box) other.checked = false;
          });
        } else if (box.value !== notSureValue && box.checked) {
          boxes.forEach(function (other) {
            if (other.value === notSureValue) other.checked = false;
          });
        }
      });
    });
  }

  // ── Country code "Other" free entry ───────────────────────────────────
  function setupCountryCode(form) {
    byName(form, "-country_code").forEach(function (select) {
      if (select.tagName !== "SELECT") return;
      var wrap = fieldWrap(select);
      var otherInput = wrap ? wrap.parentElement.querySelector('[name$="-country_code_other"]') : null;
      if (!otherInput) return;
      var otherWrap = fieldWrap(otherInput);
      function sync() {
        var show = select.value === "+other";
        if (otherWrap) otherWrap.hidden = !show;
        otherInput.disabled = false;
        if (!show) otherInput.value = "";
      }
      select.addEventListener("change", sync);
      sync();
    });
  }

  // ── Build Request wizard, division filtering and scope panels ─────────
  function setupBuildForm(form) {
    var isWizard = form.hasAttribute("data-wizard-form");
    var steps = Array.prototype.slice.call(form.querySelectorAll(".am-wizard-step"));
    var indicators = Array.prototype.slice.call(document.querySelectorAll("[data-wizard-steps] [data-step-indicator]"));
    var backBtn = form.querySelector("[data-wizard-back]");
    var nextBtn = form.querySelector("[data-wizard-next]");
    var submitBtn = form.querySelector("[data-wizard-submit]");
    var current = 1;
    var total = steps.length || 5;

    var divisionBoxes = byName(form, "-divisions");
    var serviceBoxes = byName(form, "-services");

    function selectedDivisions() {
      return divisionBoxes.filter(function (b) { return b.checked; }).map(function (b) { return b.value; });
    }

    function selectedServices() {
      return serviceBoxes.filter(function (b) { return b.checked; }).map(function (b) { return b.value; });
    }

    function syncDivisions() {
      var chosen = selectedDivisions();
      form.querySelectorAll("[data-service-group]").forEach(function (group) {
        var key = group.getAttribute("data-service-group");
        var active = chosen.indexOf(key) !== -1;
        group.hidden = !active;
        if (!active) {
          group.querySelectorAll('input[type="checkbox"]').forEach(function (box) {
            box.checked = false;
          });
        }
      });
      syncScopePanels();
    }

    function syncScopePanels() {
      var chosen = selectedServices();
      var scoped = ["reels", "photography", "videography", "graphic_design", "website"];
      scoped.forEach(function (key) {
        var panel = form.querySelector('[data-scope-panel="' + key + '"]');
        if (!panel) return;
        var active = chosen.indexOf(key) !== -1;
        panel.hidden = !active;
        var select = panel.querySelector("select");
        var custom = panel.querySelector("[data-scope-custom-for]");
        if (!active) {
          if (select) select.value = "";
          if (custom) custom.value = "";
        }
        syncCustom(panel, select, custom);
      });
      updateSummary();
    }

    function syncCustom(panel, select, custom) {
      if (!select || !custom) return;
      var isCustom = !panel.hidden && select.value === "custom";
      custom.hidden = !isCustom;
      custom.required = isCustom;
    }

    function updateSummary() {
      var summary = form.querySelector("[data-scope-summary]");
      if (!summary) return;
      var labels = {};
      var optionText = {};
      var scoped = ["reels", "photography", "videography", "graphic_design", "website"];
      scoped.forEach(function (key) {
        var panel = form.querySelector('[data-scope-panel="' + key + '"]');
        if (!panel) return;
        var legend = panel.querySelector("label");
        labels[key] = legend ? legend.textContent.trim() : key;
        optionText[key] = {};
        var select = panel.querySelector("select");
        if (select) {
          Array.prototype.slice.call(select.options).forEach(function (opt) {
            optionText[key][opt.value] = opt.textContent.trim();
          });
        }
      });
      var parts = [];
      selectedServices().forEach(function (key) {
        if (scoped.indexOf(key) === -1) return;
        var panel = form.querySelector('[data-scope-panel="' + key + '"]');
        if (!panel) return;
        var select = panel.querySelector("select");
        var custom = panel.querySelector("[data-scope-custom-for]");
        var val = select ? select.value : "";
        if (val === "custom") {
          if (custom && custom.value.trim()) parts.push(labels[key] + ": " + custom.value.trim());
        } else if (val) {
          parts.push(labels[key] + ": " + (optionText[key][val] || val));
        }
      });
      var notes = byName(form, "-scope").filter(function (el) { return el.tagName === "TEXTAREA"; })[0];
      var extra = notes && notes.value.trim() ? notes.value.trim() : "";
      summary.innerHTML = "";
      if (!parts.length && !extra) {
        var empty = document.createElement("p");
        empty.className = "am-scope-panel__empty";
        empty.textContent = summary.getAttribute("data-empty-text") || "Select services to see the scope summary.";
        summary.appendChild(empty);
        return;
      }
      parts.forEach(function (text) {
        var row = document.createElement("div");
        row.className = "am-scope-panel__row";
        row.textContent = text;
        summary.appendChild(row);
      });
      if (extra) {
        var row2 = document.createElement("div");
        row2.className = "am-scope-panel__row am-scope-panel__row--note";
        row2.textContent = extra;
        summary.appendChild(row2);
      }
    }

    divisionBoxes.forEach(function (box) { box.addEventListener("change", syncDivisions); });
    serviceBoxes.forEach(function (box) {
      box.addEventListener("change", syncScopePanels);
    });
    form.querySelectorAll("[data-scope-panel] select").forEach(function (select) {
      select.addEventListener("change", function () {
        var panel = select.closest("[data-scope-panel]");
        var custom = panel.querySelector("[data-scope-custom-for]");
        syncCustom(panel, select, custom);
        updateSummary();
      });
    });
    form.querySelectorAll("[data-scope-panel] [data-scope-custom-for]").forEach(function (input) {
      input.addEventListener("input", updateSummary);
    });
    byName(form, "-scope").forEach(function (el) {
      if (el.tagName === "TEXTAREA") el.addEventListener("input", updateSummary);
    });

    syncDivisions();

    if (!isWizard || !steps.length) return;

    form.setAttribute("data-wizard-ready", "1");

    function showStep(n) {
      current = Math.max(1, Math.min(total, n));
      steps.forEach(function (step) {
        step.hidden = Number(step.getAttribute("data-step")) !== current;
      });
      indicators.forEach(function (ind) {
        var num = Number(ind.getAttribute("data-step-indicator"));
        ind.classList.toggle("is-active", num === current);
        ind.classList.toggle("is-done", num < current);
        if (num === current) ind.setAttribute("aria-current", "step");
        else ind.removeAttribute("aria-current");
      });
      if (backBtn) backBtn.hidden = current === 1;
      if (nextBtn) nextBtn.hidden = current === total;
      if (submitBtn) submitBtn.hidden = current !== total;
    }

    function markInvalid(el, message) {
      var wrap = fieldWrap(el) || el.parentElement;
      if (wrap) {
        wrap.classList.add("am-field--invalid");
        wrap.setAttribute("data-error", message || "Please complete this field.");
      }
      el.setAttribute("aria-invalid", "true");
    }

    function clearInvalid(step) {
      step.querySelectorAll(".am-field--invalid").forEach(function (w) {
        w.classList.remove("am-field--invalid");
        w.removeAttribute("data-error");
      });
      step.querySelectorAll("[aria-invalid]").forEach(function (el) {
        el.removeAttribute("aria-invalid");
      });
      step.querySelectorAll(".js-wizard-error").forEach(function (n) { n.remove(); });
    }

    function showError(step, message) {
      var box = document.createElement("p");
      box.className = "am-errorlist js-wizard-error";
      box.setAttribute("role", "alert");
      box.textContent = message;
      step.appendChild(box);
    }

    function validateStep(n) {
      var step = steps[n - 1];
      if (!step) return true;
      clearInvalid(step);
      var valid = true;
      var msgRequired = form.getAttribute("data-msg-required") || "This field is required.";
      var msgCheck = form.getAttribute("data-msg-check") || "Please tick this box.";
      var msgInvalid = form.getAttribute("data-msg-invalid") || "Please check this field.";

      step.querySelectorAll("input, select, textarea").forEach(function (el) {
        if (el.disabled || el.type === "hidden") return;
        if (el.closest("[data-scope-panel][hidden]")) return;
        if (el.closest(".am-field[hidden]")) return;
        if (el.required && !el.value.trim()) {
          valid = false;
          markInvalid(el, msgRequired);
        }
        if (el.type === "checkbox" && el.required && !el.checked) {
          valid = false;
          markInvalid(el, msgCheck);
        }
        if (el.checkValidity && !el.checkValidity()) {
          valid = false;
          var message = msgInvalid;
          if (el.validity && el.validity.valueMissing) message = msgRequired;
          else if (el.validity && el.validity.typeMismatch && el.type === "email") message = form.getAttribute("data-msg-email") || msgInvalid;
          else if (el.validity && el.validity.typeMismatch && el.type === "url") message = form.getAttribute("data-msg-url") || msgInvalid;
          markInvalid(el, message);
        }
      });

      if (n === 2 && selectedDivisions().length === 0) {
        valid = false;
        showError(step, (form.getAttribute("data-msg-division") || "Please select at least one division."));
      }
      if (n === 3) {
        var divisions = selectedDivisions();
        var services = selectedServices();
        if (services.length === 0) {
          valid = false;
          showError(step, form.getAttribute("data-msg-service") || "Please select at least one service.");
        } else {
          var missing = divisions.filter(function (d) {
            return !services.some(function (s) {
              var box = serviceBoxes.filter(function (b) { return b.value === s; })[0];
              var group = box ? box.closest("[data-service-group]") : null;
              return group && group.getAttribute("data-service-group") === d;
            });
          });
          if (missing.length) {
            valid = false;
            showError(step, form.getAttribute("data-msg-per-division") || "Select at least one service for each selected division.");
          }
        }
      }
      if (n === 4) {
        form.querySelectorAll('[data-scope-panel]:not([hidden]) select').forEach(function (select) {
          if (select.value === "custom") {
            var panel = select.closest("[data-scope-panel]");
            var custom = panel ? panel.querySelector("[data-scope-custom-for]") : null;
            if (!custom || !custom.value.trim()) {
              valid = false;
              if (custom) markInvalid(custom, form.getAttribute("data-msg-custom-field") || form.getAttribute("data-msg-custom") || "Please describe the requested scope.");
              showError(step, form.getAttribute("data-msg-custom") || "Please describe your custom scope.");
            }
          }
        });
      }
      if (!valid) {
        var first = step.querySelector(".am-field--invalid input, .am-field--invalid select, .am-field--invalid textarea");
        if (first) first.focus();
      }
      return valid;
    }

    if (nextBtn) {
      nextBtn.addEventListener("click", function () {
        if (validateStep(current)) showStep(current + 1);
      });
    }
    if (backBtn) {
      backBtn.addEventListener("click", function () { showStep(current - 1); });
    }
    indicators.forEach(function (ind) {
      ind.addEventListener("click", function () {
        var target = Number(ind.getAttribute("data-step-indicator"));
        if (target < current) showStep(target);
      });
    });

    // If the server returned errors, open the first step that contains one.
    var errorEl = form.querySelector(".am-form-error, .has-error, .am-field--invalid, [data-build-server-errors]");
    if (errorEl) {
      var parentStep = errorEl.closest(".am-wizard-step");
      var stepNum = parentStep ? Number(parentStep.getAttribute("data-step")) : 1;
      if (form.querySelector("[data-build-server-errors]")) stepNum = Math.min(stepNum, 4);
      showStep(stepNum);
    } else if (form.querySelector(".has-error")) {
      var errStep = form.querySelector(".has-error").closest(".am-wizard-step");
      showStep(errStep ? Number(errStep.getAttribute("data-step")) : 1);
    } else {
      showStep(1);
    }

    form.amValidateAllSteps = function () {
      for (var i = 1; i <= total; i++) {
        clearInvalid(steps[i - 1]);
      }
      for (var s = 1; s <= total; s++) {
        if (!validateStep(s)) {
          showStep(s);
          return false;
        }
      }
      return true;
    };
  }

  // ── Inquiry forms: validation + double-submit prevention ──────────────
  function setupFormSubmit(form) {
    var btn = form.querySelector("[data-submit-btn]");
    form.addEventListener("submit", function (event) {
      if (form.dataset.submitting === "1") {
        event.preventDefault();
        return;
      }
      if (form.hasAttribute("data-wizard-form")) {
        if (typeof form.amValidateAllSteps === "function" && !form.amValidateAllSteps()) {
          event.preventDefault();
          return;
        }
      }
      if (form.checkValidity && !form.checkValidity()) {
        event.preventDefault();
        form.reportValidity();
        return;
      }
      form.dataset.submitting = "1";
      form.setAttribute("aria-busy", "true");
      var buttons = form.querySelectorAll('button[type="submit"]');
      buttons.forEach(function (b) {
        b.disabled = true;
        var loading = b.getAttribute("data-loading-label");
        if (loading) {
          b.setAttribute("data-original-label", b.innerHTML);
          b.textContent = loading;
        }
      });
      if (btn) btn.classList.add("is-loading");
    });
    // Restore state if the browser restores the page from bfcache.
    window.addEventListener("pageshow", function () {
      if (form.dataset.submitting === "1") {
        delete form.dataset.submitting;
        form.removeAttribute("aria-busy");
        form.querySelectorAll('button[type="submit"]').forEach(function (b) {
          b.disabled = false;
          var original = b.getAttribute("data-original-label");
          if (original) b.innerHTML = original;
        });
      }
    });
  }

  // ── Connect showreel: click to play, lazy (no autoplay / no preload) ──
  function setupShowreel() {
    document.querySelectorAll(".js-showreel").forEach(function (box) {
      var playBtn = box.querySelector(".js-showreel-play");
      if (!playBtn) return;
      playBtn.addEventListener("click", function () {
        var src = box.getAttribute("data-src");
        if (!src) return;
        var video = document.createElement("video");
        video.controls = true;
        video.playsInline = true;
        video.preload = "none";
        video.src = src;
        video.className = "am-showreel__video";
        box.innerHTML = "";
        box.appendChild(video);
        var playPromise = video.play();
        if (playPromise && playPromise.catch) playPromise.catch(function () {});
      });
    });
  }

  function init() {
    var params = new URLSearchParams(location.search);
    if (params.get("sent") === "1" || params.get("submitted") === "1") clearAllDrafts();
    document.querySelectorAll("[data-inquiry-form]").forEach(function (form) {
      restoreDraft(form);
      setupNotSure(form);
      setupCountryCode(form);
      setupFormSubmit(form);
      if (form.hasAttribute("data-wizard-form")) setupBuildForm(form);
      setupDraft(form);
    });
    setupShowreel();
  }

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", init);
  } else {
    init();
  }
})();
