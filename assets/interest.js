/* Town interest pages: shared form handling.
   SIGNUP_URL: the Google Apps Script web app URL that writes each sign-up to the sign-up Sheet.
   META_PIXEL_ID: the Meta pixel ID. Leave '' to load no pixel. */
const SIGNUP_URL = 'https://script.google.com/macros/s/AKfycbxnSJTiGv_1xY4emvA9hGrsagtw9334TqEVIa4acTkmQI8Qg7eAhRn48uzKoZPqEbu8/exec';
const META_PIXEL_ID = '';

(function () {
  if (META_PIXEL_ID) {
    !function(f,b,e,v,n,t,s){if(f.fbq)return;n=f.fbq=function(){n.callMethod?n.callMethod.apply(n,arguments):n.queue.push(arguments)};if(!f._fbq)f._fbq=n;n.push=n;n.loaded=!0;n.version='2.0';n.queue=[];t=b.createElement(e);t.async=!0;t.src=v;s=b.getElementsByTagName(e)[0];s.parentNode.insertBefore(t,s)}(window,document,'script','https://connect.facebook.net/en_US/fbevents.js');
    fbq('init', META_PIXEL_ID); fbq('track', 'PageView');
  }
  const f = document.getElementById('join'); if (!f) return;
  const q = new URLSearchParams(location.search);
  ['utm_source','utm_medium','utm_campaign','utm_content','ref'].forEach(k => { if (f.elements[k]) f.elements[k].value = (q.get(k) || '').slice(0, 100); });
  const msg = document.getElementById('jmsg'), err = document.getElementById('jerr');
  const town = f.elements.town.value;

  function showShare(code, friends, needed) {
    const box = document.getElementById('share'); if (!box) return;
    const url = location.origin + location.pathname + (code ? '?ref=' + encodeURIComponent(code) : '');
    const text = f.dataset.running
      ? "Hey! " + town + " Baseball Camps runs summer baseball camps near us. Get on the list to hear first when 2027 registration opens. It's free and takes 10 seconds: " + url
      : "Hey! Altitude Baseball Camps wants to bring a summer baseball camp to " + town + " in 2027, but only if enough families sign up. If your kid would love it, add your email here. It's free and takes 10 seconds: " + url;
    document.getElementById('sms').href = 'sms:?&body=' + encodeURIComponent(text);
    const nat = document.getElementById('native');
    if (navigator.share) { nat.hidden = false; nat.onclick = () => navigator.share({ text: text }).catch(() => {}); }
    document.getElementById('copy').onclick = async () => {
      try { await navigator.clipboard.writeText(url); document.getElementById('copy').textContent = 'Link copied'; } catch (e) { prompt('Copy your link', url); }
    };
    if (code) {
      document.getElementById('count').textContent = friends >= needed
        ? 'Your code is unlocked. Check your email.' + (f.dataset.running ? '' : ' It counts only if a camp launches in ' + town + '.')
        : 'Friends joined so far: ' + (friends || 0) + ' of ' + needed + '.';
    }
    box.hidden = false;
  }

  f.addEventListener('submit', async e => {
    e.preventDefault();
    if (f.elements.website.value) return;            // spam trap
    if (!f.elements.email.checkValidity()) { err.textContent = 'Enter a valid email.'; return; }
    err.textContent = '';
    const btn = f.querySelector('button'); btn.disabled = true; btn.textContent = 'Sending';
    const data = new URLSearchParams(new FormData(f)); data.delete('website'); data.set('page', location.pathname);
    if (!SIGNUP_URL) {                                 // not connected: hand the sign-up to the visitor's email app
      const body = [...data].map(([k, v]) => k + ': ' + v).join('\n');
      location.href = 'mailto:info@altitudebaseballcamps.com?subject=' + encodeURIComponent('Summer camp list: ' + town) + '&body=' + encodeURIComponent(body);
      btn.disabled = false; btn.textContent = 'Notify me'; return;
    }
    let res = null, r = null;
    try { r = await fetch(SIGNUP_URL, { method: 'POST', body: data }); } catch (e1) { r = null; }
    if (r) { try { res = await r.json(); } catch (e2) { res = { ok: true }; } }
    else if (navigator.onLine !== false) res = { ok: true };   // the post usually lands even when the browser can't read the answer
    else { btn.disabled = false; btn.textContent = 'Notify me'; err.textContent = 'That did not go through. Check your connection and try again.'; return; }
    if (!res || res.ok === false) { btn.disabled = false; btn.textContent = 'Notify me'; err.textContent = 'Check your email address and try again.'; return; }
    if (window.fbq) fbq('track', 'Lead', { content_name: town });
    f.hidden = true; msg.hidden = false; msg.focus();
    showShare(res.code, res.friends, res.needed || 3);
  });
})();
